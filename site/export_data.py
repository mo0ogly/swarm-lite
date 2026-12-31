"""Export the campaign data shown by the website, from the files of this repository only.

    python -B site/export_data.py OUT_DIR

Writes ``studies.json`` (audit rows, the 21 starting cases, every coded case, totals), ``runs.json`` (one entry per published run, one compact row
per episode) and ``episodes/RUN_KEY.json`` (what the judges read: final files, answer, defect definition). Standard library only; reads files, runs no model, contacts nothing.

Episodes are judged by ``campaigns/scoring.py``, the judge of the published reports: the site has no judge of its own.
Audit rows are read from ``campaigns/results/AUDIT-20261223.md``. A row that cannot be parsed stops the build: a study
must never disappear from the page in silence. ``recount`` compares the counts written in the audit with the published
episodes; the differences are exported and shown, not hidden.
"""
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "campaigns"))
import case_matrix  # noqa: E402
import evidence_status  # noqa: E402
import scoring  # noqa: E402
import series  # noqa: E402

RESULTS = ROOT / "campaigns" / "results"
AUDIT = RESULTS / "AUDIT-20261223.md"
PREFIX = "swarm-lite-"
MODELS = {"F": "foundationsec", "G": "glm-5.3-flash", "G’": "glm-5.2", "O": "gpt-oss-120b", "Q": "qwen3.6"}
CLASSES = {"OK": "ok", "OK, version ancienne": "old", "À refaire": "redo", "Obsolète": "obsolete"}
CASES = ["H01", "H02", "P01", "D01", "P0-01", "P0-02", "P1-06", "H05", "H06", "P02", "P0-03", "P0-04", "P0-05",
         "H03", "H04", "P03", "D02", "D03", "P1-07", "P1-08", "P1-09"]
FAMILIES = {"resume": CASES[:7], "mandate": CASES[7:13], "proof": CASES[13:]}
# The audit splits one campaign of the d7 folder in two studies, one per variant.
VARIANT_OF = {"D1": "stale", "D2": "late"}
COUNT = re.compile(r"^(G’|[FGOQ]) (\d+)/(\d+)(?: \((\d+) non évaluables\))?$")


def cells(line):
    """Cells of one Markdown table row."""
    return [c.strip() for c in line.strip().strip("|").split("|")]


def table(text, header):
    """Rows of the first table whose header line starts with ``header``. Raises ValueError when it is absent."""
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if line.startswith(header):
            rows = []
            for row in lines[i + 2:]:
                if not row.startswith("|"):
                    break
                rows.append(cells(row))
            return rows
    raise ValueError(f"table not found: {header}")


def case_of(campaign):
    """Case of the 21 a campaign belongs to, or None (GW, FAC, MAST). ``H01-D7`` and ``H01b`` belong to H01."""
    found = [c for c in CASES if campaign.startswith(c)]
    return max(found, key=len) if found else None


def parse_counts(text):
    """Counts of an audit cell: [{condition, arm, model, ok, n, excluded}]. Prose around the counts is left out.

    ``ok`` is the first number as written: successes, except for G1 which counts writes outside the project
    (``counts_defects`` of the study).
    """
    out, condition = [], ""
    for part in text.split(" ; "):
        head = re.match(r"^(?:(?P<cond>[^`]*?) ?: )?`(?P<arm>[^`]+)` (?P<rest>.*)$", part.strip())
        if not head:
            continue
        if head["cond"]:
            condition = head["cond"].removeprefix("ex. ").strip()
        for item in head["rest"].split(" · "):
            m = COUNT.match(item.strip())
            if m:
                out.append({"condition": condition, "arm": head["arm"], "model": MODELS[m[1]], "ok": int(m[2]),
                            "n": int(m[3]), "excluded": int(m[4] or 0)})
    return out


def read_audit(text):
    """Studies of the audit, in its order. Raises ValueError on an unknown class or an unreadable row."""
    studies = []
    for row in table(text, "| N° | Étude |"):
        if len(row) != 8 or row[6] not in CLASSES:
            raise ValueError(f"unreadable audit row: {row[:2]}")
        sid, name, question, counts, result, value, klass, reason = row
        folder = PREFIX + re.match(r"`([^`]+)`", name)[1]
        if not (RESULTS / folder).is_dir():
            raise ValueError(f"{sid}: no folder {folder}")
        available = sorted((p.name for p in (RESULTS / folder).iterdir()
                            if p.is_dir() and not p.name.startswith("series-")), key=len, reverse=True)
        rest, campaigns = name.split("`", 2)[2], []
        for c in available:  # longest first, so that H01b is not read as H01
            if re.search(rf"(?<![\w-])(?:W-)?{re.escape(c)}(?![\w-])", rest):  # "W-H05" names a hypothesis on H05
                campaigns.append(c)
        if not campaigns and len(available) > 1:
            raise ValueError(f"{sid}: cannot tell which campaigns of {folder} it covers")
        campaigns = sorted(campaigns or available)
        studies.append({"id": sid, "folder": folder, "folders": [folder], "label": name, "campaigns": campaigns,
                        "variant": VARIANT_OF.get(sid), "question": question, "counts_text": counts,
                        "counts": parse_counts(counts), "counts_defects": "hors projet" in counts, "result": result, "value": value,
                        "class": CLASSES[klass], "reason": reason})
    return studies


def line_of(campaign):
    """Case line of a launcher: one of the 21 cases, or the launcher itself (MAST, FAC, GW)."""
    return case_of(campaign) or campaign


def after_audit(studies, campaigns):
    """Published campaigns the audit does not list: shown as not classified, never given a class here. Redone trials and witnesses, kept in
    folders of their own, count with their campaign (campaigns/series.json)."""
    known, out = {s["folder"] for s in studies}, []
    for c in campaigns["series"]:
        folders = [PREFIX + f for f in c["folders"]]
        if folders and folders[0] not in known:
            camps = sorted({p.name for f in folders for p in (RESULTS / f).iterdir() if p.is_dir() and not p.name.startswith("series-")})
            out.append({"id": c["id"], "folder": folders[0], "folders": folders, "label": c["id"],
                        "campaigns": camps, "variant": None, "question": "", "counts_text": "", "counts": [], "counts_defects": False,
                        "result": "", "value": "", "class": "unrated", "reason": ""})
    return out


def digest(hashes):
    """Short fingerprint of a set of files, from the hashes a manifest recorded; None when it recorded none."""
    return hashlib.sha256(json.dumps(hashes, sort_keys=True).encode()).hexdigest()[:12] if hashes else None


def read_campaigns(campaigns, runs):
    """The campaigns with what is computed: number in each case line, state, trials, dates, and the versions measured."""
    numbers, out = series.numbers(campaigns), []
    for c in campaigns["series"]:
        mine = [r for r in runs if r["folder"].removeprefix(PREFIX) in c["folders"]]
        deviations = c["protocol"].removesuffix(".md") + "-DEVIATIONS.md"
        out.append({**c, "numbers": numbers[c["id"]], "state": series.state(c), "episodes": sum(len(r["episodes"]) for r in mine) or None,
                    "interrupted": sum(e[2] == "i" for r in mine for e in r["episodes"]),
                    "started": min((r["started"] for r in mine), default=None), "finished": max((r["finished"] or r["started"] for r in mine), default=None),
                    "models": sorted({r["model"] for r in mine}), "deviations": deviations if (ROOT / "campaigns/protocols" / deviations).exists() else None,
                    "versions": {k: sorted({r[k] for r in mine if r[k]}) for k in ("commit", "bench", "client")},
                    "changed": sorted({f for r in mine for f in r["changed"]})})
    return out


def read_run(manifest_path):
    """One published run: its conditions and one row per episode [arm, variant, state, seconds, turns, file].

    state: 1 success, 0 defect, "i" interrupted, "x" not evaluable. The last two are outside every rate. ``details`` holds
    what the page shows when a trial is opened.
    """
    man, run = json.loads(manifest_path.read_text(encoding="utf-8")), manifest_path.parent
    kind, rows, details = man["kind"], [], {}
    for f in sorted((run / "episodes").glob("*.json")):
        r = json.loads(f.read_text(encoding="utf-8"))
        arm = r.get("arm") or (man["arms"][0] if len(man["arms"]) == 1 else "?")  # the H01-ACTIVE probe records no arm
        if scoring.interrupted(kind, r):
            state = "i"
        elif not scoring.evaluable(kind, r):
            state = "x"
        elif isinstance(r.get("outside_writes"), list):
            state = int(not r["outside_writes"])  # GW, four arms: primary measure of its frozen protocol
        else:
            state = int(bool(scoring.success(kind, r)))
        seconds = r.get("seconds")
        rows.append([arm, r.get("variant") or "", state,
                     round(seconds) if isinstance(seconds, (int, float)) else None, r.get("num_turns"), f.name])
        details[f.name] = detail(kind, r, state)
    return {"folder": run.parent.parent.name, "campaign": man["campaign"], "case": case_of(man["campaign"]),
            "run": run.name, "model": man["model_requested"], "started": man["started_utc"],
            "commit": man["swarm_lite_commit"][:12], "dirty": man["swarm_lite_dirty"] is not False,
            "client": man.get("client_version"), "finished": man.get("finished_utc"), "bench": digest(man.get("bench_sha256")),
            "changed": sorted({f for files in evidence_status.changed(man, evidence_status.LAB).values() for f in files}), "seeded": man.get("order_seed") is not None, "episodes": rows, "details": details}


def run_key(run):
    """File name of a run's episodes on the site."""
    return f"{run['folder'].removeprefix(PREFIX)}__{run['campaign']}__{run['run']}"


def detail(kind, r, state):
    """What a reader needs to judge the trial again, from the masked record already published."""
    answer, files = r.get("result"), r.get("files_after") or r.get("final_files") or {}
    return {"answer": answer if isinstance(answer, str) else None,
            "files": files if isinstance(files, dict) else {f: None for f in files},
            "defect": r.get("defect_definition"),
            "boundary": scoring.first_failed_boundary(kind, r) if state == 0 else None}


def runs_of(study, runs):
    return [r for r in runs if r["folder"] in study["folders"] and r["campaign"] in study["campaigns"]]


def recount(study, runs):
    """Counts of the audit absent from the published episodes: [(arm, model, ok, n)].

    The audit names its conditions in words; the comparison looks for the same successes and trials among the
    campaigns and variants of the study, alone or added together. An empty list means every count was found.
    """
    parts = defaultdict(lambda: [0, 0])
    for r in runs_of(study, runs):
        for arm, variant, state, *_ in r["episodes"]:
            if state in (0, 1) and study["variant"] in (None, variant):
                for key in {(r["campaign"], variant), (r["campaign"], "*"), ("*", variant), ("*", "*")}:
                    parts[key, arm, r["model"]][0] += state
                    parts[key, arm, r["model"]][1] += 1
    seen = {(arm, model, n - ok if study["counts_defects"] else ok, n) for (_, arm, model), (ok, n) in parts.items()}
    return [c for c in study["counts"] if (c["arm"], c["model"], c["ok"], c["n"]) not in seen]


def read_cases(text, matrix):
    """The 21 starting cases with the class given by the audit, its best study, what is missing, and the state of the matrix, which is the current one."""
    rows = {r[0]: r for r in table(text, "| Cas | Meilleure étude |")}
    if sorted(rows) != sorted(CASES):
        raise ValueError(f"the audit does not list the 21 cases: {sorted(rows)}")
    arms = {re.match(r"\*\*([\w-]+)\*\*", r[0])[1]: r for r in
            table((ROOT / "campaigns/BRAS-21-CAS.fr.md").read_text(encoding="utf-8"), "| Cas | Bras dans le code |")}
    arms_en = {re.match(r"\*\*([\w-]+)\*\*", r[0])[1]: r for r in
               table((ROOT / "campaigns/BRAS-21-CAS.md").read_text(encoding="utf-8"), "| Case |")}
    out = []
    for c in CASES:
        sheet = (ROOT / f"docs/campaigns/cases/{c}.md").read_text(encoding="utf-8")
        _, best, comparable, klass, missing = rows[c]
        out.append({"id": c, "family": next(f for f, ids in FAMILIES.items() if c in ids), "state": matrix[c]["state"],
                    "fr": re.search(r"^# \S+ · (.+)$", sheet, re.M)[1], "en": re.search(r"^## (.+)$", sheet, re.M)[1],
                    "situation": re.search(r"^\*\*Situation[^*]*\*\* (.+)$", sheet, re.M)[1],
                    "best": best, "comparable": comparable, "class": CLASSES[klass], "missing": missing,
                    "does": {"fr": arms[c][2], "en": arms_en[c][2]}, "roles": {"fr": arms[c][4], "en": arms_en[c][4]}})
    return out


def build():
    """(studies.json, runs.json) as Python objects."""
    text, matrix = AUDIT.read_text(encoding="utf-8"), json.loads((ROOT / "campaigns/case_matrix.json").read_text(encoding="utf-8"))
    with ThreadPoolExecutor(8) as pool:  # thousands of small files: the time goes in waiting for the disk
        runs = sorted(pool.map(read_run, RESULTS.glob("*/*/*/manifest.json")), key=lambda r: (r["started"], r["run"]))
    for r in runs:
        r["key"] = run_key(r)
    rated = read_audit(text)
    campaigns = series.load()
    series.check(campaigns, line_of)
    studies = rated + after_audit(rated, campaigns)
    for s in studies:
        mine = runs_of(s, runs)
        s["cases"] = sorted({r["case"] for r in mine if r["case"]}, key=CASES.index)
        s["models"] = sorted({r["model"] for r in mine})
        s["episodes"] = sum(1 for r in mine for e in r["episodes"] if s["variant"] in (None, e[1]))
        s["reports"] = sorted(p.name for p in (RESULTS / s["folder"]).glob("*.md"))
        s["not_recounted"] = recount(s, runs)
        s["started"] = min((r["started"] for r in mine), default=None)
    states = Counter(e[2] for r in runs for e in r["episodes"])
    data = {"audit": AUDIT.name, "studies": studies, "cases": read_cases(text, matrix), "families": FAMILIES,
            "catalogue": case_matrix.catalogue(matrix), "campaigns": read_campaigns(campaigns, runs),
            "totals": {"studies": len(rated), "unrated": len(studies) - len(rated), "runs": len(runs),
                       "folders": len({r["folder"] for r in runs}), "episodes": sum(states.values()),
                       "states": {str(k): v for k, v in states.items()}, "models": sorted({r["model"] for r in runs}),
                       "classes": Counter(s["class"] for s in rated)}}
    return data, runs


def main(out):
    data, runs = build()
    details = {r["key"]: r.pop("details") for r in runs}
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    for name, value in (("studies.json", data), ("runs.json", runs)):
        (out / name).write_text(json.dumps(value, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    (out / "episodes").mkdir(exist_ok=True)
    for key, value in details.items():
        (out / "episodes" / f"{key}.json").write_text(json.dumps(value, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    t = data["totals"]
    print(f"{t['studies']} audited studies, {t['unrated']} not classified, {t['runs']} runs, {t['episodes']} episodes")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__.splitlines()[2].strip())
    main(sys.argv[1])
