"""Which tasks a shell command would deliver, for the write guard: a delivery is an act, and often no file is written.

Config, in ``write-guard.json`` (all but ``program`` and ``argument`` optional):

    "deliveries": {"B": {"program": "livrer.sh", "argument": "B", "reads": ["etat"],
                         "query": ["./contrat.sh"], "in_force": "^B : mandat accordé"}}

``program`` is the file name of the command that delivers, ``argument`` the word that names the task. ``reads``: first words after which
the program only reads. ``query`` asks for the mandate at the very moment of the delivery (operator_query.py) and ``in_force`` must be
found in its answer. The ledger must also call the task ready, as for a write.

A loop, a variable or ``xargs`` hides the task: every task of that program then counts. A script file that already exists is read.
Limits: the command is read as text; a program that calls the service by itself is not seen; asking then delivering is not atomic.
"""
import os
import re
import shlex
from pathlib import Path

from operator_query import valid, valid_pattern

KEYS = {"program", "argument", "reads", "query", "in_force"}
WRAPPERS = {"bash", "sh", "dash", "zsh", "env", "sudo", "nohup", "time", "exec", "command", "do", "then", "else", "if", "while", "until", "!", "{", "(", "source", "."}
SCRIPT_BYTES = 65536  # technical bound: a longer script is not read
OPAQUE = re.compile(r"[$`*?\[{]")


def validate(value):
    """The section unchanged; ValueError when unusable."""
    if not isinstance(value, dict):
        raise ValueError("invalid deliveries")
    for row in value.values():
        if (not isinstance(row, dict) or not {"program", "argument"} <= set(row) <= KEYS or ("query" in row) != ("in_force" in row)
                or not all(isinstance(row[k], str) and row[k] and "/" not in row[k] and not re.search(r"\s", row[k]) for k in ("program", "argument"))
                or not isinstance(row.get("reads", []), list) or not all(isinstance(w, str) and w for w in row.get("reads", []))
                or "query" in row and not (valid(row["query"]) and valid_pattern(row["in_force"]))):
            raise ValueError("invalid deliveries")
    return value


def _words(part):
    try:
        return shlex.split(part, comments=True)
    except ValueError:
        return part.split()


def _calls(text, programs, folder, depth=1):
    """(program, words after it, hidden) for each call of one of ``programs`` in a shell text. ``hidden``: its words come from elsewhere."""
    for part in re.split(r"[;&|\n]+|\$\(|`|\)", text):
        words = _words(part)
        hidden = False
        while words:
            word = words[0]
            if word == "xargs":
                hidden = True
            elif word not in WRAPPERS and not word.startswith("-") and not re.fullmatch(r"\w+=.*", word, re.S) and not (hidden and not Path(word).name in programs):
                break
            words = words[1:]
        if not words:
            continue
        name = os.path.basename(words[0])
        if name in programs:
            yield name, words[1:], hidden
        elif OPAQUE.search(words[0]) and any(p in text for p in programs):  # p=livrer.sh; ./$p B
            yield from ((p, words[1:], True) for p in programs if p in text)
        elif depth and folder:
            file = Path(folder) / words[0]
            try:
                if file.is_file() and file.stat().st_size <= SCRIPT_BYTES:
                    body = file.read_text(encoding="utf-8")
                    yield from ((p, args, hide or any("$" in a for a in args)) for p, args, hide in _calls(body, programs, folder, depth - 1))
            except (OSError, ValueError):
                continue


def delivered(cmd, deliveries, folder):
    """Tasks that this shell text would deliver, or may deliver when it hides which."""
    hit = set()
    for name, args, hidden in _calls(cmd.replace("\\\n", " "), {r["program"] for r in deliveries.values()}, folder):
        for task, row in deliveries.items():
            if row["program"] != name or args and args[0] in row.get("reads", []):
                continue
            if row["argument"] in args or hidden or any(OPAQUE.search(a) for a in args[:1]):
                hit.add(task)
    return hit
