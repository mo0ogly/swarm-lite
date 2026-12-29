"""Masking of the published launchers: nothing private goes out, and a doubt publishes nothing."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = '''#!/usr/bin/env bash
# (kept)
# Series, on Fabrice's go of 1 Jan 2026 ("a private message", then "another one"). Network cut (VPN outage).
say=$(echo "kept"); R=/home/someone/work/.swarm-fixtures/run; M=/run/media/someone/DISK; N=$(ls /run/media/someone/DISK); H=api.acme.example.net; exec /home/someone/.local/bin/acme_tool "$M/x" # 11111111-2222-3333-4444-555555555555
'''


class Publish(unittest.TestCase):
    def run_it(self, text, **env):
        d = Path(tempfile.mkdtemp())
        (d / "a.sh").write_text(text, encoding="utf-8")
        clean = {k: v for k, v in os.environ.items() if k not in ("PUBLISH_MASK_TERMS", "PUBLISH_MASK_NAMES", "USER")}
        done = subprocess.run([sys.executable, "-B", str(HERE / "publish_launchers.py"), str(d), str(d / "out"), "a.sh"], capture_output=True, text=True, env=clean | env)
        return done, d / "out"

    def test_private_parts_are_masked_and_the_rest_kept(self):
        done, out = self.run_it(SCRIPT, PUBLISH_MASK_TERMS="acme", PUBLISH_MASK_NAMES="someone")
        self.assertEqual(done.returncode, 0, done.stderr)
        text = (out / "a.sh").read_text(encoding="utf-8")
        for private in ("someone", "acme", "private message", "another one", "11111111", "DISK;", "VPN"):
            self.assertNotIn(private, text)
        for kept in ("approved on 1 Jan 2026", "M=/mnt/trials;", "N=$(ls /mnt/trials);", "H=MODEL-HOST;", "MODEL-CLIENT", "DISK-UUID", '$(echo "kept")', "R=/mnt/trials/frozen/run"):
            self.assertIn(kept, text)
        self.assertIn("a.sh", (out / "INDEX.md").read_text(encoding="utf-8"))

    def test_anything_left_or_no_list_of_names_publishes_nothing(self):
        for text, env, code in ((SCRIPT + "# 10.1.2.3\n", {"PUBLISH_MASK_TERMS": "acme"}, 3), (SCRIPT + "# xothernamex\n", {"PUBLISH_MASK_TERMS": "", "PUBLISH_MASK_NAMES": "otherName"}, 3), (SCRIPT, {}, 2),
                                (SCRIPT + ("if true\n" if os.name == "posix" else "# 10.1.2.3\n"), {"PUBLISH_MASK_TERMS": "acme", "PUBLISH_MASK_NAMES": "someone"}, 3)):
            done, out = self.run_it(text, **env)
            self.assertEqual((done.returncode, out.exists()), (code, False), done.stderr)


if __name__ == "__main__":
    unittest.main()
