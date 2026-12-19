"""Copy campaign syntheses (not raw work) into the repository, as public proof.

Usage: publish_results.py DEST RAW_ROOT [RAW_ROOT ...]

For every finished run (resultats.md present) under each RAW_ROOT, writes
DEST/<root name>/<campaign>/<run>/ with: manifest.json, resultats.md,
resultats.csv, order.txt when present, and episodes.sha256 (SHA-256 of every
raw episode file, which stays on the raw volume). For every series-* folder:
protocol.sha256, plan.tsv. Also copies each root's RESULTATS.md, CONFIRMATION.md
(confirm.py report), NAMED-FACTS.md (named_facts.py report), BILAN-*.md (bilan.py reports) and agregat/AGREGAT.md + agregat.csv when present, and writes DEST/PROVENANCE.md.

Raw episodes, work folders and logs are never copied. Local paths, the local
launcher path and the internal names listed in PUBLISH_MASK_TERMS are masked; source.sha256 keeps the
SHA-256 of each original (unmasked) file so the raw copy can be checked
privately. Hand-maintained pages (``KEEP``, e.g. STATUS.md) are carried over unchanged.
Everything is written to DEST.staging and swapped in only when no
masked pattern remains anywhere; otherwise exit 3 and DEST is left unchanged. Runs in progress are skipped.
"""
import hashlib, json, re, shutil, sys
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


KEEP = ("STATUS.md",)  # written by hand, never generated: preserved across publications


class Refused(Exception):
    """A masked pattern survived masking: nothing is published."""


def sha(data):
    return hashlib.sha256(data).hexdigest()


def mask(text):
    for pat, rep in MASKS:
        text = pat.sub(rep, text)
    return text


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
    final, roots = Path(sys.argv[1]), [Path(p) for p in sys.argv[2:]]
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
            for name in ("manifest.json", "resultats.md", "resultats.csv", "order.txt"):
                if (run / name).exists():
                    put(run / name, out / name, record)
            eps = sorted((run / "episodes").glob("*.json"))
            (out / "episodes.sha256").write_text("".join(f"{sha(e.read_bytes())}  {e.name}\n" for e in eps))
            (out / "source.sha256").write_text("\n".join(record) + "\n")
            counts["runs"] += 1
            counts["episodes"] += len(eps)
        for ser in sorted(root.glob("series-*")):
            record = []
            for name in ("plan.tsv", "protocol.sha256"):
                if (ser / name).exists():
                    put(ser / name, base / ser.name / name, record)
            (base / ser.name / "source.sha256").write_text("\n".join(record) + "\n")
            counts["series"] += 1
        record = []
        for top in ["RESULTATS.md", "CONFIRMATION.md", "NAMED-FACTS.md"] + sorted(f.name for f in root.glob("BILAN-*.md")):
            if (root / top).exists():
                put(root / top, base / top, record)
        for name in ("AGREGAT.md", "agregat.csv"):
            if (root / "agregat" / name).exists():
                put(root / "agregat" / name, base / "agregat" / name, record)
        if record:
            (base / "source.sha256").write_text("\n".join(record) + "\n")
    (dest / "PROVENANCE.md").write_text(
        "# Provenance des synthèses de campagne\n\n"
        "Ces dossiers sont des **synthèses** produites par `campaigns/publish_results.py`. Les épisodes bruts, "
        "dossiers de travail et journaux restent sur le volume de preuves (non publié).\n\n"
        "- `episodes.sha256` : empreinte de chaque épisode brut ; une copie brute peut être vérifiée avec "
        "`sha256sum -c episodes.sha256` dans son dossier `episodes/`.\n"
        "- `source.sha256` : empreinte de chaque fichier d’origine avant masquage.\n"
        "- Masquage : chemins locaux, chemin du lanceur local et noms internes de passerelle remplacés par "
        "`<local path>`, `<local launcher>`, `<gateway>`, `<served alias>`, `<raw volume path>`. Rien d’autre "
        "n’est modifié ; la publication est refusée si un motif masqué subsiste.\n"
        "- Les exécutions en cours ne sont pas publiées.\n")
    return counts


if __name__ == "__main__":
    main()
