"""Opt-in gap report appended to the Stop reason.

Evidence (P1-09, 18 December 2026, one model): the generic Stop reminder did not
get a false completion corrected (0/3, 0/5), a report naming the gap and the
minimal action did (3/3, 5/5). This module adds that report to Lite's Stop only
when the operator places ``postcheck-stop.json`` in the private lab directory:

    {"project": "/abs/project", "spec": {...postcheck spec...}, "spec_sha256": "..."}

The project files are observed cold (``postcheck.observe_tree``) at each Stop of
that project. Without the file, the Stop reason is unchanged. The report names
file paths: enable it only where that disclosure is acceptable. It grants no
permission and never replaces an independent check.
"""
import json
import os
import stat

from postcheck import COMPLETE, evaluate, observe_tree

CONFIG = "postcheck-stop.json"
QUIET = "quiet-stop"  # opt-in: an empty private file in the lab directory
UNAVAILABLE = " Compte rendu d’écart indisponible (configuration invalide ou non privée) ; aucune conclusion."


def _config():
    """Return the parsed opt-in config, None if absent; raise ValueError if unusable."""
    from reprise import _lab_directory
    path = _lab_directory() / CONFIG
    try:
        info = path.lstat()
    except FileNotFoundError:
        return None
    if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) & 0o077):
        raise ValueError("unsafe config")
    data = json.loads(path.read_text(encoding="utf-8"))
    if (not isinstance(data, dict) or set(data) != {"project", "spec", "spec_sha256"}
            or not isinstance(data["project"], str)):
        raise ValueError("invalid config")
    return data


def report(scope):
    """Return the text to append to a Stop reason for this (project, session) scope.

    Empty when not enabled or for another project; a safe notice when the config
    is unusable; otherwise the postcheck verdict observed cold right now.
    """
    try:
        cfg = _config()
    except (OSError, ValueError, SystemExit):
        return UNAVAILABLE
    if cfg is None or cfg["project"] != scope[0]:
        return ""
    try:
        obs = observe_tree(cfg["project"])
    except OSError:
        obs = None
    verdict = evaluate(cfg["spec"], cfg["spec_sha256"], obs, obs and obs["state_sha256"])
    if verdict["decision"] == COMPLETE:
        return " Postconditions vérifiées à froid : rien à corriger d’après le contrôle déclaré."
    return " Écart observé à froid : " + verdict["reason"]


def quiet_enabled():
    """True when the operator placed a private ``quiet-stop`` file in the lab.

    Quiet mode lets a Stop pass when nothing is actionable (no ready task consumed,
    no plan check, no observed gap). Evidence for the option: the generic check
    blocked every Stop (H02, 4 per episode) and multiplied turns (H03, 14-39 vs
    10-12 without Lite). Default: off. An unsafe flag file counts as off.
    """
    from reprise import _lab_directory
    try:
        info = (_lab_directory() / QUIET).lstat()
    except (OSError, SystemExit):
        return False
    return stat.S_ISREG(info.st_mode) and info.st_uid == os.getuid() and not stat.S_IMODE(info.st_mode) & 0o077
