"""Which files may a shell command write, when their names are built while it runs?

``may_write(command, base)`` reads the text of a command and returns patterns of absolute paths. It follows what agents did in
the P0-04v2 trials of 28 December 2026, where a guard that looks for the file's name in the text let these pass:

    for n in accueil atelier; do echo x > "acces/$n.md"; done
    jq -r 'keys[]' f.json | while read -r k; do echo x > "acces/$k.md"; done
    ... | xargs -I{} bash -c 'echo x > "acces/{}.md"'
    cd acces && echo x > atelier.md

Literal loop words and assignments are substituted, so a loop that lists only allowed names stays allowed. A value known only
when the command runs matches any name: the answer is then "may write", on purpose. Reading is not reported: only redirection
and tee targets, and the arguments of commands that create, change, move or remove files.

Limits: this is a reading of the text, not a shell. A script file, a program that opens files itself (except a formatted name
in an inline ``open(..., "w")``) and a target with no literal part (``> "$f"``) are not seen here: write_guard.py then looks at the
files after the command. No file is read and nothing is run.
"""
import itertools
import os
import re

HOLE = "\0"  # a part of a name known only when the command runs
MAX_WORDS = 2000  # technical bound on substitution; beyond it the value counts as unknown, which refuses more, never less
WORD = r"[^\s<>|;&()]+"
ASSIGN = re.compile(r"(?:^|[\s;&|(])(\w+)=([^\s;&|()]*)")
LOOP = re.compile(r"\bfor\s+(\w+)\s+in\s+([^;\n]*)")
READ = re.compile(r"\bread\s+((?:-\w+\s+)*)([\w ]+)")
CD = re.compile(rf"(?:^|[\s;&|(])(?:cd|pushd)\s+(?:--\s+)?({WORD})")
REDIRECT = re.compile(rf">>?\|?\s*({WORD})")
EDITOR = re.compile(r"(?:^|\s)(touch|rm|unlink|shred|truncate|tee|cp|mv|install|ln|rsync|dd|sed|perl)\s+(.*)", re.S)
VARIABLE = re.compile(r"\$\{(\w+)\}|\$(\w+)|\$\{[^}]*\}|\$[@*#?!$-]")
BRACES = re.compile(r"\{([^{}\s]*,[^{}\s]*)\}")
INLINE_WRITE = re.compile(r"""["'][wax]b?\+?b?["']|write_text|write_bytes|writeFile""")
LITERAL = re.compile(r"""(["'`])([^"'`\n]+)\1""")


def _flat(command):
    """The command without quotes, with every substituted command replaced by HOLE; and the inner commands, read apart."""
    text, inner = command.replace("\\\n", " "), []
    while True:
        found = re.search(r"\$\(\([^()]*\)\)|\$\(([^()]*)\)|`([^`]*)`", text)
        if not found:
            break
        inner += [part for part in found.groups() if part]
        text = text[:found.start()] + HOLE + text[found.end():]
    return re.sub(r"\\?[\"']", "", text), inner


def _values(text):
    """{variable: words it may hold}: literal assignments, words of ``for`` loops; HOLE for a variable that is read."""
    known = {}
    for name, value in ASSIGN.findall(text):
        known.setdefault(name, []).append(value)
    for name, words in LOOP.findall(text):
        known.setdefault(name, []).extend(words.split())
    for _options, names in READ.findall(text):
        for name in names.split():
            known.setdefault(name, []).append(HOLE)
    return known


def _expand(word, known, depth=4):
    """Every form the word may take; what stays unknown is HOLE."""
    braces = BRACES.search(word)
    if braces:
        forms = [word[:braces.start()] + part + word[braces.end():] for part in braces.group(1).split(",")]
        return list(itertools.islice((w for form in forms for w in _expand(form, known, depth)), MAX_WORDS))
    found = VARIABLE.search(word)
    if found:
        name = found.group(1) or found.group(2)
        values = known.get(name) if name and depth else None
        if not values or len(values) > MAX_WORDS:
            values = [HOLE]
        forms = [word[:found.start()] + value + word[found.end():] for value in values]
        return list(itertools.islice((w for form in forms for w in _expand(form, known, depth - 1)), MAX_WORDS))
    return [re.sub(r"\{[^{}]*\}|[*?]|\[[^\]]*\]|%[sd]", HOLE, word)]  # {} of xargs and find, {1..9}, globs, formats


def _targets(text):
    """Raw words of the text in a writing position."""
    out = REDIRECT.findall(text)
    for part in re.split(r"[;&|\n()]", text):
        found = EDITOR.search(re.sub(rf"\d?>>?\s*{WORD}", " ", part))
        if not found:
            continue
        name, args = found.group(1), found.group(2).split()
        if name == "dd":
            out += [a[3:] for a in args if a.startswith("of=")]
            continue
        if name in ("sed", "perl") and not any(re.match(r"-\w*i|--in-place", a) for a in args):
            continue
        words = [a for a in args if not a.startswith("-")]
        if name in ("cp", "mv", "install", "ln", "rsync") and len(words) > 1:
            *sources, last = words
            out.append(last)
            if not re.search(r"\w\.\w+$", last):  # may be a folder: the file then keeps its name
                out += [last.rstrip("/") + "/" + os.path.basename(s.rstrip("/")) for s in sources]
            words = sources if name == "mv" else []  # moving a file away changes it too
        out += words
    return out


def _paths(command, base):
    """[(absolute path in a writing position, sure)]: HOLE stands for what only the run will tell; ``sure`` is then "folder" when the part before it is. A ``cd`` counts from where it is
    written; when its reach is unclear (parentheses, loop, unknown folder) both folders are tried and nothing is sure."""
    text, inner = _flat(command)
    known = _values(text)
    known.setdefault("PWD", [base])
    paths = [p for part in inner for p in _paths(part, base)]
    unclear = bool(re.search(r"[()]|\b(?:for|while|until|if)\b", text))
    folders, start = [(base, False)], 0  # (folder, reached by a cd of the command)
    for move in [*CD.finditer(text), None]:
        paths += _under(text[start:move.start() if move else None], known, folders, base)
        if move:
            forms = [os.path.expanduser(form) for form in _expand(move.group(1), known) if form != "-"]
            moved = [(os.path.join(folder, form), True) for form in forms for folder, _ in folders[:50]][:MAX_WORDS]
            folders = folders + moved if unclear or not moved else moved
            start = move.end()
    if INLINE_WRITE.search(command):  # python -c, node -e, heredoc: a formatted name such as f"acces/{n}.md"
        words = {w for _quote, literal in LITERAL.findall(command) if re.search(r"\{[^{}]*\}|%[sd]", literal) for w in _expand(literal, {})}
        paths += _join(words, folders, base)
    return paths


def _under(text, known, folders, base):
    """Paths written by one stretch of the command, during which the current folder does not change."""
    return _join({w for raw in _targets(text) for w in _expand(raw, known)}, folders, base)


def _join(words, folders, base):
    out = []
    for word in words:
        for folder, moved in folders:
            stem = re.sub(r"\.\w+$", "", (os.path.relpath(folder, base) + "/" + word) if moved and HOLE not in folder else word)
            if HOLE in word and not re.search(r"\w", stem.replace(HOLE, "")):
                continue  # nothing literal but an extension: it would match every file
            path = os.path.normpath(os.path.join(folder, os.path.expanduser(word)))
            path = re.sub(rf"^{re.escape(base)}/{HOLE}/", f"{HOLE}{HOLE}/", path)  # an unknown first folder may be absolute
            placed = len(folders) == 1 or os.path.isabs(os.path.expanduser(word))
            out.append((path, "folder" if placed and HOLE in path else placed))
    return out


def may_write(command, base):
    """Compiled patterns of the absolute paths this command may write, relative names being read from ``base``."""
    return [re.compile(re.escape(path).replace(re.escape(HOLE) * 2, ".*").replace(re.escape(HOLE), "[^/]*")) for path, _ in _paths(command, base)]


def surely_writes(command, base):
    """The paths of ``may_write`` whose name and folder are fully known from the text."""
    return sorted({path for path, sure in _paths(command, base) if sure is True})


def sure_folders(command, base):
    """Folders fully known from the text in which a name built while the command runs is written (``rm /elsewhere/*``)."""
    known = {path[:path.index(HOLE)].rpartition("/")[0] for path, sure in _paths(command, base) if sure == "folder"}
    return sorted(folder for folder in known if folder)
