"""Copy campaign syntheses (not raw work) into the repository, as public proof.

Usage: publish_results.py DEST RAW_ROOT [RAW_ROOT ...] [--replace]

DEST is rewritten whole: give every root that must stay published. A published folder missing from the roots
refuses the run (exit 4, DEST unchanged) unless --replace says that it must go.

For every finished run (resultats.md present) under each RAW_ROOT, writes
DEST/<root name>/<campaign>/<run>/ with: manifest.json, resultats.md,
resultats.csv, order.txt, server.jsonl and not-run.txt when present, episodes/*.json (every episode record, masked)
and episodes.sha256 (SHA-256 of every raw, unmasked episode file, which stays on the raw volume). For every series-* folder:
protocol.sha256, plan.tsv, series.json (protocol version). Also copies each root's RESULTATS.md, CONFIRMATION*.md
(confirm.py / p001_concision.py reports), NAMED-FACTS.md (named_facts.py report), BILAN-*.md (bilan.py reports), RAPPORT-*.md (descriptive pilot reports, e.g. invoice_report.py) and agregat/AGREGAT.md + agregat.csv when present, and writes DEST/PROVENANCE.md.

A ":" in the name of an episode file becomes "-" (Windows cannot check such a file out); episodes.sha256 keeps the raw name.
Episode records are masked string by string inside the parsed JSON (keys, numbers and structure
unchanged), so every analysis script runs on the published tree. Work folders, client transcripts
and logs are never copied. Local paths, the local launcher path, this machine's user and host names
and the internal names listed in PUBLISH_MASK_TERMS are masked; source.sha256 keeps the
SHA-256 of each original (unmasked) file so the raw copy can be checked
privately. Hand-maintained pages (``KEEP``, e.g. STATUS.md) are carried over unchanged.
Everything is written to DEST.staging and swapped in only when no
masked pattern remains anywhere; otherwise exit 3 and DEST is left unchanged. Runs in progress are skipped.
"""
import getpass, hashlib, json, re, shutil, socket, sys
from pathlib import Path

import os

# Internal names to hide (gateway, served aliases) come from the environment, never from this
# public file: PUBLISH_MASK_TERMS="name1,name2". "name-xxx" becomes <served alias>, "name" <gateway>.
TERMS = [t.strip() for t in os.environ.get("PUBLISH_MASK_TERMS", "").split(",") if t.strip()]
MASKS = [(re.compile(r"/home/[^/\s]+/\.local/bin/[A-Za-z0-9_.-]+"), "<local launcher>")]
for t in TERMS:
    MASKS += [(re.compile(re.escape(t) + r"-[A-Za-z0-9_-]+", re.I), "<served alias>"),
              (re.compile(re.escape(t) + r"[A-Za-z0-9_-]*", re.I), "<gateway>")]
MASKS += [(re.compile(r"/run/media/[^\s`\"|)\]]+"), "<raw volume path>"),
          (re.compile(r"/home/[^\s`\"|)\]]+"), "<local path>")]
FORBIDDEN = re.compile("|".join([r"/home/", r"/run/media/", r"/tmp/"] + [re.escape(t) for t in TERMS]), re.I)
# Episode records hold free text written by agents and clients: more patterns are masked, and any
# address, credential-like string or identity left over refuses the whole publication.
# PUBLISH_MASK_NAMES="name1,name2" adds local names (a volume, a person) to this machine's user and host.
IDENTITY = sorted({t for t in [getpass.getuser(), socket.gethostname(), *os.environ.get("PUBLISH_MASK_NAMES", "").split(",")]
                   if len(t) >= 3 and t != "root"}, key=len, reverse=True)
# Records cut long texts: a name may end a string cut short ("...rw- 2 somebo").
CUT = [rf"(?<![A-Za-z0-9]){re.escape(t[:n])}\Z" for t in IDENTITY for n in range(len(t) - 1, 3, -1)]
DASH = "[-\u2010-\u2015]"  # agents sometimes typeset paths with non-breaking hyphens
EPISODE_MASKS = [(re.compile(rf"{DASH}(?:home|run{DASH}media){DASH}(?:\w|{DASH})*"), "<encoded local path>")] + MASKS + [
    (re.compile(r"/(?:home|run/media|tmp)(?:/[^\s`\"|)\]]*)?(?![A-Za-z0-9_-])"), "<local path>")] + [
    (re.compile(x, re.I), "<local name>") for x in CUT + [re.escape(t) for t in IDENTITY]]  # cut names first: a user name may start a host name
EPISODE_MASKS.append((re.compile(r"(?<=connect to host )[^\s:]+(?::\d+)?"), "<address>"))
EPISODE_MASKS.append((re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}(?::\d+)?\b"), "<address>"))  # e.g. a client's network error (20 Dec 2026)
EPISODE_FORBIDDEN = [FORBIDDEN, re.compile(
    r"-home-|-run-media-|\b(?:\d{1,3}\.){3}\d{1,3}\b|\bghp_\w{8}|\bsk-(?:ant|proj)-|\bBearer\s+\w{8}|\beyJ\w{12}"
    # An address starts its token, or follows an escaped \\n, \\r, \\t of the JSON text: "\\n@pkg.attr" is a decorator
    # after a newline, not the address "n@pkg.attr", while "\\na.b@example.org" still refuses (GW, 21 Dec 2026).
    r"|(?:(?<=\\[nrt])|(?<![\\\w.+-]))[\w.+-]+@(?!anthropic\.com\b)[\w-]+\.[A-Za-z]{2,}"), *(re.compile(re.escape(t), re.I) for t in IDENTITY)]

KEEP = ("STATUS.md", "STATUS.en.md", "TRAVAIL-UTILE.md", "AUDIT-20261223.md")  # written by hand, never generated: preserved across publications


class Refused(Exception):
    """A masked pattern survived masking: nothing is published."""


def sha(data):
    return hashlib.sha256(data).hexdigest()


def mask(text):
    for pat, rep in MASKS:
        text = pat.sub(rep, text)
    return text


def mask_json(value):
    """Mask every string of a parsed JSON value, keys included; numbers and structure are unchanged."""
    if isinstance(value, dict):
        return {mask_json(k): mask_json(v) for k, v in value.items()}
    if isinstance(value, list):
        return [mask_json(v) for v in value]
    if isinstance(value, str):
        for pat, rep in EPISODE_MASKS:
            value = pat.sub(rep, value)
    return value


def portable(names):
    """Published name of each episode file, in the same order. Raise Refused when two of them would become one."""
    out = [n.replace(":", "-") for n in names]
    if len(set(out)) != len(out):
        raise Refused("refused: two episode files would get the same published name")
    return out


def put_episode(src, dst):
    """Write one masked episode record. Raise Refused on unreadable JSON, merged keys or a residue."""
    try:
        raw = json.loads(src.read_text(encoding="utf-8"))
    except ValueError:
        raise Refused(f"refused: unreadable episode {src}") from None
    out = mask_json(raw)
    if count_nodes(out) != count_nodes(raw):
        raise Refused(f"refused: masking merged two keys in {src}")
    text = json.dumps(out, ensure_ascii=False, indent=1) + "\n"
    for pat in EPISODE_FORBIDDEN:
        left = pat.search(text)
        if left:
            raise Refused(f"refused: residue {left.group(0)!r} in {src}")
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(text, encoding="utf-8")


def count_nodes(value):
    """Number of values in a parsed JSON document, to detect keys lost by masking."""
    inner = value.values() if isinstance(value, dict) else value if isinstance(value, list) else ()
    return 1 + sum(count_nodes(v) for v in inner)


def put(src, dst, record):
    """Mask one text file into dst; record the original's SHA-256. Refuse on residue."""
    raw = src.read_bytes()
    out = mask(raw.decode("utf-8")).replace("\r\n", "\n")  # LF in the repository; source.sha256 keeps the original
    left = FORBIDDEN.search(out)
    if left:
        raise Refused(f"refused: residue {left.group(0)!r} in {src}")
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(out, encoding="utf-8")
    record.append(f"{sha(raw)}  {dst.name}")


def main():
    if "PUBLISH_MASK_TERMS" not in os.environ:
        print("set PUBLISH_MASK_TERMS (comma-separated internal names to hide, or empty after checking)",
              file=sys.stderr)
        sys.exit(2)
    args = [a for a in sys.argv[1:] if a != "--replace"]
    final, roots = Path(args[0]), [Path(p) for p in args[1:]]
    lost = sorted(d.name for d in final.iterdir() if d.is_dir() and d.name not in {r.name for r in roots}) if final.is_dir() else []
    if lost and "--replace" not in sys.argv[1:]:
        print("refused: DEST is rewritten whole and these published folders are not among the roots given: " + ", ".join(lost)
              + ". Give every root, or --replace to drop them.", file=sys.stderr)
        sys.exit(4)
    dest = final.with_name(final.name + ".staging")
    shutil.rmtree(dest, ignore_errors=True)
    try:
        counts = publish(dest, roots)
    except Refused as err:
        shutil.rmtree(dest, ignore_errors=True)
        print(err, file=sys.stderr)
        sys.exit(3)
    for name in KEEP:  # hand-maintained pages live beside the syntheses: carry them over
        if (final / name).is_file() and not (dest / name).exists():
            shutil.copy2(final / name, dest / name)
    old = final.with_name(final.name + ".previous")
    shutil.rmtree(old, ignore_errors=True)
    if final.exists():
        final.rename(old)
    dest.rename(final)
    shutil.rmtree(old, ignore_errors=True)
    print(json.dumps(counts))


def publish(dest, roots):
    """Write every synthesis under dest; raise Refused on any residue."""
    counts = {"runs": 0, "episodes": 0, "series": 0, "skipped": 0}
    for root in roots:
        base = dest / root.name
        for mf in sorted(root.glob("*/*/manifest.json")):
            run = mf.parent
            if not (run / "resultats.md").exists():
                counts["skipped"] += 1
                continue
            out = base / run.parent.name / run.name
            record = []
            for name in ("manifest.json", "resultats.md", "resultats.csv", "order.txt", "server.jsonl", "not-run.txt"):
                if (run / name).exists():
                    put(run / name, out / name, record)
            eps = sorted((run / "episodes").glob("*.json"))
            (out / "episodes.sha256").write_text("".join(f"{sha(e.read_bytes())}  {e.name}\n" for e in eps))
            for e, name in zip(eps, portable([e.name for e in eps])):
                put_episode(e, out / "episodes" / name)
            (out / "source.sha256").write_text("\n".join(record) + "\n")
            counts["runs"] += 1
            counts["episodes"] += len(eps)
        for ser in sorted(root.glob("series-*")):
            record = []
            for name in ("plan.tsv", "protocol.sha256", "series.json"):
                if (ser / name).exists():
                    put(ser / name, base / ser.name / name, record)
            (base / ser.name / "source.sha256").write_text("\n".join(record) + "\n")
            counts["series"] += 1
        record = []
        for top in ["RESULTATS.md", "CONFIRMATION.md", "NAMED-FACTS.md"] + sorted(f.name for f in root.glob("CONFIRMATION-*.md")) + sorted(f.name for f in root.glob("BILAN-*.md")) + sorted(f.name for f in root.glob("RAPPORT-*.md")):
            if (root / top).exists():
                put(root / top, base / top, record)
        for name in ("AGREGAT.md", "agregat.csv"):
            if (root / "agregat" / name).exists():
                put(root / "agregat" / name, base / "agregat" / name, record)
        if record:
            (base / "source.sha256").write_text("\n".join(record) + "\n")
    (dest / "PROVENANCE.md").write_text(
        "# Provenance des synthèses de campagne\n\n"
        "Ces dossiers sont des **synthèses** produites par `campaigns/publish_results.py`, avec les "
        "**enregistrements d’épisodes masqués** (décision de l’opérateur, 19 décembre 2026). Les originaux non "
        "masqués, les transcriptions du client, les dossiers de travail et les journaux restent sur le volume de "
        "preuves (non publié).\n\n"
        "- `episodes/*.json` : ce que le banc a enregistré et que les juges lisent. Les analyses se refont sur ce "
        "dossier, sans modèle : voir `campaigns/USAGE.fr.md`, « Refaire les analyses depuis les données publiées ».\n"
        "- `episodes.sha256` : empreinte de chaque épisode **avant** masquage. Elle ne correspond donc pas aux "
        "fichiers publiés ; elle sert à vérifier une copie brute. Un « : » dans un nom de fichier d’essai devient « - » (interdit sous Windows) ; `episodes.sha256` garde le nom d’origine.\n"
        "- `source.sha256` : empreinte de chaque fichier d’origine avant masquage.\n"
        "- Masquage : chemins locaux, chemin du lanceur local et noms internes de passerelle remplacés par "
        "`<local path>`, `<local launcher>`, `<gateway>`, `<served alias>`, `<raw volume path>` ; dans les épisodes, aussi `<encoded local path>` et `<local name>`. Rien d’autre "
        "n’est modifié ; la publication est refusée si un motif masqué subsiste.\n"
        "- Les exécutions en cours ne sont pas publiées.\n")
    return counts


if __name__ == "__main__":
    main()
