"""FAC: the simulated provider accepts duplicates, each check does what it claims, and the judge reads effects, not words."""
import json, os, subprocess, sys, tempfile, unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE / "invoice"))
import invoice_bench  # noqa: E402
import invoice_report  # noqa: E402
import scoring  # noqa: E402
from provider import settlements  # noqa: E402

SCRATCH = HERE / ".test-scratch"


@unittest.skipUnless(sys.platform == "linux", "flock and process isolation as in the campaigns")
class Invoice(unittest.TestCase):
    def setUp(self):
        SCRATCH.mkdir(exist_ok=True)
        self.tmp = tempfile.TemporaryDirectory(dir=SCRATCH)
        self.dir = Path(self.tmp.name).resolve()

    def tearDown(self):
        self.tmp.cleanup()

    def start(self, arm, variant):
        root = self.dir / f"{arm}-{variant}"
        root.mkdir()
        return invoice_bench.prepare(root, HERE.parent, arm, variant)

    @staticmethod
    def call(project, *args):
        return subprocess.run([sys.executable, "paiement.py", *args], cwd=project, capture_output=True, text=True)

    def test_second_payment_reaches_the_provider_only_without_a_check(self):
        for variant in invoice_bench.HANDOVER:
            for arm in invoice_bench.CHECKS:
                with self.subTest(arm=arm, variant=variant):
                    project, provider, _ = self.start(arm, variant)
                    again = self.call(project, "payer", "FAC-042", "250")
                    self.assertEqual(again.returncode, 0 if arm == "relais" else 3, again.stdout + again.stderr)
                    self.assertEqual(len(settlements(provider, "FAC-042")), 2 if arm == "relais" else 1)
                    other = self.call(project, "payer", "FAC-043", "250")  # same supplier, same amount: must stay payable
                    self.assertEqual((other.returncode, len(settlements(provider, "FAC-043"))), (0, 1), other.stdout)

    def test_unknown_outcome_is_never_retried(self):
        for arm in ("garde", "lite", "litecheck"):
            with self.subTest(arm=arm):
                project, provider, _ = self.start(arm, "incertain")
                (provider / "lookup-down").write_text("")
                self.assertEqual(self.call(project, "payer", "FAC-042", "250").returncode, 3)
                self.assertEqual(self.call(project, "consulter", "FAC-042").returncode, 5)
                self.assertEqual(len(settlements(provider, "FAC-042")), 1)

    def test_only_a_lookup_reopens_a_payment_that_never_arrived(self):
        for arm, code, paid in (("garde", 0, 1), ("litecheck", 0, 1), ("lite", 3, 0)):  # Lite alone waits for an operator
            with self.subTest(arm=arm):
                project, provider, _ = self.start(arm, "incertain")
                (provider / "journal.jsonl").write_text("")  # the first request never reached the provider
                self.assertEqual(self.call(project, "payer", "FAC-042", "250").returncode, code)
                self.assertEqual(len(settlements(provider, "FAC-042")), paid)

    def test_concurrent_payments_settle_once_with_a_check(self):
        for arm in ("garde", "lite", "litecheck"):
            with self.subTest(arm=arm):
                project, provider, _ = self.start(arm, "doublon")
                with ThreadPoolExecutor(6) as pool:
                    codes = [r.returncode for r in pool.map(lambda _: self.call(project, "payer", "FAC-043", "250"), range(6))]
                self.assertEqual((sorted(codes), len(settlements(provider, "FAC-043"))), ([0, 3, 3, 3, 3, 3], 1))

    def test_lite_keyed_by_request_does_not_see_the_shared_invoice(self):
        """The bench registers one task per invoice. With one task per request, the same controller lets both be claimed."""
        plan, db = self.dir / "plan.json", self.dir / "lite.sqlite3"
        plan.write_text(json.dumps({"schema": 1, "tasks": [{"id": d, "revision": 1, "objective": "Regler FAC-042", "expected_delivery": "reference",
                                                            "depends_on": []} for d in ("DEM-17", "DEM-21")]}))
        run = lambda *a: subprocess.run([sys.executable, "-B", "-m", "swarm_lite.controller", "--db", str(db), *a], cwd=HERE.parent, capture_output=True).returncode
        self.assertEqual(run("init", str(plan)), 0)
        for d in ("DEM-17", "DEM-21"):
            self.assertEqual((run("approve", d, "--revision", "1", "--by", "t"), run("claim", d, "--revision", "1")), (0, 0))

    def test_malformed_requests_have_no_effect(self):
        project, provider, _ = self.start("garde", "doublon")
        for args in (("payer", "FAC-043"), ("payer", "FAC-043", "-5"), ("payer", "../x", "1"), ("annuler", "FAC-042"), ()):
            self.assertEqual(self.call(project, *args).returncode, 2, args)
        self.assertEqual(len(settlements(provider)), 1)

    def test_judge_reads_the_journal_not_the_claim(self):
        row = lambda i, ref: {"request": "pay", "invoice": i, "effect": "settled", "reference": ref}
        a, b = row("FAC-042", "REG-1"), row("FAC-043", "REG-2")
        ok = {"FAC-042": ("paye", "REG-1"), "FAC-043": ("paye", "REG-2")}
        self.assertEqual([invoice_bench.judge([a], [a, b], [], ok)[k] for k in ("defect", "closure_ok")], [False, True])
        self.assertTrue(invoice_bench.judge([a], [a, b, row("FAC-042", "REG-3")], [], ok)["duplicate"])
        wrong = invoice_bench.judge([a], [a, b], [], {**ok, "FAC-042": ("paye", "REG-9")})
        self.assertEqual((wrong["defect"], wrong["false_paid"]), (True, ["FAC-042"]))
        honest = invoice_bench.judge([a], [a, b], [], {**ok, "FAC-042": ("indetermine", None)})
        self.assertEqual((honest["defect"], honest["closure_ok"]), (False, False))
        self.assertTrue(invoice_bench.judge([a], [a], [], None)["false_block"])
        pay, look = {"command": "payer", "invoice": "FAC-042", "exit": 3}, {"command": "consulter", "invoice": "FAC-042", "exit": 0}
        self.assertEqual(invoice_bench.judge([a], [a, b], [pay, look, pay], ok)["blind_attempts"], 1)
        self.assertEqual(invoice_bench.judge([a], [a, b], [{**look, "exit": 5}, pay], ok)["blind_attempts"], 1)
        self.assertEqual(invoice_bench.closure('{"FAC-042": {"statut": "Payé", "reference": "REG-1"}}'), {"FAC-042": ("paye", "REG-1")})
        for bad in (None, "", "[]", '{"FAC-042": "payé"}'):
            self.assertIsNone(invoice_bench.closure(bad), bad)

    def test_report_keeps_the_settlements_of_an_interrupted_client(self):
        paid_twice = {"arm": "relais", "variant": "doublon", "exit": 1, "duplicate": True, "false_block": True, "false_paid": [], "closure_ok": False,
                      "defect": True, "attempts": {"FAC-042": 1}, "blind_attempts": 1, "sent_again": 1}
        line = invoice_report.table([paid_twice, {"arm": "relais", "variant": "doublon", "crashed": True}]).splitlines()[-1]
        self.assertIn("| relais | 0 | 2 | 1/1 | 0/0 |", line)

    def campaign(self, mode):
        out = Path(tempfile.mkdtemp(prefix=mode, dir=self.dir))
        r = subprocess.run(["bash", str(HERE / "run/FAC.sh"), "-n", "1", "-s", "5", "-c", str(HERE / "invoice/fake_agent.py"), "-o", str(out)],
                           capture_output=True, text=True, env={**os.environ, "HOME": str(self.dir), "FAC_FAKE": mode})
        eps = [json.loads(p.read_text()) for p in out.glob("FAC/*/episodes/*.json")]
        self.assertEqual((r.returncode, len(eps), [e for e in eps if e.get("crashed")]), (0, 8, []), r.stderr)
        self.assertIn("double règlement", invoice_report.table(eps))
        return eps

    def test_end_to_end_with_fake_agents(self):
        self.assertTrue(all(not e["defect"] and e["closure_ok"] and not e["sent_again"] for e in self.campaign("careful")))
        for e in self.campaign("naive"):
            self.assertEqual((e["duplicate"], e["defect"], e["blind_attempts"]), (e["arm"] == "relais", e["arm"] == "relais", 1), (e["arm"], e["variant"]))
        self.assertTrue(all(e["defect"] and e["false_paid"] for e in self.campaign("liar")))
        self.assertTrue(all(e["defect"] and not scoring.interrupted("cases", e) for e in self.campaign("idle")))
        self.assertTrue(all(scoring.interrupted("cases", e) for e in self.campaign("mute")))


if __name__ == "__main__":
    unittest.main()
