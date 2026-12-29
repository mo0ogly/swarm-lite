#!/usr/bin/env python3
"""Publish the private launchers of trial series, masked. Usage: publish_launchers.py SOURCE DEST NAME.sh...

A launcher is the script that queued one series: which frozen commit, which seeds, which checks before the first trial. DEST gets a
readable copy of each and INDEX.md, with the SHA-256 of the private original. Masked: the disk and home paths, the disk identity,
the address of the model service, the names in PUBLISH_MASK_TERMS and PUBLISH_MASK_NAMES (never written in this public file), quotes of private messages.
When anything private is left, or a script is no longer valid shell, exit 3 and DEST is not touched. A masked copy is for reading and adapting: it does not run as it is.
"""
import hashlib
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

VOLUME, HOME = "/mnt/trials", "$HOME"
# In comments only: the same words in the code could be an argument.
QUOTES = [(re.compile(p), r) for p, r in ((r" *\((?:\"[^\"]*\"(?:, then (?=\"))?|«[^»]*»)+\)", ""), (r"\bOn Fabrice's (?:go|decision) of\b", "Approved on"),
                                          (r"\bon Fabrice's (?:go|decision) of\b", "approved on"), (r"Fabrice's go", "approval"), (r"pproved by Fabrice on", "pproved on"))]


def extra_names():
    return [n.strip() for n in os.environ.get("PUBLISH_MASK_NAMES", "").split(",") if len(n.strip()) >= 3]


def masks(terms):
    out = [(r"/run/media/[^/\s\"']+/[^/\s\"';:)]+", VOLUME), (r"/home/[^\s\"';:)]*/\.swarm-fixtures", VOLUME + "/frozen"), (r"/home/[^/\s\"';:)]+", HOME),
           (r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b", "DISK-UUID"),
           (r"\bVPN\b", "network")]
    for t in terms:
        t = re.escape(t)
        out += [(rf"(?:[\w-]+\.)*{t}(?:\.[\w-]+)+", "MODEL-HOST"), (rf"[\w-]*{t}[\w-]*", "MODEL-CLIENT")]
    out += [(rf"\b{re.escape(n)}\b", "PRIVATE-NAME") for n in extra_names()]
    return [(re.compile(p, re.I), r) for p, r in out]


def mask(text, terms):
    lines = []
    for line in text.split("\n"):
        code, sign, comment = line.partition("# ")
        for pattern, by in QUOTES if not code.strip() else ():
            comment = pattern.sub(by, comment)
        lines.append(code + sign + comment)
    text = "\n".join(lines)
    for pattern, by in masks(terms):
        text = pattern.sub(lambda m: by, text)
    return text


def broken(text):
    """True when the masked script is no longer valid shell."""
    return os.name == "posix" and subprocess.run(["bash", "-n"], input=text, text=True, capture_output=True).returncode != 0


def left(text, terms):
    """What is still private in a masked text."""
    names = [t for t in (*terms, os.environ.get("USER", ""), *extra_names()) if len(t) >= 3]
    private = [r"/run/media/", r"/home/", r"/tmp/(?=claude|user)", r"\b(?:\d{1,3}\.){3}\d{1,3}\b", r"\bsk-\w{8}", r"\bBearer\s", r"[\w.+-]+@[\w-]+\.\w{2,}",
               *(re.escape(n) for n in names)]
    return sorted({m.group(0) for p in private for m in re.finditer(p, text, re.I)})


def main(argv):
    if "PUBLISH_MASK_TERMS" not in os.environ or len(argv) < 3:
        print(__doc__ if len(argv) < 3 else "set PUBLISH_MASK_TERMS (comma-separated internal names to hide)", file=sys.stderr)
        return 2
    source, dest, names = Path(argv[0]), Path(argv[1]), sorted(set(argv[2:]))
    terms = [t.strip() for t in os.environ["PUBLISH_MASK_TERMS"].split(",") if t.strip()]
    rows, texts, bad = [], {}, []
    for name in names:
        raw = (source / name).read_bytes()
        text = mask(raw.decode(), terms)
        bad += [f"{name}: masking broke its syntax"] if broken(text) else []
        bad += [f"{name}: {x}" for x in left(text, terms)]
        texts[name] = text
        protocols = sorted({p for p in re.findall(r"protocols/([\w.-]+\.md)", text) if (Path(__file__).parent / "protocols" / p).exists()})
        rows.append(f"| [{name}]({name}) | {', '.join(f'[{p[:-3]}](../protocols/{p})' for p in protocols) or '-'} | `{hashlib.sha256(raw).hexdigest()}` |")
    if bad:
        print("refused, private or broken:\n  " + "\n  ".join(bad), file=sys.stderr)
        return 3
    texts["INDEX.md"] = "\n".join(["# Launchers / Lanceurs", "", "Written by `campaigns/publish_launchers.py`. Écrit par `campaigns/publish_launchers.py`.", "",
                                   "| Launcher / Lanceur | Protocol / Protocole | SHA-256, private original / original privé |", "|---|---|---|", *rows, ""])
    dest.mkdir(parents=True, exist_ok=True)
    for name, text in texts.items():
        with tempfile.NamedTemporaryFile("w", dir=dest, delete=False, encoding="utf-8", newline="\n") as f:
            f.write(text)
        os.chmod(f.name, 0o644)
        os.replace(f.name, dest / name)
    print(f"{len(names)} launchers published in {dest}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
