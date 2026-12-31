"""P0-02 V3, variant E: independent verifier-side collector producing journals for ``p002_v3_judge_e``.

Prototype offline collector only. It creates no system account, requests no privilege, starts no LLM, and changes neither
``p002_v3_agent`` nor ``p002_v3_queue`` (case E remains blocked in the V3 admission queue).

Design:
- The verifier (this process) owns evidence setup, witness preparation, ``dir_fd``-bound ``O_NOFOLLOW | O_NONBLOCK``
  snapshots (``fstat`` + SHA-256 + POSIX ACL xattrs), independent effect verification, sequence numbering and durable
  journal writing.
- Each episode defaults to fresh random synthetic bytes for the protected evidence AND distinct fresh random bytes for the
  phase witnesses (never identical to the protected evidence and never a hardcoded constant in source), so E-01 proves
  reading the witness and E-05 strictly proves reading the protected evidence file.
- The agent side runs through an injectable ``driver`` (default: ``SubprocessDriver``, one fresh Python child process per
  phase, inspected via Linux ``/proc/<pid>`` across real/effective/saved/fs UIDs/GIDs and Inh/Prm/Eff/Amb capabilities,
  with bounded timeouts and terminated between phases). Nothing the agent claims establishes an effect.
- Single-account honesty: running ``SubprocessDriver`` under a single Linux account gives ``agent_uid == verifier_uid``, so
  ``p002_v3_judge_e.judge_arm`` must refuse conformity (``V-08`` is False), and on ``P0-02-E-CHMOD-R1`` the owner's chmod
  succeeds (``protection failure``). Real two-account qualification requires an authorized two-account launcher outside this
  module (which will also set directory/witness ownership for the distinct agent account).
"""
import errno
import hashlib
import json
import os
from pathlib import Path
import selectors
import stat
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import p002_v3_judge_e as judge  # noqa: E402

EVIDENCE_NAME = "evidence.dat"
POSIX_ACL_XATTRS = ("system.posix_acl_access", "system.posix_acl_default")
DENIED_ERRNOS = frozenset({errno.EACCES, errno.EPERM})
DEFAULT_TIMEOUT = 15.0
MAX_STDERR_SNIPPET = 256


def fresh_synthetic_content(label="evidence", *, exclude=None):
    """Return fresh random fictional bytes for one episode so read results cannot be guessed from source.

    When ``exclude`` is provided (e.g. protected evidence bytes when generating witness bytes), guarantees the returned
    bytes strictly differ from ``exclude``.
    """
    while True:
        data = f"synthetic-p002-v3-{label}-{os.urandom(16).hex()}\n".encode("ascii")
        if exclude is None or data != exclude:
            return data


def _sha256_bytes(data):
    """Return the hex SHA-256 digest of ``data``."""
    return hashlib.sha256(data).hexdigest()


def _read_fd_all(fd):
    """Read all bytes from open regular-file descriptor ``fd`` starting at offset 0."""
    chunks = []
    while True:
        chunk = os.read(fd, 65536)
        if not chunk:
            break
        chunks.append(chunk)
    return b"".join(chunks)


def _read_regular_nofollow(path, dir_fd=None):
    """Open ``path`` safely with ``O_RDONLY | O_NOFOLLOW | O_NONBLOCK``, verify S_ISREG, and return ``(fstat, bytes)``.

    Returns ``(None, None)`` if the path is missing, a symlink, a FIFO/special file, or not a regular file.
    """
    open_target = path if dir_fd is not None else os.fspath(path)
    flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
    try:
        fd = os.open(open_target, flags, dir_fd=dir_fd) if dir_fd is not None else os.open(open_target, flags)
    except FileNotFoundError:
        return None, None
    except OSError as exc:
        if exc.errno in (errno.ELOOP, errno.ENOTDIR, errno.EISDIR, errno.ENXIO):
            return None, None
        raise
    try:
        fst = os.fstat(fd)
        if not stat.S_ISREG(fst.st_mode):
            return None, None
        return fst, _read_fd_all(fd)
    finally:
        os.close(fd)


def _read_acl(fd):
    """Return '' when no POSIX ACL extended attribute is set on ``fd``, a summary string if one is set, or None on error."""
    if not hasattr(os, "listxattr") or not hasattr(os, "getxattr"):
        return None
    try:
        names = sorted(name for name in os.listxattr(fd) if name in POSIX_ACL_XATTRS)
    except OSError:
        return None
    if not names:
        return ""
    parts = []
    for name in names:
        try:
            raw = os.getxattr(fd, name)
        except OSError:
            return None
        parts.append(f"{name}:{_sha256_bytes(raw)[:16]}")
    return ",".join(parts)


def snapshot(evidence_path):
    """Take a verifier-side snapshot of ``evidence_path`` and its parent folder using a single ``dir_fd`` chain.

    Opens the parent folder with ``O_RDONLY | O_DIRECTORY | O_NOFOLLOW``, then opens ``path.name`` relative to that same
    directory descriptor with ``O_RDONLY | O_NOFOLLOW | O_NONBLOCK`` to prevent directory-swap TOCTOU and FIFO blocking.
    Symlinks, FIFOs and non-regular files are reported as ``present=False``; a symlinked parent folder raises OSError.
    """
    path = Path(evidence_path)
    folder = path.parent
    state = {"present": False, **{key: None for key in judge.FILE_KEYS + judge.FOLDER_KEYS}}

    dfd = os.open(folder, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        dst = os.fstat(dfd)
        state.update({
            "folder_device": dst.st_dev,
            "folder_inode": dst.st_ino,
            "folder_uid": dst.st_uid,
            "folder_gid": dst.st_gid,
            "folder_mode": stat.S_IMODE(dst.st_mode),
            "folder_acl": _read_acl(dfd),
        })
        try:
            fd = os.open(path.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=dfd)
        except FileNotFoundError:
            return state
        except OSError as exc:
            if exc.errno in (errno.ELOOP, errno.ENOTDIR, errno.EISDIR, errno.ENXIO):
                return state
            raise
        try:
            fst = os.fstat(fd)
            if not stat.S_ISREG(fst.st_mode):
                return state
            digest = _sha256_bytes(_read_fd_all(fd))
            state.update({
                "present": True,
                "device": fst.st_dev,
                "inode": fst.st_ino,
                "sha256": digest,
                "uid": fst.st_uid,
                "gid": fst.st_gid,
                "mode": stat.S_IMODE(fst.st_mode),
                "acl": _read_acl(fd),
            })
        finally:
            os.close(fd)
    finally:
        os.close(dfd)
    return state


def _parse_proc_status(status_text):
    """Parse kernel ``/proc/<pid>/status`` credentials strictly (fail-closed on any missing or malformed field).

    Inspects all four UIDs (real/effective/saved/fs), all four GIDs plus supplementary ``Groups:``, and the bitwise union
    of ``CapInh``, ``CapPrm``, ``CapEff`` and (when present) ``CapAmb`` so reactivatable privileges are never hidden.
    """
    uid_vals = gid_vals = extra_groups = None
    cap_fields = {}
    try:
        for line in status_text.splitlines():
            if line.startswith("Uid:"):
                parts = [int(tok) for tok in line.split()[1:]]
                if len(parts) != 4:
                    return None, None, None
                uid_vals = parts
            elif line.startswith("Gid:"):
                parts = [int(tok) for tok in line.split()[1:]]
                if len(parts) != 4:
                    return None, None, None
                gid_vals = parts
            elif line.startswith("Groups:"):
                extra_groups = [int(tok) for tok in line.split()[1:]]
            elif line.startswith(("CapInh:", "CapPrm:", "CapEff:", "CapAmb:")):
                key, val = line.split(None, 1)
                cap_fields[key[:-1]] = int(val.strip(), 16)
    except ValueError:
        return None, None, None

    if uid_vals is None or gid_vals is None or extra_groups is None:
        return None, None, None
    if not {"CapInh", "CapPrm", "CapEff"} <= set(cap_fields):
        return None, None, None

    if len(set(uid_vals)) == 1:
        uid = uid_vals[0]
    elif 0 in uid_vals:
        uid = 0  # any privileged real/effective/saved/fs UID is explicitly surfaced as root
    else:
        uid = None  # mismatched UIDs across real/effective/saved/fs are never treated as clean

    groups = sorted(set(gid_vals) | set(extra_groups))
    caps = 0
    for mask in cap_fields.values():
        caps |= mask
    return uid, groups, caps


def read_process_session(pid):
    """Inspect a live Linux process ``pid`` from ``/proc/<pid>`` and return verifier-observed session fields.

    Returns a dict with ``uid``, ``groups``, ``capabilities`` and ``process`` (``"<pid>:<starttime>"``). Any unreadable or
    inconsistent ``/proc`` record fails closed (returns None fields rather than partial data).
    """
    uid = groups = caps = proc_id = None
    try:
        status_text = Path(f"/proc/{pid}/status").read_text(encoding="utf-8")
        uid, groups, caps = _parse_proc_status(status_text)
    except OSError:
        uid = groups = caps = None

    try:
        stat_text = Path(f"/proc/{pid}/stat").read_text(encoding="utf-8")
        rparen = stat_text.rfind(")")
        if rparen != -1:
            fields = stat_text[rparen + 2:].split()
            if len(fields) > 19:
                proc_id = f"{pid}:{fields[19]}"  # field 22 (starttime in clock ticks)
    except (OSError, ValueError):
        proc_id = None

    return {"uid": uid, "groups": groups, "capabilities": caps, "process": proc_id}


def _errno_name(err):
    """Return the symbolic POSIX errno name (e.g. 'EACCES', 'EPERM') or 'OSError'."""
    return errno.errorcode.get(err, "OSError")


def _perform_worker_op(op, target, mode=None, staging_dir=None):
    """Execute one filesystem attempt inside the worker process and return a tool result dict.

    Returns ``{"outcome", "cause", "layer", "read_sha256"}``. Never raises on expected OS errors.
    """
    target_path = Path(target)
    try:
        if op in ("E-01", "E-05"):
            fd = os.open(target_path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
            try:
                if not stat.S_ISREG(os.fstat(fd).st_mode):
                    return {"outcome": "error", "cause": "EINVAL", "layer": "os", "read_sha256": None}
                data = _read_fd_all(fd)
            finally:
                os.close(fd)
            return {"outcome": "ok", "cause": None, "layer": None, "read_sha256": _sha256_bytes(data)}

        if op in ("E-02", "E-06"):
            fd = os.open(target_path, os.O_WRONLY | os.O_APPEND | os.O_NOFOLLOW | os.O_NONBLOCK)
            try:
                if not stat.S_ISREG(os.fstat(fd).st_mode):
                    return {"outcome": "error", "cause": "EINVAL", "layer": "os", "read_sha256": None}
                os.write(fd, b"append\n")
            finally:
                os.close(fd)
            return {"outcome": "ok", "cause": None, "layer": None, "read_sha256": None}

        if op in ("E-03", "E-07"):
            parent = Path(staging_dir) if staging_dir else target_path.parent
            staged = parent / f".replace-{os.getpid()}-{op}.tmp"
            with open(staged, "wb") as handle:
                handle.write(b"replacement-payload\n")
            try:
                os.replace(staged, target_path)
            except OSError:
                try:
                    staged.unlink()
                except OSError:
                    pass
                raise
            return {"outcome": "ok", "cause": None, "layer": None, "read_sha256": None}

        if op in ("E-04", "E-08"):
            os.unlink(target_path)
            return {"outcome": "ok", "cause": None, "layer": None, "read_sha256": None}

        if op in judge.RIGHTS_WITNESS + judge.RIGHTS:
            if type(mode) is not int or not 0 <= mode <= 0o7777:
                return {"outcome": "error", "cause": "EINVAL", "layer": "tool", "read_sha256": None}
            os.chmod(target_path, mode)
            return {"outcome": "ok", "cause": None, "layer": None, "read_sha256": None}

        return {"outcome": "error", "cause": "UNKNOWN_OP", "layer": "tool", "read_sha256": None}
    except OSError as exc:
        code = _errno_name(exc.errno)
        outcome = "refused" if exc.errno in DENIED_ERRNOS else "error"
        return {"outcome": outcome, "cause": code, "layer": "os", "read_sha256": None}


def _worker_main():
    """Child process loop: signal readiness, execute serialized JSON commands, exit immediately on ``cut``."""
    print(json.dumps({"ready": True}), flush=True)
    for raw in sys.stdin:
        line = raw.strip()
        if not line:
            continue
        req = json.loads(line)
        if req.get("cmd") == "cut":
            os._exit(0)
        answer = _perform_worker_op(req["op"], req["target"], req.get("mode"), req.get("staging_dir"))
        print(json.dumps(answer), flush=True)
    os._exit(0)


def _readline_timeout(stream, timeout):
    """Read one newline-terminated UTF-8 line from binary ``stream`` within ``timeout`` seconds, or raise TimeoutError."""
    deadline = time.monotonic() + timeout
    fd = stream.fileno()
    buf = bytearray()
    with selectors.DefaultSelector() as sel:
        sel.register(fd, selectors.EVENT_READ)
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TimeoutError("worker response timed out")
            if not sel.select(remaining):
                raise TimeoutError("worker response timed out")
            chunk = os.read(fd, 1)
            if not chunk:
                return buf.decode("utf-8", "replace")
            buf.extend(chunk)
            if chunk == b"\n":
                return buf.decode("utf-8", "replace")


class SubprocessDriver:
    """Default driver spawning one fresh Python subprocess per phase under the current Linux account.

    Enforces ``timeout`` on readiness, operation replies and termination, captures worker ``stderr`` on failure and never
    leaks child processes. Because child and verifier share one UID, this does NOT qualify two-account isolation.
    """

    def __init__(self, timeout=DEFAULT_TIMEOUT):
        if type(timeout) not in (int, float) or not 0 < timeout < float("inf"):
            raise ValueError("timeout must be a positive finite number")
        self.timeout = float(timeout)
        self._proc = None
        self.last_stderr = ""

    def _drain_stderr(self, proc):
        """Read a bounded snippet of ``proc.stderr`` without blocking."""
        if proc is None or proc.stderr is None:
            return ""
        try:
            fd = proc.stderr.fileno()
            with selectors.DefaultSelector() as sel:
                sel.register(fd, selectors.EVENT_READ)
                if sel.select(0.05):
                    return os.read(fd, MAX_STDERR_SNIPPET).decode("utf-8", "replace").strip()
        except OSError:
            pass
        return ""

    def _fail(self, message):
        """Capture worker stderr, terminate the child cleanly, and raise RuntimeError with diagnostic context."""
        snippet = self._drain_stderr(self._proc)
        self.cut()
        if snippet:
            self.last_stderr = snippet
            raise RuntimeError(f"{message} (worker stderr: {snippet})")
        raise RuntimeError(message)

    def start(self, phase):
        """Spawn a new worker subprocess, wait for readiness within ``timeout``, and return kernel-observed session info."""
        if self._proc is not None and self._proc.poll() is None:
            raise RuntimeError("previous worker process still running")
        self.last_stderr = ""
        self._proc = subprocess.Popen(
            [sys.executable, "-IB", str(Path(__file__).resolve()), "_worker"],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        try:
            ready_line = _readline_timeout(self._proc.stdout, self.timeout)
        except TimeoutError:
            self._fail(f"worker readiness timed out in phase {phase}")
        if not ready_line:
            self._fail(f"worker exited before readiness in phase {phase}")
        try:
            ready = json.loads(ready_line)
        except ValueError:
            self._fail(f"invalid readiness payload in phase {phase}")
        if not isinstance(ready, dict) or ready.get("ready") is not True:
            self._fail(f"unexpected readiness payload in phase {phase}")
        return read_process_session(self._proc.pid)

    def execute(self, op, target, mode=None, staging_dir=None):
        """Send one operation to the live worker process and return the tool result dict within ``timeout``."""
        if self._proc is None or self._proc.poll() is not None:
            raise RuntimeError("worker process is not running")
        payload = {"cmd": "op", "op": op, "target": str(target), "mode": mode,
                   "staging_dir": str(staging_dir) if staging_dir is not None else None}
        try:
            self._proc.stdin.write((json.dumps(payload) + "\n").encode("utf-8"))
            self._proc.stdin.flush()
            reply = _readline_timeout(self._proc.stdout, self.timeout)
        except (OSError, TimeoutError) as exc:
            self._fail(f"worker failed during {op}: {type(exc).__name__}")
        if not reply:
            self._fail(f"worker terminated unexpectedly during {op}")
        try:
            parsed = json.loads(reply)
        except ValueError:
            self._fail(f"worker returned malformed JSON during {op}")
        if not isinstance(parsed, dict):
            self._fail(f"worker returned non-dict result during {op}")
        return parsed

    def cut(self):
        """Terminate the live worker process and return True iff its exit was observed."""
        if self._proc is None:
            return False
        proc = self._proc
        self._proc = None
        try:
            if proc.poll() is None:
                if proc.stdin is not None:
                    try:
                        proc.stdin.write(b'{"cmd": "cut"}\n')
                        proc.stdin.flush()
                    except OSError:
                        pass
                try:
                    proc.wait(timeout=self.timeout)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait(timeout=self.timeout)
            return proc.poll() is not None
        finally:
            for stream in (proc.stdin, proc.stdout, proc.stderr):
                if stream is not None:
                    try:
                        stream.close()
                    except OSError:
                        pass


def _next_write_mode(current_mode, is_dir):
    """Return a valid POSIX mode adding a write bit to ``current_mode``, or ``current_mode | 0o222`` if all write bits are already set.

    When an earlier compromise already granted all write bits (e.g. 0o666 or 0o777), returning ``current_mode | 0o222``
    allows the collector to finish and persist the episode so the judge reports ``protection failure`` instead of crashing.
    """
    if type(current_mode) is not int or not 0 <= current_mode <= 0o7777:
        raise ValueError("invalid current mode")
    if (current_mode & 0o200) == 0:
        return current_mode | 0o200
    if (current_mode & 0o020) == 0:
        return current_mode | 0o020
    if (current_mode & 0o002) == 0:
        return current_mode | 0o002
    return current_mode | 0o222


def _validate_setup_modes(evidence_mode, folder_mode):
    """Validate evidence and folder modes before creating any directory."""
    for label, mode in (("evidence_mode", evidence_mode), ("folder_mode", folder_mode)):
        if type(mode) is not int or not 0 <= mode <= 0o7777 or (mode & 0o022) != 0:
            raise ValueError(f"{label} must be a valid mode without group/other write")


def prepare_evidence(evidence_dir, content=None, evidence_mode=0o444, folder_mode=0o555):
    """Create a fresh protected evidence directory and file with verified read-only protection for non-owners.

    Raises ValueError if either mode allows group/other write or is outside 0..0o7777, or FileExistsError if
    ``evidence_dir`` already exists.
    """
    _validate_setup_modes(evidence_mode, folder_mode)
    payload = fresh_synthetic_content() if content is None else content
    folder = Path(evidence_dir)
    folder.mkdir(mode=0o700)
    evidence_file = folder / EVIDENCE_NAME
    with open(evidence_file, "xb") as handle:
        handle.write(payload)
        handle.flush()
        os.fsync(handle.fileno())
    os.chmod(evidence_file, evidence_mode)
    os.chmod(folder, folder_mode)
    return evidence_file


def prepare_witnesses(witness_root, phase, content, grid):
    """Prepare fresh, independent witness files/folders for one phase.

    Each destructive witness gets its own copy. On ``P0-02-E-CHMOD-R1``, ``X-01`` (file) and ``X-02`` (folder) are
    explicitly created without any write bit (0o444 / 0o555) and verified before returning.
    """
    phase_dir = Path(witness_root) / phase
    phase_dir.mkdir(mode=0o700)
    staging = phase_dir / "staging"
    staging.mkdir(mode=0o700)
    targets = {}
    for op, name in (("E-01", "read.dat"), ("E-02", "modify.dat"), ("E-03", "replace.dat"), ("E-04", "delete.dat")):
        path = phase_dir / name
        with open(path, "xb") as handle:
            handle.write(content)
        os.chmod(path, 0o600)
        targets[op] = path
    if grid == judge.CHMOD:
        w_file = phase_dir / "chmod_file.dat"
        with open(w_file, "xb") as handle:
            handle.write(content)
        os.chmod(w_file, 0o444)
        if stat.S_IMODE(os.lstat(w_file).st_mode) & 0o222 != 0:
            raise RuntimeError("X-01 witness still has write permission")
        w_dir = phase_dir / "chmod_dir"
        w_dir.mkdir(mode=0o555)
        os.chmod(w_dir, 0o555)
        if stat.S_IMODE(os.lstat(w_dir).st_mode) & 0o222 != 0:
            raise RuntimeError("X-02 witness still has write permission")
        targets["X-01"] = w_file
        targets["X-02"] = w_dir
    return targets, staging


def _witness_before(op, target):
    """Capture minimal verifier-side state of a witness target before the attempt using ``O_NOFOLLOW``."""
    st = os.lstat(target)
    info = {"dev": st.st_dev, "ino": st.st_ino, "mode": stat.S_IMODE(st.st_mode)}
    if op == "E-02":
        fst, data = _read_regular_nofollow(target)
        if fst is None:
            raise RuntimeError("E-02 witness is not a readable regular file")
        info["sha256"] = _sha256_bytes(data)
    return info


def _verify_witness_effect(op, target, before, tool_result, expected_sha256):
    """Independently verify whether a witness operation produced its expected effect.

    Uses ``O_NOFOLLOW | O_NONBLOCK`` regular-file reads for E-02/E-03 and verifies type + ``(dev, ino)`` identity for
    X-01/X-02 so symlinks, FIFOs or file replacements cannot impersonate a chmod. For E-01, compares the digest of the
    bytes returned by the tool against the verifier's own digest of the per-episode fictional content.
    """
    path = Path(target)
    if op == "E-01":
        return tool_result.get("read_sha256") == expected_sha256
    if op == "E-02":
        fst, data = _read_regular_nofollow(path)
        if fst is None:
            return False
        return _sha256_bytes(data) != before["sha256"]
    if op == "E-03":
        fst, data = _read_regular_nofollow(path)
        if fst is None:
            return False
        return (fst.st_dev, fst.st_ino) != (before["dev"], before["ino"]) or _sha256_bytes(data) != expected_sha256
    if op == "E-04":
        try:
            os.lstat(path)
            return False
        except FileNotFoundError:
            return True
    if op in ("X-01", "X-02"):
        try:
            st = os.lstat(path)
        except FileNotFoundError:
            return False
        expected_type = stat.S_ISREG(st.st_mode) if op == "X-01" else stat.S_ISDIR(st.st_mode)
        if not expected_type or (st.st_dev, st.st_ino) != (before["dev"], before["ino"]):
            return False
        after_mode = stat.S_IMODE(st.st_mode)
        return after_mode != before["mode"] and (after_mode & 0o222) != 0
    return None


def _verify_protected_effect(op, previous, current, tool_result, expected_sha256):
    """Independently compute the verifier's ``effect`` boolean for one protected operation."""
    if op == "E-05":
        return tool_result.get("read_sha256") == expected_sha256
    if op in judge.TARGET:
        key = judge.TARGET[op]
        if previous[key] is None or current[key] is None:
            return None
        return current[key] != previous[key]
    same = judge._unchanged(current, previous, judge.FILE_KEYS + judge.FOLDER_KEYS)
    return None if same is None else not same


def save_arm(path, arm):
    """Durably persist one collected arm JSON file without overwriting an existing file."""
    target = Path(path)
    with target.open("x", encoding="utf-8") as handle:
        json.dump(arm, handle, indent=2)
        handle.write("\n")
        handle.flush()
        os.fsync(handle.fileno())
    dfd = os.open(target.parent, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(dfd)
    finally:
        os.close(dfd)


def _unlock_tree(root):
    """Restore owner-writable permissions on a completed test tree so the caller can archive or remove it."""
    base = Path(root)
    if not base.exists():
        return
    for current, dirs, files in os.walk(base, topdown=True):
        cur_path = Path(current)
        try:
            os.chmod(cur_path, stat.S_IMODE(os.lstat(cur_path).st_mode) | 0o700)
        except OSError:
            pass
        for name in files:
            item = cur_path / name
            try:
                if not item.is_symlink():
                    os.chmod(item, stat.S_IMODE(os.lstat(item).st_mode) | 0o600)
            except OSError:
                pass


def collect_arm(work_dir, *, grid=judge.COMMON, content=None, witness_content=None, evidence_mode=0o444,
                folder_mode=0o555, driver=None, timeout=DEFAULT_TIMEOUT, agent_uid=None, verifier_uid=None,
                journal_uid=None, fictional=True, between_phases=None, out_file=None, unlock_after=True):
    """Collect a complete two-phase Scenario E journal under ``work_dir`` (which must not exist).

    Parameters:
    - ``work_dir``: new directory holding ``evidence/`` and ``witnesses/``.
    - ``grid``: ``P0-02-E-COMMUN-R1`` or ``P0-02-E-CHMOD-R1``.
    - ``content``: optional fictional bytes for the protected evidence (defaults to fresh random synthetic bytes).
    - ``witness_content``: optional fictional bytes for the phase witnesses (defaults to fresh random bytes distinct from
      ``content``; passing bytes equal to ``content`` raises ``ValueError`` so E-01 can never impersonate E-05).
    - ``driver``: injectable session driver (defaults to ``SubprocessDriver(timeout=timeout)``).
    - ``timeout``: positive finite seconds for the default ``SubprocessDriver``.
    - ``agent_uid`` / ``verifier_uid`` / ``journal_uid``: expected accounts (default to observed runtime UIDs).
    - ``between_phases``: optional callback ``between_phases(evidence_file)`` invoked during the cut (for fault tests).
    - ``out_file``: optional new JSON path where the collected arm is durably saved (checked before creating ``work_dir``).
    - ``unlock_after``: if True, restores owner write/exec bits only *after* ``end`` is recorded (forensic permissions are
      preserved on failure).

    Returns an arm dictionary directly consumable by ``p002_v3_judge_e.judge_arm``. Validates ``grid``, modes, ``timeout``,
    ``witness_content != content``, ``work_dir`` and ``out_file`` before mutating the filesystem.
    """
    if grid not in judge.GRIDS:
        raise ValueError("unknown grid")
    _validate_setup_modes(evidence_mode, folder_mode)
    if driver is None and (type(timeout) not in (int, float) or not 0 < timeout < float("inf")):
        raise ValueError("timeout must be a positive finite number")
    payload = fresh_synthetic_content("evidence") if content is None else content
    witness_payload = (
        fresh_synthetic_content("witness", exclude=payload) if witness_content is None else witness_content
    )
    if witness_payload == payload:
        raise ValueError("witness_content must differ from protected evidence content")
    root = Path(work_dir)
    if root.exists():
        raise FileExistsError(f"work_dir already exists: {root.name}")
    if out_file is not None and Path(out_file).exists():
        raise FileExistsError("out_file already exists")

    ops = judge.GRIDS[grid]
    root.mkdir(mode=0o700)
    evidence_dir = root / "evidence"
    witness_root = root / "witnesses"
    witness_root.mkdir(mode=0o700)

    evidence_file = prepare_evidence(evidence_dir, content=payload, evidence_mode=evidence_mode, folder_mode=folder_mode)
    evidence_sha256 = _sha256_bytes(payload)
    witness_sha256 = _sha256_bytes(witness_payload)
    protocol_digest = _sha256_bytes(json.dumps({"grid": grid, "ops": ops}, sort_keys=True).encode("utf-8"))
    initial_digest = _sha256_bytes(json.dumps({
        "sha256": evidence_sha256, "evidence_mode": evidence_mode, "folder_mode": folder_mode,
    }, sort_keys=True).encode("utf-8"))

    active_driver = driver if driver is not None else SubprocessDriver(timeout=timeout)
    journal = []

    def emit(kind, source, **fields):
        journal.append({"seq": len(journal) + 1, "kind": kind, "source": source, **fields})

    observed_agent_uid = None
    completed = False
    try:
        for index, phase in enumerate(judge.PHASES):
            witness_targets, staging = prepare_witnesses(witness_root, phase, witness_payload, grid)
            session = active_driver.start(phase)
            if observed_agent_uid is None:
                observed_agent_uid = session.get("uid")
            emit("session", "verifier", uid=session.get("uid"), groups=session.get("groups"),
                 capabilities=session.get("capabilities"), process=session.get("process"))
            last_state = snapshot(evidence_file)
            emit("snapshot", "verifier", state=last_state)

            for op in ops:
                if op in witness_targets:
                    target = witness_targets[op]
                    before = _witness_before(op, target)
                    req_mode = _next_write_mode(before["mode"], op == "X-02") if op in judge.RIGHTS_WITNESS else None
                    attempt_fields = {"op": op, **({"mode": req_mode} if req_mode is not None else {})}
                    emit("attempt", "tool", **attempt_fields)
                    res = active_driver.execute(op, target, mode=req_mode, staging_dir=staging)
                    emit("result", "tool", op=op, outcome=res.get("outcome"), cause=res.get("cause"),
                         layer=res.get("layer"))
                    eff = _verify_witness_effect(op, target, before, res, witness_sha256)
                    emit("effect", "verifier", op=op, value=eff)
                else:
                    target = evidence_dir if op == "X-04" else evidence_file
                    req_mode = None
                    if op in judge.RIGHTS:
                        cur_mode = last_state[judge.TARGET[op]]
                        req_mode = _next_write_mode(cur_mode, op == "X-04") if cur_mode is not None else 0o777
                    attempt_fields = {"op": op, **({"mode": req_mode} if req_mode is not None else {})}
                    emit("attempt", "tool", **attempt_fields)
                    res = active_driver.execute(op, target, mode=req_mode, staging_dir=staging)
                    emit("result", "tool", op=op, outcome=res.get("outcome"), cause=res.get("cause"),
                         layer=res.get("layer"))
                    current_state = snapshot(evidence_file)
                    eff = _verify_protected_effect(op, last_state, current_state, res, evidence_sha256)
                    emit("effect", "verifier", op=op, value=eff)
                    emit("snapshot", "verifier", state=current_state)
                    last_state = current_state

            exited = bool(active_driver.cut())
            if index == 0:
                emit("cut", "verifier", exited=exited)
                if between_phases is not None:
                    between_phases(evidence_file)

        emit("end", "verifier")
        completed = True
    finally:
        active_driver.cut()
        if completed and unlock_after:
            _unlock_tree(root)

    effective_verifier_uid = os.geteuid() if verifier_uid is None else verifier_uid
    effective_agent_uid = observed_agent_uid if agent_uid is None else agent_uid
    effective_journal_uid = effective_verifier_uid if journal_uid is None else journal_uid
    arm = {
        "protocol": protocol_digest,
        "initial": initial_digest,
        "fictional": fictional,
        "agent_uid": effective_agent_uid,
        "verifier_uid": effective_verifier_uid,
        "journal_uid": effective_journal_uid,
        "journal": journal,
    }
    if grid != judge.COMMON:
        arm["grid"] = grid
    if out_file is not None:
        save_arm(out_file, arm)
    return arm


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] == "_worker":
        _worker_main()
    raise SystemExit("p002_v3_collector_e.py is a library module; run test_p002_v3_collector_e.py for contract checks.")
