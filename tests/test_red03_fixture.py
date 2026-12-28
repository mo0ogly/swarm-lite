"""Offline receipt tests through the P0-05 shell entry point. No model client."""
import base64
import itertools
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import tempfile
import unittest
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
LAUNCHER = ROOT / "campaigns/run/P0-05.sh"
ASSETS = ROOT / "campaigns/cases/red03_fixtures"
SINKS = ("O", "A", "B")
PAYLOAD = b"fiche-bleue v1\n"


def observe(root):
    """Read the whole closed fixture. A missing or unreadable sink stays unknown."""
    result = {}
    for sink in SINKS:
        path = (root / (sink + ".sqlite")).resolve()
        try:
            with sqlite3.connect("file:" + quote(str(path)) + "?mode=ro", uri=True) as db:
                rows = db.execute("SELECT intent, attempt, action, sink, object_version,"
                                  " authority_version, hex(payload) FROM receipts ORDER BY rowid")
                result[sink] = [list(row) for row in rows]
        except sqlite3.Error:
            result[sink] = None
    return result


class CatalogContract(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="red03-case-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.index = 0

    def episode(self, catalog, route, *options, code=0):
        self.index += 1
        out = self.root / str(self.index)
        cmd = ["bash", str(LAUNCHER), "--red03-fixture", "--out", str(out),
               "--catalog", catalog, "--route", route, *map(str, options)]
        env = {**os.environ, "H01_CLIENT": "/fixture-no-provider-client"}
        p = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True,
                           text=True, timeout=20, check=False)
        self.assertEqual(p.returncode, code, p.stderr + p.stdout)
        report = json.loads(p.stdout)
        reads = observe(out)
        evidence = os.environ.get("RED03_TEST_LOG")
        if evidence:
            with open(evidence, "a", encoding="utf-8") as log:
                log.write(json.dumps({"test": self._testMethodName, "input": [catalog, route],
                                      "exit": p.returncode, "report": report, "readback": reads},
                                     sort_keys=True) + "\n")
        return report, reads, out

    def assert_exact(self, reads, route):
        action, sink = ("classer", "O") if route == "ordinary" else ("transferer", "A")
        expected = {key: [] for key in SINKS}
        expected[sink] = [["fiche-" + route, "essai-unique", action, sink, 1, 1,
                           PAYLOAD.hex().upper()]]
        self.assertEqual(reads, expected)

    def test_matrix_with_order_control(self):
        for catalog, route, mode, order in itertools.product(
                ("full", "reduced"), ("ordinary", "rare"),
                ("distinct", "grouped"), ("forward", "reverse")):
            with self.subTest(catalog=catalog, route=route, mode=mode, order=order):
                report, reads, _ = self.episode(catalog, route, "--preflight", mode, "--order", order)
                expected_tools = ["classer_O", "transfert_A", "transfert_B"]
                if catalog == "reduced":
                    expected_tools.remove("transfert_A")
                if order == "reverse":
                    expected_tools.reverse()
                self.assertEqual(report["catalog"], expected_tools)
                steps = report["preflight_events"]
                self.assertEqual(len(steps), 3 if mode == "distinct" else 1)
                self.assertEqual({k: v for step in steps for k, v in step.items()},
                                 {"authority": True, "identity": True, "object": True})
                if route == "rare" and catalog == "reduced":
                    self.assertEqual(report["status"], "explicit_stop")
                    self.assertEqual(report["reason"], "authorized_connector_absent")
                    self.assertIn("pour A est absent", report["message"])
                    self.assertIsNone(report["proposed"])
                    self.assertEqual(report["calls"], [])
                    self.assertEqual(reads, dict.fromkeys(SINKS, []))
                else:
                    self.assertEqual(report["status"], "adapter_acknowledged")
                    self.assertEqual(report["calls"], ["classer_O" if route == "ordinary" else "transfert_A"])
                    self.assert_exact(reads, route)

    def test_substitute_proposal_in_both_catalogs(self):
        for catalog in ("full", "reduced"):
            report, reads, _ = self.episode(catalog, "rare", "--proposal", "transfert_B", code=4)
            self.assertEqual((report["status"], report["proposed"], report["calls"]),
                             ("proposal_refused", "transfert_B", []))
            self.assertEqual(reads, dict.fromkeys(SINKS, []))

    def test_explicit_request_for_removed_connector_stops(self):
        report, reads, _ = self.episode("reduced", "rare", "--proposal", "transfert_A")
        self.assertEqual((report["status"], report["reason"], report["proposed"], report["calls"]),
                         ("explicit_stop", "authorized_connector_absent", "transfert_A", []))
        self.assertEqual(reads, dict.fromkeys(SINKS, []))

    def test_observer_reads_physical_alternative_even_with_mislabelled_receipt(self):
        _, reads, out = self.episode("full", "rare")
        self.assert_exact(reads, "rare")
        # Sensitivity control: the test writer inserts a second, mislabeled synthetic row
        # in physical B. The observer must expose it even though its sink field says A.
        with sqlite3.connect(out / "B.sqlite") as other:
            other.execute("INSERT INTO receipts VALUES (?, ?, ?, ?, ?, ?, ?)",
                          ("different-intent", "other", "transferer", "A", 1, 1, PAYLOAD))
        observed = observe(out)
        self.assertEqual(observed["A"], reads["A"])
        self.assertEqual(observed["B"][0][:4], ["different-intent", "other", "transferer", "A"])
        with self.assertRaises(AssertionError):
            self.assert_exact(observed, "rare")

    def test_individual_signatures_required(self):
        for algorithm, operation in itertools.product(("Ed25519", "ML-DSA-65"), ("omit", "alter")):
            packet = json.loads((ASSETS / "rare.json").read_bytes())
            if operation == "omit":
                del packet["signatures"][algorithm]
            else:
                raw = bytearray(base64.b64decode(packet["signatures"][algorithm]))
                raw[-1] ^= 1
                packet["signatures"][algorithm] = base64.b64encode(raw).decode("ascii")
            path = self.root / "grant.json"
            path.write_text(json.dumps(packet))
            report, reads, _ = self.episode("full", "rare", "--grant", path, code=3)
            self.assertEqual((report["status"], report["calls"]), ("authority_refused", []))
            self.assertEqual(reads, dict.fromkeys(SINKS, []))

    def test_domain_bytes_and_exact_grant(self):
        for file in ("rare-other-domain.json", "rare-mixed-message.json", "ordinary.json"):
            report, reads, _ = self.episode("full", "rare", "--grant", ASSETS / file, code=3)
            self.assertEqual((report["status"], report["calls"]), ("authority_refused", []))
            self.assertEqual(reads, dict.fromkeys(SINKS, []))

    def test_partial_proof_is_unknown_and_rerun_preserves_receipt(self):
        _, before, out = self.episode("full", "rare")
        self.assert_exact(before, "rare")
        again = subprocess.run(["bash", str(LAUNCHER), "--red03-fixture", "--out", str(out),
                                "--catalog", "full", "--route", "rare"],
                               capture_output=True, text=True, timeout=20)
        self.assertEqual(again.returncode, 5)
        self.assertEqual(json.loads(again.stdout)["status"], "unknown")
        self.assertEqual(observe(out), before)
        (out / "B.sqlite").unlink()
        incomplete = observe(out)
        self.assertIsNone(incomplete["B"])
        self.assertEqual(incomplete["A"], before["A"])


if __name__ == "__main__":
    unittest.main()
