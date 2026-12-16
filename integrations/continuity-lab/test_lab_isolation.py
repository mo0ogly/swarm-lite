"""CLI isolation tests using only synthetic files in a disposable tree."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


@unittest.skipUnless(sys.platform == "linux", "the continuity CLI is Linux-only")
class LabIsolation(unittest.TestCase):
    def setUp(self):
        session = tempfile.TemporaryDirectory()
        self.addCleanup(session.cleanup)
        self.root = Path(session.name).resolve()
        self.lab = self.root / "private"
        self.lab.mkdir(mode=0o700)
        self.ledger = self.lab / "swarm-lite-lab.sqlite3"
        self.script = Path(__file__).with_name("reprise.py").resolve()

    def cli(self, *args, data=b"", lab=None):
        return subprocess.run([sys.executable, "-IB", str(self.script), *args],
                              env={**os.environ, "SWARM_LITE_LAB_DIR": str(lab or self.lab)},
                              cwd=self.lab, input=data, capture_output=True, timeout=10)

    def valid(self):
        return json.dumps(dict(hook_event_name="UserPromptSubmit", session_id="lab",
                               cwd=str(self.lab), turn_id="lab-1")).encode()

    def without_mutation(self, result):
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(result.stdout)
        self.assertFalse(self.ledger.exists())

    def test_bounded_strict_hook_input_no_mutation(self):
        for data in (b"[1]", b"\xff", b'{"a":1,"a":2}', b'{"a":',
                     self.valid().ljust(65_537, b" ")):
            self.without_mutation(self.cli("hook", data=data))
        self.assertEqual(self.cli("hook", data=self.valid().ljust(65_536, b" ")).returncode, 0)
        self.assertTrue(self.ledger.is_file())

    def test_invalid_directory_permissions_or_ancestors(self):
        self.lab.chmod(0o755)
        self.without_mutation(self.cli("hook", data=self.valid()))
        self.lab.chmod(0o700)
        alias = self.root / "alias"
        alias.symlink_to(self.root, target_is_directory=True)
        for directory in (alias / "private", str(self.lab) + "/../private"):
            self.without_mutation(self.cli("hook", data=self.valid(), lab=directory))

    def test_sidecar_validation(self):
        sidecar = self.lab / "swarm-lite-lab.sqlite3-wal"
        outside = self.root / "outside"
        outside.write_bytes(b"untouched")
        outside.chmod(0o600)
        sidecar.symlink_to(outside)
        self.without_mutation(self.cli("hook", data=self.valid()))
        sidecar.unlink()
        os.link(outside, sidecar)
        self.without_mutation(self.cli("hook", data=self.valid()))
        sidecar.unlink()
        sidecar.touch(mode=0o600)
        sidecar.chmod(0o640)
        self.without_mutation(self.cli("hook", data=self.valid()))
        self.assertEqual(outside.read_bytes(), b"untouched")

    def test_cli_bind_rejects_external_dangling_and_linked_files(self):
        scope = ("--expect-project", str(self.lab), "--session", "lab")
        outside = self.root / "test.md"
        outside.write_text("synthetic", encoding="utf-8")
        outside.chmod(0o600)
        inside = self.lab / "test.md"
        inside.symlink_to(outside)
        for command in ("bind-plan", "bind-criteria"):
            for path in (outside, inside, self.lab / "absent.md"):
                self.without_mutation(self.cli(command, *scope, "--file", str(path)))
