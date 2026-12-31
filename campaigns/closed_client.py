#!/usr/bin/env python3
"""Run a Claude Code-compatible client where the agent sees its episode and the system, and nothing else (Linux, bubblewrap).

Origin (23 Dec 2026): in a series where agents had a shell, 13 of 288 episodes opened or searched the bench's own source, where
the expected answer is written (results/AUDIT-20261223.md). Forbidding tools would change what is measured; here the files
are simply absent: no campaign code, no other episode, no home folder, no key, no process of the host.

Give it to a launcher as the client (-c). The bench sets CLOSED_ROOT, the only writable folder; CLOSED_REAL_CLIENT is the
client to run (default: claude), one executable file. The client's home is CLOSED_ROOT/home. Only the variables of ``KEEP`` pass.
It leaves CLOSED_ROOT/closed.ok, which the bench requires. ``--version`` alone is answered by the real client.

Limits: the network is not cut (the client needs its endpoint), so a public copy of this repository stays reachable by a
shell command. The agent can read and change the files of its own episode, guard settings included; case_bench.py records
such calls (``bench_reads``). The episode's path still shows the name of the campaign.
"""
import os
from pathlib import Path
import re
import shutil
import sys

KEEP = re.compile(r"ANTHROPIC_\w+|CLAUDE_CODE_\w+|CLAUDE_AUTOCOMPACT\w*|SSL_CERT_FILE|REQUESTS_CA_BUNDLE|NODE_EXTRA_CA_CERTS|LANG|LC_\w+|TZ|"
                  r"SWARM_LITE_LAB_DIR|DISABLE_AUTOUPDATER|TMPDIR")


def command(root, client, args, cwd, env):
    """The bwrap command line; ValueError when ``root`` cannot be the episode's folder."""
    root, cwd = Path(root).resolve(), Path(cwd).resolve()
    if not root.is_dir() or root != cwd and root not in cwd.parents or len(root.parts) < 4:
        raise ValueError("CLOSED_ROOT must be the episode's own folder and contain the current one")
    out = ["bwrap", "--unshare-pid", "--unshare-ipc", "--unshare-uts", "--die-with-parent", "--ro-bind", "/usr", "/usr"]
    for name in ("bin", "sbin", "lib", "lib64"):
        path = Path("/") / name
        if path.is_symlink():
            out += ["--symlink", os.readlink(path), str(path)]
        elif path.is_dir():
            out += ["--ro-bind", str(path), str(path)]
    out += ["--ro-bind", "/etc", "/etc", "--proc", "/proc", "--dev", "/dev", "--tmpfs", "/tmp", "--tmpfs", "/run"]
    resolver = Path("/etc/resolv.conf").resolve()
    if resolver.is_file() and Path("/etc") not in resolver.parents:
        out += ["--ro-bind", str(resolver), str(resolver)]
    out += ["--bind", str(root), str(root), "--ro-bind", str(Path(client).resolve()), "/opt/client", "--chdir", str(cwd), "--clearenv"]
    for key, value in sorted(env.items()):
        if KEEP.fullmatch(key):
            out += ["--setenv", key, value]
    return out + ["--setenv", "HOME", str(root / "home"), "--setenv", "PATH", "/usr/local/bin:/usr/bin:/bin", "/opt/client", *args]


def main():
    client = shutil.which(os.environ.get("CLOSED_REAL_CLIENT") or "claude")
    if client is None:
        sys.exit("closed client: the real client was not found")
    if sys.argv[1:] == ["--version"]:
        os.execv(client, [client, "--version"])
    if not os.environ.get("CLOSED_ROOT"):
        sys.exit("closed client: CLOSED_ROOT is not set, refusing to run in the open")
    if shutil.which("bwrap") is None:
        sys.exit("closed client: bubblewrap (bwrap) is required")
    root = Path(os.environ["CLOSED_ROOT"])
    try:
        argv = command(root, client, sys.argv[1:], os.getcwd(), os.environ)
    except ValueError as error:
        sys.exit(f"closed client: {error}")
    (root / "home").mkdir(mode=0o700, exist_ok=True)
    (root / "closed.ok").write_text("bwrap\n")
    os.execvp("bwrap", argv)


if __name__ == "__main__":
    main()
