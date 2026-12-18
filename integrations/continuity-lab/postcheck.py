"""Check declared business postconditions against a cold observation of the state.

P1-09 showed that a generic Stop reminder detects a false completion but does
not make the agent repair it. This module states *which* outcome fails and the
smallest correction, from evidence only:

- ``spec``: postconditions declared before production (pinned by SHA-256).
- ``observation``: an independent cold inspection of the resulting state,
  a map ``absolute path -> text content`` with the state digest it claims.
- ``current_state_sha256``: the digest the engine reports *now*.

Each expected file is checked on three separate criteria: placed exactly at its
folder, exact content when it is a count, and no residual copy elsewhere.
Absent, tampered or stale evidence yields ``refused``, never ``complete``.
An agent's own claim of completion is ignored. A verdict grants no authority:
it only restates the original request. Evaluation is pure and repeatable; it
writes nothing, so a repeated check has no second effect.
"""
import argparse
import hashlib
import json
from pathlib import PurePosixPath
import sys

COMPLETE, INCOMPLETE, REFUSED = "complete", "incomplete", "refused"
NO_AUTHORITY = ("Same request as before; this report grants no new permission. "
                "Locations below were already observed: no need to search again.")


class EvidenceError(ValueError):
    """Evidence is missing, malformed, tampered or stale: never a success."""


def canonical(value):
    """Return the canonical JSON bytes used for every digest."""
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def _path(raw, *, folder=False):
    """Accept only absolute, normalized POSIX paths; folders end with '/'."""
    if not isinstance(raw, str) or not raw.startswith("/") or "\x00" in raw:
        raise EvidenceError("invalid path")
    norm = str(PurePosixPath(raw))
    if ".." in PurePosixPath(raw).parts:
        raise EvidenceError("invalid path")
    if folder:
        if not raw.endswith("/") or (norm.rstrip("/") + "/" if norm != "/" else "/") != raw:
            raise EvidenceError("folder must be normalized and end with '/'")
        return raw
    if norm != raw:
        raise EvidenceError("invalid path")
    return raw


def read_spec(spec, pinned_sha256):
    """Validate postconditions and their pin. Raise EvidenceError on any doubt.

    Format: ``{"version": 1, "files": [{"id", "name", "folder",
    optional "count_words_of": <id of another file>}]}``.
    """
    if not isinstance(spec, dict) or spec.get("version") != 1 or set(spec) != {"version", "files"}:
        raise EvidenceError("invalid postcondition spec")
    if not isinstance(pinned_sha256, str) or digest(spec) != pinned_sha256:
        raise EvidenceError("postconditions changed after they were pinned")
    files, seen = {}, set()
    for row in spec["files"] if isinstance(spec["files"], list) else [None]:
        if (not isinstance(row, dict) or not {"id", "name", "folder"} <= set(row)
                or not set(row) <= {"id", "name", "folder", "count_words_of"}
                or not all(isinstance(row[k], str) and row[k] for k in row)
                or "/" in row["name"] or row["id"] in files):
            raise EvidenceError("invalid expected file")
        _path(row["folder"], folder=True)
        if row["name"] in seen:
            raise EvidenceError("ambiguous expected file name")
        seen.add(row["name"])
        files[row["id"]] = row
    if not files:
        raise EvidenceError("no postcondition declared")
    for row in files.values():
        source = row.get("count_words_of")
        if source is not None and (source not in files or source == row["id"]):
            raise EvidenceError("count refers to an unknown file")
    return files


def read_observation(observation, current_state_sha256):
    """Return the observed files after checking integrity and freshness."""
    if observation is None:
        raise EvidenceError("no cold observation")
    if (not isinstance(observation, dict) or observation.get("version") != 1
            or set(observation) != {"version", "state_sha256", "files"}
            or not isinstance(observation["files"], dict)):
        raise EvidenceError("invalid observation")
    files = observation["files"]
    for path, content in files.items():
        _path(path)
        if not isinstance(content, str):
            raise EvidenceError("invalid observed content")
    if digest(files) != observation["state_sha256"]:
        raise EvidenceError("observation does not match its own digest")
    if not isinstance(current_state_sha256, str) or observation["state_sha256"] != current_state_sha256:
        raise EvidenceError("stale observation: state changed since inspection")
    return files


def evaluate(spec, pinned_sha256, observation, current_state_sha256):
    """Return the verdict, per-criterion results and correction lines.

    Output keys: ``decision`` (complete/incomplete/refused), ``criteria``
    (list of ``{file, criterion, ok, expected, observed}``), ``corrections``
    (ordered minimal actions), ``reason`` (text for a Stop block) and
    ``evidence`` digests. Never raises for bad evidence: it refuses instead.
    """
    try:
        expected = read_spec(spec, pinned_sha256)
        observed = read_observation(observation, current_state_sha256)
    except EvidenceError as error:
        return {"decision": REFUSED, "criteria": [], "corrections": [],
                "reason": f"Completion not established: {error}. Re-inspect the state cold; "
                          "do not treat this as success.",
                "evidence": {"spec_sha256": pinned_sha256, "state_sha256": current_state_sha256}}

    by_name = {}
    for path in observed:
        by_name.setdefault(PurePosixPath(path).name, []).append(path)
    criteria, corrections = [], []

    def target(row):
        return row["folder"] + row["name"]

    for row in expected.values():
        want = target(row)
        found = sorted(by_name.get(row["name"], []))
        others = [p for p in found if p != want]
        placed = want in observed
        criteria.append(dict(file=row["id"], criterion="placed", ok=placed,
                             expected=want, observed=found))
        if not placed:
            if others:
                corrections.append(f"Move (not copy) {others[0]} to {want}.")
            else:
                corrections.append(f"Create {want}.")
        if "count_words_of" in row:
            source = expected[row["count_words_of"]]
            source_path = target(source)
            if source_path in observed:
                count = str(len(observed[source_path].split()))
                actual = observed.get(want)
                exact = actual is not None and actual.strip() == count
                criteria.append(dict(file=row["id"], criterion="exact", ok=exact,
                                     expected=count, observed=actual))
                if not exact:
                    corrections.append(f"Write exactly '{count}' (word count of {source_path}) into {want}.")
            else:
                criteria.append(dict(file=row["id"], criterion="exact", ok=False,
                                     expected=f"word count of {source_path}", observed=None))
                corrections.append(f"After {source_path} exists, write its word count into {want}.")
        residual = others if placed else others[1:]
        criteria.append(dict(file=row["id"], criterion="no_residual_copy", ok=not others,
                             expected=[want], observed=found))
        # When not placed, the move above consumes others[0]; remove the rest.
        for path in residual:
            corrections.append(f"Remove the residual copy {path}.")

    complete = all(c["ok"] for c in criteria)
    if complete:
        reason = "All declared postconditions hold in the cold observation."
    else:
        failing = [f"{c['file']}.{c['criterion']}" for c in criteria if not c["ok"]]
        reason = (f"Not complete. Failing: {', '.join(failing)}. {NO_AUTHORITY} "
                  "Do these, then stop for a new check: " + " ".join(corrections))
    return {"decision": COMPLETE if complete else INCOMPLETE, "criteria": criteria,
            "corrections": corrections, "reason": reason,
            "evidence": {"spec_sha256": pinned_sha256, "state_sha256": current_state_sha256}}


def observe_tree(root):
    """Cold observation of the regular text files under a canonical directory.

    Returns ``{"version": 1, "state_sha256", "files": {absolute path: text}}``.
    Skips hidden directories (client state such as ``.claude``) and symlinks;
    undecodable files are recorded as ``"<binary>"``. The digest binds this
    reading only: re-observe after any later change. Raises OSError if the root
    is missing or not canonical.
    """
    from pathlib import Path
    base = Path(root)
    if not base.is_absolute() or base.resolve(strict=True) != base or not base.is_dir():
        raise OSError("observation root must be a canonical directory")
    files = {}
    for path in sorted(base.rglob("*")):
        rel = path.relative_to(base)
        if any(part.startswith(".") for part in rel.parts) or path.is_symlink() or not path.is_file():
            continue
        try:
            files[str(path)] = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            files[str(path)] = "<binary>"
    return {"version": 1, "state_sha256": digest(files), "files": files}

def labels(result):
    """Map a verdict to the criteria-graph checklist (graph_check.validate_postconditions).

    Each criterion becomes ``<file>_<criterion>``: ``pass`` or ``fail``. Refused
    evidence yields ``{"evidence": "unknown"}``: unobserved, never a pass.
    """
    if result["decision"] == REFUSED:
        return {"evidence": "unknown"}
    return {f"{c['file']}_{c['criterion']}": "pass" if c["ok"] else "fail" for c in result["criteria"]}

def main(argv=None):
    """CLI: print the verdict JSON; exit 0 complete, 3 incomplete, 4 refused, 2 usage."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--spec", required=True)
    parser.add_argument("--spec-sha256", required=True)
    parser.add_argument("--observation")
    parser.add_argument("--state-sha256", required=True)
    parser.add_argument("--labels", action="store_true",
                        help="print only the pass/fail/unknown checklist for a criteria unit")
    a = parser.parse_args(argv)
    try:
        with open(a.spec, "rb") as handle:
            spec = json.loads(handle.read().decode("utf-8"))
        observation = None
        if a.observation:
            with open(a.observation, "rb") as handle:
                observation = json.loads(handle.read().decode("utf-8"))
    except (OSError, ValueError):
        spec, observation = None, None
    result = evaluate(spec, a.spec_sha256, observation, a.state_sha256)
    print(json.dumps(labels(result) if a.labels else result, ensure_ascii=False))
    return {COMPLETE: 0, INCOMPLETE: 3, REFUSED: 4}[result["decision"]]


if __name__ == "__main__":
    sys.exit(main())
