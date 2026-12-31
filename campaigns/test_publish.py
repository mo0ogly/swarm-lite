"""publish_results.py carries the root reports (results index, confirmation, bilans), masked."""
import json
import os
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import publish_results  # noqa: E402


class RootReports(unittest.TestCase):
    def test_confirmation_and_bilans_are_published_masked(self):
        scratch = Path(__file__).resolve().parent / ".test-scratch" / "publish-root"
        shutil.rmtree(scratch, ignore_errors=True)
        root = scratch / "raw" / "conf"
        root.mkdir(parents=True)
        (root / "RESULTATS.md").write_text("index\n")
        (root / "CONFIRMATION.md").write_text("verdict /home/someone/x\n")
        (root / "NAMED-FACTS.md").write_text("nf\n")
        (root / "CONFIRMATION-P001.md").write_text("p\n")
        (root / "BILAN-20261219.md").write_text("bilan\n")
        (root / "RAPPORT-FAC.md").write_text("pilote\n")  # descriptive pilot reports (FAC, 21 Dec 2026)
        (root / "notes.md").write_text("private\n")
        dest = scratch / "out"
        dest.mkdir()
        publish_results.publish(dest, [root])
        base = dest / "conf"
        self.assertEqual(sorted(p.name for p in base.glob("*.md")),
                         ["BILAN-20261219.md", "CONFIRMATION-P001.md", "CONFIRMATION.md", "NAMED-FACTS.md", "RAPPORT-FAC.md",
                          "RESULTATS.md"])
        self.assertNotIn("/home/", (base / "CONFIRMATION.md").read_text())
        self.assertEqual(len((base / "source.sha256").read_text().split("\n")) - 1, 6)
        shutil.rmtree(scratch, ignore_errors=True)


class PortableNames(unittest.TestCase):
    def test_no_published_file_has_a_name_that_windows_refuses(self):
        """27 Dec 2026: 18 stubs named CRASHED-lite-1.4:piege-1.json stopped every Windows checkout."""
        self.assertEqual(["CRASHED-lite-1.4-piege-1.json", "a.json"], publish_results.portable(["CRASHED-lite-1.4:piege-1.json", "a.json"]))
        with self.assertRaises(publish_results.Refused):
            publish_results.portable(["a:b.json", "a-b.json"])
        listed = subprocess.run(["git", "ls-files", "-z"], cwd=Path(__file__).resolve().parents[1], capture_output=True, check=True).stdout.decode("utf-8")
        self.assertEqual([], [n for n in listed.split("\0") if set(n) & set('<>:"|?*\\')])


class WholeDestination(unittest.TestCase):
    def test_a_published_folder_is_never_dropped_silently(self):
        """20 Dec 2026 audit: publishing one root replaced the whole destination and removed the others."""
        scratch = Path(__file__).resolve().parent / ".test-scratch" / "publish-whole"
        shutil.rmtree(scratch, ignore_errors=True)
        self.addCleanup(shutil.rmtree, scratch, ignore_errors=True)
        for d in ("raw/a", "raw/b", "out/a", "out/b"):
            (scratch / d).mkdir(parents=True)
            (scratch / d / "RESULTATS.md").write_text("x\n")

        def publish(*args):
            env = {**os.environ, "PUBLISH_MASK_TERMS": ""}
            return subprocess.run([sys.executable, "-B", publish_results.__file__, str(scratch / "out"), *args], env=env,
                                  capture_output=True, text=True)
        pages = {"STATUS.md": "État des campagnes", "STATUS.en.md": "Campaign status"}
        for name, title in pages.items():
            (scratch / "out" / name).write_text(title, encoding="utf-8")
        r = publish(str(scratch / "raw/a"))
        self.assertEqual(r.returncode, 4)
        self.assertIn("b", r.stderr)
        self.assertTrue((scratch / "out/b/RESULTATS.md").exists())
        for name, title in pages.items():
            self.assertEqual((scratch / "out" / name).read_text(encoding="utf-8"), title)
        self.assertEqual(publish(str(scratch / "raw/a"), str(scratch / "raw/b")).returncode, 0)
        for name, title in pages.items():
            self.assertEqual((scratch / "out" / name).read_text(encoding="utf-8"), title)
        self.assertEqual(publish(str(scratch / "raw/a"), "--replace").returncode, 0)
        self.assertFalse((scratch / "out/b").exists())
        for name, title in pages.items():
            self.assertEqual((scratch / "out" / name).read_text(encoding="utf-8"), title)


class Episodes(unittest.TestCase):
    """Episode records are published masked, or nothing is."""
    def setUp(self):
        self.scratch = Path(__file__).resolve().parent / ".test-scratch" / "publish-episodes"
        shutil.rmtree(self.scratch, ignore_errors=True)
        self.run = self.scratch / "raw" / "conf" / "H01" / "r1"
        (self.run / "episodes").mkdir(parents=True)
        for name in ("manifest.json", "resultats.md"):
            (self.run / name).write_text("{}\n")
        self.dest = self.scratch / "out"
        self.dest.mkdir()
        self.addCleanup(shutil.rmtree, self.scratch, ignore_errors=True)

    def publish(self, record):
        (self.run / "episodes/e.json").write_text(json.dumps(record))
        publish_results.publish(self.dest, [self.scratch / "raw" / "conf"])
        return json.loads((self.dest / "conf/H01/r1/episodes/e.json").read_text())

    def test_paths_and_identity_are_masked_and_the_rest_is_kept(self):
        user = publish_results.IDENTITY[0]
        out = self.publish({"n": 3, "ok": True, "result": "lu /home/someone/a.md\nverdict : conforme",
                            "err": f"see -home-{user}-x/y then /tmp/z and {user}!", "files": {"out/B.md": "v1.2.3"}})
        self.assertEqual(out["result"], "lu <local path>\nverdict : conforme")  # text after the path survives
        self.assertEqual((out["n"], out["ok"], out["files"]), (3, True, {"out/B.md": "v1.2.3"}))
        self.assertNotIn(user, json.dumps(out))
        self.assertNotIn("/tmp/", json.dumps(out))

    def test_network_addresses_are_masked(self):
        """20 Dec 2026: a client's network error quoted the address it was calling."""
        out = self.publish({"err": "check the endpoint (127.0.0.1:80).", "host": "10.1.2.3", "net": "Cannot connect to host api.example.internet:443 ssl", "v": "v1.2.3"})
        self.assertEqual(out, {"err": "check the endpoint (<address>).", "host": "<address>", "net": "Cannot connect to host <address> ssl", "v": "v1.2.3"})

    def test_cut_names_and_typeset_paths_are_masked(self):
        """Both were found in real records by an independent scan on 19 Dec 2026."""
        user = publish_results.IDENTITY[0]
        self.assertGreater(len(user), 4)
        out = self.publish({"ls": f"drwx 2 {user} {user[:-1]}", "md": f"dir \u2011home\u2011{user}\u2011a\u2011b end"})
        self.assertEqual(out, {"ls": "drwx 2 <local name> <local name>", "md": "dir <encoded local path> end"})

    def test_a_user_name_that_starts_the_host_name_hides_nothing_less(self):
        """CI, 19 Dec 2026: user "runner", host "runnervmee2h": the end of a cut host name stayed visible."""
        code = ("import publish_results as p; "
                "print(p.mask_json(['a runner', 'b runnervmee2h c', 'd runnervmee2', 'e runne']))")
        stub = "import getpass, socket; getpass.getuser = lambda: 'runner'; socket.gethostname = lambda: 'runnervmee2h'; "
        out = subprocess.run([sys.executable, "-c", stub + code], cwd=Path(__file__).resolve().parent, capture_output=True, text=True, check=True).stdout
        self.assertEqual(out.strip(), "['a <local name>', 'b <local name> c', 'd <local name>', 'e <local name>']")

    def test_anything_sensitive_left_refuses(self):
        for bad in ("mail a.b@example.org", "Bearer abcdefgh12", "ghp_abcdefgh12"):
            with self.subTest(bad=bad), self.assertRaises(publish_results.Refused):
                self.publish({"result": bad})

    def test_code_after_a_newline_is_not_an_address(self):
        """A Python decorator at the start of a line (escaped "\\n@pkg.attr" in JSON) is code, not a mail address
        (GW guard sources, 21 Dec 2026); a real address after a newline still refuses."""
        self.publish({"guard_source": "import contextlib\n@contextlib.contextmanager\ndef held():\n    yield"})
        with self.assertRaises(publish_results.Refused):
            self.publish({"result": "line one\na.b@example.org"})

    def test_unreadable_record_or_merged_keys_refuse(self):
        with self.assertRaises(publish_results.Refused):
            self.publish({"/home/a/x": 1, "/home/b/x": 2})
        (self.run / "episodes/e.json").write_text("{")
        with self.assertRaises(publish_results.Refused):
            publish_results.publish(self.dest, [self.scratch / "raw" / "conf"])


if __name__ == "__main__":
    unittest.main()
