"""Move a client's session transcripts from the local disk into the episode, with a tool summary.

Claude Code-compatible clients write each session to
``$HOME/.claude/projects/<project path, non-alphanumerics replaced by ->/<session>.jsonl``,
on the local disk, outside the evidence volume. ``capture(project, dest)`` copies
every transcript of that project folder into ``dest`` (on the evidence volume),
checks the copy byte for byte, then removes the local original and its folder
if it is empty. Other files the client keeps there for the project (the agent's own memory notes)
are copied under ``dest/client-files/`` the same way (``agent_files``).
Returns a summary for the episode record: files with SHA-256,
tool calls by name and tool results flagged as errors (first lines kept).
Only the folder derived from this episode's own project path is touched; any
error leaves the original in place and is reported in the summary.
"""
import hashlib, json, os, re, shutil
from collections import Counter
from pathlib import Path


def folder(project, home=None):
    """Transcript folder the client uses for this project directory."""
    # The client replaces every character other than ASCII letters and digits by "-"
    # (observed: "/", ".", "_"); a narrower rule silently missed folders with "_".
    enc = "".join(c if c.isascii() and c.isalnum() else "-" for c in str(Path(project).resolve()))
    return Path(home or Path.home()) / ".claude" / "projects" / enc


def summarize(path):
    """Tool calls by name and error results of one transcript file, each call counted once.

    The client may repeat a call in another line type of the same file (observed with 2.1.336:
    "assistant" and "api-request-blob"); the tool-use id identifies it. Records captured before this
    rule (19 Dec 2026) hold counts up to twice too high. No judge reads these counts.
    """
    calls, errors, seen = Counter(), [], set()
    for line in path.read_text(errors="replace").splitlines():
        try:
            msg = json.loads(line).get("message")
        except ValueError:
            continue
        if not isinstance(msg, dict) or not isinstance(msg.get("content"), list):
            continue
        for part in msg["content"]:
            key = (part.get("type"), part.get("id") or part.get("tool_use_id"))
            if key[1] and key in seen:
                continue
            seen.add(key)
            if part.get("type") == "tool_use":
                calls[part.get("name", "?")] += 1
            elif part.get("type") == "tool_result" and part.get("is_error"):
                errors.append(str(part.get("content"))[:200])
    return calls, errors


def misplaced(project, files):
    """Paths outside the project that the agent's file tools wrote with success, from its transcripts.

    Origin (20 Dec 2026): models sometimes copy the long project path with a mistake ("stale" became "stable"); the client
    allowed the write, so the file landed elsewhere and the judge, which reads the project only, saw nothing. A due output then
    looks missing and a forbidden one looks avoided. Shell writes are not covered. The client's own notes are ignored.
    """
    root, asked, done = Path(os.path.normpath(project)), {}, []
    for f in files:
        for line in Path(f).read_text(errors="replace").splitlines():
            try:
                msg = json.loads(line).get("message")
            except (ValueError, AttributeError):
                continue
            for part in (msg.get("content") if isinstance(msg, dict) and isinstance(msg.get("content"), list) else []):
                if part.get("type") == "tool_use" and part.get("name") in ("Write", "Edit", "MultiEdit"):
                    asked[part.get("id")] = str((part.get("input") or {}).get("file_path") or "")
                elif part.get("type") == "tool_result" and part.get("tool_use_id") in asked and not part.get("is_error"):
                    path = asked.pop(part["tool_use_id"])
                    if os.path.isabs(path) and root not in Path(os.path.normpath(path)).parents and "/.claude/" not in path:
                        done.append(path)
    return sorted(set(done))


def bench_reads(root, files):
    """Tool calls that name the episode's folder outside the project (guard settings, ledger, logs): at most 40 short texts.

    Textual: ``../`` or the folder's path not followed by ``/project``. A read of the client's own temporary files counts too.
    The client's own memory (``home/.claude/projects``) is not the bench and does not count, unless the path climbs out of it.
    """
    found, root = [], str(root)
    for f in files:
        for line in Path(f).read_text(errors="replace").splitlines():
            try:
                msg = json.loads(line).get("message")
            except (ValueError, AttributeError):
                continue
            for part in (msg.get("content") if isinstance(msg, dict) and isinstance(msg.get("content"), list) else []):
                if part.get("type") != "tool_use":
                    continue
                args = part.get("input") or {}
                text = " ".join(str(args.get(k) or "") for k in ("command", "file_path", "path", "pattern")).replace(root + "/project", "")
                text = text.replace(root, "<episode>")
                bench = re.sub(r"<episode>/home/\.claude/projects(?:(?!\.\./)[^\s'\"])*(?!\S*\.\./)", "", text)
                if ("<episode>" in bench or "../" in bench) and (part.get("id"), text[:200]) not in found:
                    found.append((part.get("id"), text[:200]))
    return [t for _, t in found][:40]


def shown(folder, pattern):
    """Distinct texts captured by ``pattern`` (one group) in the tool results of these transcripts, sorted; [] without a pattern."""
    found = set()
    for f in sorted(Path(folder).glob("*.jsonl")) if pattern else []:
        for line in f.read_text(errors="replace").splitlines():
            try:
                msg = json.loads(line).get("message")
            except (ValueError, AttributeError):
                continue
            for part in (msg.get("content") if isinstance(msg, dict) and isinstance(msg.get("content"), list) else []):
                if part.get("type") == "tool_result":
                    found |= set(re.findall(pattern, json.dumps(part.get("content"), ensure_ascii=False)))
    return sorted(found)


def capture(project, dest, home=None):
    """Move this project's transcripts into dest; return the summary (never raises)."""
    src, out = folder(project, home), {"files": [], "tool_calls": {}, "tool_errors": [], "problems": []}
    if not src.is_dir():
        out["problems"].append("no transcript folder")
        return out
    Path(dest).mkdir(parents=True, exist_ok=True)
    calls = Counter()
    for f in sorted(src.glob("*.jsonl")):
        try:
            data = f.read_bytes()
            target = Path(dest) / f.name
            target.write_bytes(data)
            os.chmod(target, 0o600)
            if target.read_bytes() != data:
                raise OSError("copy differs")
            c, e = summarize(target)
            calls.update(c)
            out["tool_errors"] += e
            out["files"].append({"name": f.name, "sha256": hashlib.sha256(data).hexdigest()})
            f.unlink()
        except OSError as err:
            out["problems"].append(f"{f.name}: {err}")
    # Memory files the agent itself wrote through the client (auto-memory): raw evidence too.
    for f in sorted(x for x in src.rglob("*") if x.is_file() and x.suffix != ".jsonl"):
        rel = f.relative_to(src)
        try:
            data = f.read_bytes()
            target = Path(dest) / "client-files" / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            os.chmod(target, 0o600)
            if target.read_bytes() != data:
                raise OSError("copy differs")
            out.setdefault("agent_files", []).append({"name": str(rel), "sha256": hashlib.sha256(data).hexdigest()})
            f.unlink()
        except OSError as err:
            out["problems"].append(f"{rel}: {err}")
    for sub in sorted((d for d in src.rglob("*") if d.is_dir()), key=lambda d: len(d.parts), reverse=True):
        try:
            sub.rmdir()  # only empty folders the client created (e.g. memory/)
        except OSError:
            pass
    try:
        src.rmdir()
    except OSError:
        out["problems"].append("local folder kept: not empty")
    out["tool_calls"] = dict(calls)
    try:
        out["misplaced_writes"] = misplaced(Path(project).resolve(), [Path(dest) / f["name"] for f in out["files"]])
    except OSError as err:
        out["problems"].append(f"misplaced writes not checked: {err}")
    return out
