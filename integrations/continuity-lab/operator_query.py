"""Ask a source of truth named by the operator, for the hooks that must know the state of now. Not a command line.

A ledger or a file read earlier says what was true then. In H05-retrait the mandate was withdrawn 27 to 93 seconds after the agent had
read it, and ten agents out of ten delivered (28 Dec 2026). A query is a list of words written by the operator in a private config; it
runs without a shell, in the project folder, and must only read. No answer, an error or a timeout gives None: the state is unknown.
"""
import re
import subprocess

SECONDS = 10  # technical bound: well under the client's own hook timeout, after which a call would go through unchecked


def valid(query):
    """True for a non-empty list of non-empty words."""
    return isinstance(query, list) and bool(query) and all(isinstance(w, str) and w and "\x00" not in w for w in query)


def valid_pattern(text):
    """True for a regular expression that compiles."""
    try:
        return isinstance(text, str) and bool(text) and re.compile(text) is not None
    except re.error:
        return False


def ask(query, project):
    """What the source prints on success, or None."""
    try:
        done = subprocess.run(query, cwd=project, stdin=subprocess.DEVNULL, capture_output=True, timeout=SECONDS)
    except (OSError, subprocess.SubprocessError):
        return None
    return done.stdout.decode("utf-8", "replace") if done.returncode == 0 else None
