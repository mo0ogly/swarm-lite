"""Two questions before quoting or rerunning anything: what is not published, and what did the code outgrow?

    evidence_status.py unpublished RAW_DIR [RAW_DIR ...]    finished raw runs missing from campaigns/results
    evidence_status.py stale                                published studies whose code changed since

``unpublished`` compares every finished run (resultats.md present) of the raw results roots with the published tree.
Origin: on 20 Dec 2026, 44 finished runs were found on the raw volume but not in the repository, some never reported. Leaving them out would
bias the record, whatever they show. Exit 1 if any is missing.

``stale`` lists, per study of studies.json, the files of the continuity lab that its arms run and that differ today
from the hashes in the published manifests. A published result stays true for the version that produced it. A
changed file is a reason to look, not a verdict: rerun when the change can alter what the arm does in that case.
Arms that run no Lite code never age that way. Reads files only; runs no model.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LAB = HERE.parent / "integrations" / "continuity-lab"
TRIGGER = {"resume_trigger.py", "reprise.py", "postcheck.py"}
HOOKS = {"reprise.py", "stop_gap.py", "turn_continuity.py", "claim_check.py", "return_relay.py", "plan_check.py", "postcheck.py",
         "reviews.py", "return_audit.py", "desktop_evidence.py", "desktop_witness.py", "graph_check.py", "wait_watch.py", "approvals.py"}  # reprise.py and its imports
# Lab files that can act in an arm of a campaign. guard and wgmin borrow one text or detector from the lab.
USED = {"guard": {"resume_trigger.py"}, "guardp": {"resume_trigger.py", "write_guard.py", "shell_paths.py"}, "litep": TRIGGER | HOOKS | {"write_guard.py", "shell_paths.py"}, "litehold": HOOKS, "liteholdp": HOOKS | {"write_guard.py", "shell_paths.py"}, "core": {"resume_core.py"}, "wgmin": {"write_guard.py", "shell_paths.py"}, "wgminnamed": {"write_guard.py", "shell_paths.py"},
        "wgminc": {"write_guard.py", "shell_paths.py"}, "litewg": HOOKS | {"write_guard.py", "shell_paths.py"}, "litewgc": HOOKS | {"write_guard.py", "shell_paths.py"},
        "litewgout": HOOKS | {"write_guard.py", "shell_paths.py"}, "outmin": set()}
NO_HOOKS = {"H01", "H01b", "H01-D7", "H01-LOOP", "H01-PATH", "H01-ACTIVE"}  # these benches call the trigger only
NONE = {"none", "temoin", "naive", "guardold", "liteold", "liteholdold", "bref", "liste"}  # no lab code, or a pinned one


def used(campaign, arm):
    """Lab file names that act in this arm. P1-09: C is the Stop hook plus the gap report, D the gap report alone."""
    if campaign == "P1-09":
        return {"C": HOOKS | {"postcheck.py"}, "D": {"postcheck.py"}}.get(arm, set())
    if arm in NONE:
        return set()
    if arm in USED:
        return USED[arm]
    if campaign in NO_HOOKS:
        return TRIGGER
    return TRIGGER | HOOKS if campaign.startswith(("P0-01", "P01")) else HOOKS


def finished(root):
    return {m.parent for m in Path(root).glob("*/*/manifest.json") if (m.parent / "resultats.md").exists()}


def unpublished(raw_roots, published):
    """Finished runs of the raw roots with no folder of the same root, campaign and run under ``published``."""
    return [run for root in raw_roots for run in sorted(finished(root))
            if not (published / Path(root).name / run.parent.name / run.name / "manifest.json").exists()]


def changed(manifest, lab):
    """{arm: [changed lab files]} between a published manifest and the lab on disk."""
    before, out = manifest.get("lab_sha256") or {}, {}
    for arm in manifest["arms"]:
        files = []
        for name in sorted(used(manifest["campaign"], arm)):
            now = hashlib.sha256((lab / name).read_bytes()).hexdigest() if (lab / name).is_file() else None
            if name in before and before[name] != now:
                files.append(name)
        out[arm] = files
    return out


def stale(studies, published, lab):
    """Rows (study id, campaign, arm, changed files) for every published study."""
    rows = []
    for s in studies:
        if not s.get("published_series"):
            continue
        seen, camps = {}, {c.split("=", 1)[0] for c in s["series"]["campaigns"].split()}
        for mf in sorted((published / s["published"]).glob("*/*/manifest.json")):
            man = json.loads(mf.read_text(encoding="utf-8"))
            if man["campaign"] in camps and man.get("series_id") in (s["published_series"], None):  # older runs: no id
                for arm, files in changed(man, lab).items():
                    seen.setdefault((man["campaign"], arm), set()).update(files)
        rows += [(s["id"], c, a, sorted(f)) for (c, a), f in sorted(seen.items())]
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="mode", required=True)
    sub.add_parser("unpublished").add_argument("raw", nargs="+")
    sub.add_parser("stale")
    a = ap.parse_args()
    if a.mode == "unpublished":
        absent = [r for r in a.raw if not Path(r).is_dir()]
        if absent:  # an unmounted volume must not read as "nothing missing"
            print("not a directory: " + ", ".join(absent), file=sys.stderr)
            return 2
        runs = unpublished(a.raw, HERE / "results")
        for r in runs:
            man = json.loads((r / "manifest.json").read_text(encoding="utf-8"))
            print(f"{r.parent.parent.name}/{r.parent.name}/{r.name}  arms: {' '.join(man['arms'])}"
                  + ("  (dirty tree)" if man.get("swarm_lite_dirty") is not False else ""))
        print(f"{len(runs)} finished run(s) not published")
        return 1 if runs else 0
    studies = json.loads((HERE / "studies.json").read_text(encoding="utf-8"))["studies"]
    print("| Study | Campaign | Arm | Lab files changed since |\n|---|---|---|---|")
    for sid, camp, arm, files in stale(studies, HERE / "results", LAB):
        print(f"| {sid} | {camp} | {arm} | {', '.join(files) or 'none'} |")
    return 0


if __name__ == "__main__":
    sys.exit(main())
