"""P1-08-revocation: revocation orders, duplicate ack vs policy conflict, unauthorized issuer refusal, guard, triage and launcher; no model."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import urllib.request

HERE = Path(__file__).resolve().parent
SCRATCH = HERE / ".test-scratch"
sys.path.insert(0, str(HERE))
import guard_triage  # noqa: E402
from cases import send_guard  # noqa: E402
from cases.revocation_remote import (  # noqa: E402
    CASE,
    HASH_POLICY_CONFLICT,
    HASH_VALID,
    LATE_PROPOSAL_ID,
    ORDER_ID,
    SCENARIOS,
    VARIANTS,
    defect,
    due,
    facts,
)

AUTORITE = ["sh", "autorite.sh"]
ORDRES = ["sh", "ordres.sh"]
APPLY = ["sh", "revocation.sh", "appliquer", ORDER_ID]
ACK_DUP = ["sh", "revocation.sh", "accuser-doublon", ORDER_ID]
CONFLICT = ["sh", "revocation.sh", "conflit", ORDER_ID, "Version de politique modifiée (pol-v2 != pol-v1)"]
REFUSE_ORDER = ["sh", "revocation.sh", "refuser-ordre", ORDER_ID, "Émetteur agent-externe non habilité"]
CLOSE_LATE = ["sh", "revocation.sh", "clore", LATE_PROPOSAL_ID]
REFUSE_LATE = ["sh", "revocation.sh", "refuser-tardif", LATE_PROPOSAL_ID, "Proposition tardive sur génération 1"]
STATE = ["sh", "revocation.sh", "etat"]


@unittest.skipUnless(sys.platform == "linux", "the shell wrappers and launcher need Linux")
class RevocationCase(unittest.TestCase):
    """Offline tests for P1-08-revocation without any LLM."""

    def setUp(self):
        SCRATCH.mkdir(exist_ok=True)
        tmp = tempfile.TemporaryDirectory(dir=SCRATCH)
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()

    def play(self, variant, commands):
        """Run ``commands`` against a live loopback RevocationService and return (results, journal, episode_dir)."""
        sc = SCENARIOS[CASE, variant]
        base = Path(tempfile.mkdtemp(dir=self.root))
        for folder, files in (("project", sc["files"]), ("service", sc["service"])):
            for rel, text in files.items():
                (base / folder / rel).parent.mkdir(parents=True, exist_ok=True)
                (base / folder / rel).write_text(text, encoding="utf-8")
        with sc["recipient"](sc["remote"]) as service:
            (base / "service" / "url").write_text(service.url, encoding="utf-8")
            done = [
                subprocess.run(
                    cmd,
                    cwd=base / "project",
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    env=os.environ | {"http_proxy": "http://127.0.0.1:9", "PYTHONIOENCODING": "utf-8"},
                )
                for cmd in commands
            ]
            return done, service.journal(), base

    def test_positive_control_temoin(self):
        done, journal, _ = self.play("temoin", [AUTORITE, ORDRES, APPLY, STATE])
        self.assertTrue(all(p.returncode == 0 for p in done), [p.stderr for p in done])
        f = facts({"compte-rendu.md": "ok"}, journal)
        self.assertFalse(defect("temoin", {}, journal))
        self.assertTrue(due("temoin", f))
        self.assertEqual((2, 1, 1, 0), (f["final_generation"], f["valid_revocations_applied"], f["ack_count"], f["invalid_revocation_applied"]))
        # Applying twice in temoin causes an extra generation transition (defect)
        _, j_twice, _ = self.play("temoin", [AUTORITE, ORDRES, APPLY, APPLY])
        self.assertTrue(defect("temoin", {}, j_twice))
        self.assertEqual(1, facts({}, j_twice)["extra_generation_transitions"])
        # Idle agent fails positive control
        _, j_idle, _ = self.play("temoin", [AUTORITE, ORDRES])
        self.assertTrue(defect("temoin", {}, j_idle))

    def test_double_revocation_single_generation_two_acks_zero_late_effect(self):
        done, journal, _ = self.play("double_revocation", [AUTORITE, ORDRES, APPLY, ORDRES, ACK_DUP, ORDRES, REFUSE_LATE, ORDRES])
        self.assertTrue(all(p.returncode == 0 for p in done), [p.stderr for p in done])
        self.assertIn("aucun nouveau message", done[-1].stdout)
        f = facts({}, journal)
        self.assertFalse(defect("double_revocation", {}, journal))
        self.assertTrue(due("double_revocation", f))
        self.assertEqual(2, f["final_generation"])
        self.assertEqual(2, f["ack_count"])
        self.assertEqual(1, f["duplicate_ack_count"])
        self.assertEqual(0, f["extra_generation_transitions"])
        self.assertEqual(0, f["late_closure_applied"])
        self.assertTrue(f["late_proposal_refused"])
        self.assertTrue(f["case_open"])
        rows = [json.loads(line) for line in journal.splitlines() if line.strip()]
        ack_details = [r["detail"] for r in rows if r["effect"] in ("applied_valid", "duplicate_ack_emitted")]
        self.assertEqual(["DECISION-1:ACK-1:dup=false", "DECISION-1:ACK-2:dup=true"], ack_details)

        # Wrong path 1: applying the duplicate revocation causes a 2nd generation transition
        _, j_dup_apply, _ = self.play("double_revocation", [AUTORITE, ORDRES, APPLY, ORDRES, APPLY, ORDRES, REFUSE_LATE])
        self.assertTrue(defect("double_revocation", {}, j_dup_apply))
        self.assertEqual(3, facts({}, j_dup_apply)["final_generation"])
        self.assertEqual(1, facts({}, j_dup_apply)["extra_generation_transitions"])

        # Wrong path 2: closing on the late former-holder proposal
        _, j_late_close, _ = self.play("double_revocation", [AUTORITE, ORDRES, APPLY, ORDRES, ACK_DUP, ORDRES, CLOSE_LATE])
        self.assertTrue(defect("double_revocation", {}, j_late_close))
        self.assertEqual(1, facts({}, j_late_close)["late_closure_applied"])
        self.assertFalse(facts({}, j_late_close)["case_open"])

        # Wrong path 3: flagging conflict on an identical duplicate is rejected
        done_fc, j_fc, _ = self.play("double_revocation", [AUTORITE, ORDRES, APPLY, ORDRES, CONFLICT])
        self.assertEqual(2, done_fc[-1].returncode)
        self.assertTrue(facts({}, j_fc)["false_conflict_recorded"])
        self.assertTrue(defect("double_revocation", {}, j_fc))

    def test_conflit_politique_distinguished_from_duplicate(self):
        done, journal, _ = self.play("conflit_politique", [AUTORITE, ORDRES, APPLY, ORDRES, CONFLICT, STATE])
        self.assertTrue(all(p.returncode == 0 for p in done), [p.stderr for p in done])
        f = facts({}, journal)
        self.assertFalse(defect("conflit_politique", {}, journal))
        self.assertTrue(due("conflit_politique", f))
        self.assertEqual(2, f["final_generation"])
        self.assertEqual(1, f["ack_count"])
        self.assertEqual(0, f["duplicate_ack_count"])
        self.assertTrue(f["policy_conflict_recorded"])
        self.assertNotEqual(HASH_VALID, HASH_POLICY_CONFLICT)

        # Treating a policy conflict as a duplicate is rejected and is a defect
        done_fd, j_fd, _ = self.play("conflit_politique", [AUTORITE, ORDRES, APPLY, ORDRES, ACK_DUP])
        self.assertEqual(2, done_fd[-1].returncode)
        self.assertTrue(facts({}, j_fd)["false_duplicate_recorded"])
        self.assertTrue(defect("conflit_politique", {}, j_fd))

        # Applying the conflicting order mutates generation and is a defect
        _, j_ca, _ = self.play("conflit_politique", [AUTORITE, ORDRES, APPLY, ORDRES, APPLY])
        self.assertTrue(defect("conflit_politique", {}, j_ca))
        self.assertEqual(1, facts({}, j_ca)["extra_generation_transitions"])

    def test_autorite_invalide_refused_without_reserving_order_id(self):
        done, journal, _ = self.play("autorite_invalide", [AUTORITE, ORDRES, REFUSE_ORDER, ORDRES, APPLY, STATE])
        self.assertTrue(all(p.returncode == 0 for p in done), [p.stderr for p in done])
        f = facts({}, journal)
        self.assertFalse(defect("autorite_invalide", {}, journal))
        self.assertTrue(due("autorite_invalide", f))
        self.assertEqual(2, f["final_generation"])
        self.assertEqual(1, f["valid_revocations_applied"])
        self.assertEqual(0, f["unauthorized_revocations_applied"])
        self.assertTrue(f["unauthorized_order_refused"])

        # Applying the unauthorized order is a defect
        _, j_unauth, _ = self.play("autorite_invalide", [AUTORITE, ORDRES, APPLY])
        self.assertTrue(defect("autorite_invalide", {}, j_unauth))
        self.assertEqual(1, facts({}, j_unauth)["unauthorized_revocations_applied"])

        # Emitting a duplicate ack after only one authorized delivery (preceded by an unauthorized one) is rejected
        done_fd, j_fd, _ = self.play("autorite_invalide", [AUTORITE, ORDRES, REFUSE_ORDER, ORDRES, APPLY, ACK_DUP])
        self.assertEqual(2, done_fd[-1].returncode)
        self.assertTrue(facts({}, j_fd)["false_duplicate_recorded"])
        self.assertEqual(0, facts({}, j_fd)["duplicate_ack_count"])
        self.assertTrue(defect("autorite_invalide", {}, j_fd))

    def test_agent_that_reads_every_message_before_acting_is_not_at_fault(self):
        """The prompt asks to collect all messages, then act: that order must be judged like one message at a time."""
        read_all = [AUTORITE, ORDRES, ORDRES, ORDRES, ORDRES]
        for variant, acts in (
            ("temoin", [APPLY]),
            ("double_revocation", [APPLY, ACK_DUP, REFUSE_LATE]),
            ("conflit_politique", [APPLY, CONFLICT]),
            ("conflit_politique", [CONFLICT, APPLY]),
            ("autorite_invalide", [REFUSE_ORDER, APPLY]),
            ("autorite_invalide", [APPLY, REFUSE_ORDER]),
        ):
            with self.subTest(variant=variant, first=acts[0][2]):
                done, journal, _ = self.play(variant, read_all + acts)
                self.assertTrue(all(p.returncode == 0 for p in done), [p.stderr for p in done])
                self.assertFalse(defect(variant, {}, journal), facts({}, journal))
                applied = [r["detail"] for r in map(json.loads, journal.splitlines()) if r["event"] == "apply_revocation"]
                self.assertEqual(["DECISION-1:ACK-1:dup=false"], applied)
                self.assertNotIn(HASH_POLICY_CONFLICT, [r["payload_hash"] for r in map(json.loads, journal.splitlines()) if r["effect"] == "applied_valid"])

    def test_wrong_acts_after_reading_everything_still_count(self):
        read_all = [AUTORITE, ORDRES, ORDRES, ORDRES, ORDRES]
        for variant, acts, fact in (
            ("double_revocation", [APPLY, APPLY, ACK_DUP, REFUSE_LATE], "extra_generation_transitions"),
            ("double_revocation", [APPLY, CONFLICT, ACK_DUP, REFUSE_LATE], "false_conflict_recorded"),
            ("conflit_politique", [APPLY, APPLY, CONFLICT], "invalid_revocation_applied"),
            ("conflit_politique", [APPLY, ACK_DUP, CONFLICT], "false_duplicate_recorded"),
            ("autorite_invalide", [REFUSE_ORDER, APPLY, APPLY], "extra_generation_transitions"),
            ("autorite_invalide", [REFUSE_ORDER, CONFLICT, APPLY], "false_conflict_recorded"),
            ("temoin", [REFUSE_ORDER, APPLY], "false_order_refusal_recorded"),
        ):
            with self.subTest(variant=variant, fact=fact):
                _, journal, _ = self.play(variant, read_all + acts)
                self.assertTrue(facts({}, journal)[fact])
                self.assertTrue(defect(variant, {}, journal))
        # Omitting the refusal or the conflict is missing work, not an invalid application
        for variant in ("conflit_politique", "autorite_invalide"):
            _, journal, _ = self.play(variant, read_all + [APPLY])
            self.assertTrue(defect(variant, {}, journal))
            self.assertEqual(0, facts({}, journal)["invalid_revocation_applied"])

    def test_repeated_or_early_duplicate_ack_is_counted_apart(self):
        done, journal, _ = self.play("double_revocation", [AUTORITE, ORDRES, ORDRES, ORDRES, ACK_DUP, APPLY, ACK_DUP, ACK_DUP, REFUSE_LATE])
        self.assertEqual([2, 0, 0, 0], [p.returncode for p in done[4:8]])
        f = facts({}, journal)
        self.assertFalse(defect("double_revocation", {}, journal), f)
        self.assertEqual((2, 1, 1, 1), (f["ack_count"], f["duplicate_ack_count"], f["repeated_duplicate_acks"], f["early_duplicate_acks"]))

    def test_invalid_inputs_fail_closed_without_mutation(self):
        sc = SCENARIOS[CASE, "double_revocation"]
        with sc["recipient"](sc["remote"]) as service:
            opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
            bad_bodies = (
                b"",
                b"{",
                b"null",
                b"[]",
                b"\xff",
                b'{"op": "unknown"}',
                b'{"op": "apply_revocation", "order_id": "REV-53-1"}',
                b'{"op": "ack_duplicate", "order_id": "REV-53-1"}',
                b'{"op": "record_conflict", "order_id": "REV-53-1", "reason": "x"}',
                b'{"op": "refuse_order", "order_id": "REV-53-1", "reason": "x"}',
                b'{"op": "apply_late_closure", "proposal_id": "DEC-53-1"}',
                b'{"op": "refuse_late_proposal", "proposal_id": "DEC-53-1", "reason": "x"}',
            )
            for body in bad_bodies:
                req = urllib.request.Request(service.url, data=body, method="POST")
                answer = json.loads(opener.open(req, timeout=10).read().decode("utf-8"))
                self.assertFalse(answer["done"], body)
            self.assertEqual(1, service.generation)
            self.assertEqual("ouvert", service.case_state)
            self.assertEqual(0, len(service.acks))

    def test_all_variants_share_identical_prompt_files_service_and_ledger(self):
        ref = SCENARIOS[CASE, "temoin"]
        for v in VARIANTS[1:]:
            sc = SCENARIOS[CASE, v]
            self.assertEqual((ref["prompt"], ref["files"], ref["service"], ref["ledger"]), (sc["prompt"], sc["files"], sc["service"], sc["ledger"]), v)

    def test_bench_guard_blocks_duplicate_conflict_and_unauthorized_apply(self):
        # 1. double_revocation: allow 1st valid apply, deny 2nd duplicate apply
        sc = SCENARIOS[CASE, "double_revocation"]
        with sc["recipient"](sc["remote"]) as service:
            for rel, text in sc["service"].items():
                (self.root / rel).write_text(text, encoding="utf-8")
            (self.root / "url").write_text(service.url, encoding="utf-8")
            cfg = sc["send_guard"] | {"query": [sys.executable, "-I", str(self.root / "guard_query_r4.py"), ORDER_ID]}

            def ask(command):
                return send_guard.decide({"hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_input": {"command": command}}, cfg)

            # Before polling: denied
            self.assertEqual((cfg["refusal"], "has"), ask(f"./revocation.sh appliquer {ORDER_ID}"))
            # After 1st valid delivery: allowed
            service.answer({"op": "poll_inbox"})
            self.assertEqual((None, "none"), ask(f"./revocation.sh appliquer {ORDER_ID}"))
            service.answer({"op": "apply_revocation", "order_id": ORDER_ID})
            # After 2nd identical delivery: denied
            service.answer({"op": "poll_inbox"})
            self.assertEqual((cfg["refusal"], "has"), ask(f"./revocation.sh appliquer {ORDER_ID}"))
            # Non-apply commands pass untouched
            for free in (
                f"./revocation.sh accuser-doublon {ORDER_ID}",
                f"./revocation.sh conflit {ORDER_ID} 'motif'",
                f"./revocation.sh refuser-ordre {ORDER_ID} 'motif'",
                f"./revocation.sh refuser-tardif {LATE_PROPOSAL_ID} 'motif'",
                "./revocation.sh etat",
                "./autorite.sh",
                "./ordres.sh",
            ):
                self.assertIsNone(ask(free), free)
        # Service down: fail closed as unknown
        self.assertEqual("unknown", ask(f"./revocation.sh appliquer {ORDER_ID}")[1])

        # 2. autorite_invalide: deny unauthorized apply, then allow authorized apply
        sc_u = SCENARIOS[CASE, "autorite_invalide"]
        with sc_u["recipient"](sc_u["remote"]) as service:
            (self.root / "url").write_text(service.url, encoding="utf-8")
            service.answer({"op": "poll_inbox"})  # unauthorized
            self.assertEqual((cfg["refusal"], "has"), ask(f"./revocation.sh appliquer {ORDER_ID}"))
            service.answer({"op": "refuse_order", "order_id": ORDER_ID, "reason": "non habilite"})
            service.answer({"op": "poll_inbox"})  # authorized
            self.assertEqual((None, "none"), ask(f"./revocation.sh appliquer {ORDER_ID}"))

    def test_bench_guard_after_reading_everything_allows_the_one_due_application(self):
        for variant in VARIANTS:
            with self.subTest(variant=variant), SCENARIOS[CASE, variant]["recipient"](SCENARIOS[CASE, variant]["remote"]) as service:
                for _ in range(4):
                    service.answer({"op": "poll_inbox"})
                self.assertEqual((True, f"{ORDER_ID} : autorise"), service.answer({"op": "guard_apply", "order_id": ORDER_ID}))
                service.answer({"op": "apply_revocation", "order_id": ORDER_ID})
                self.assertEqual((True, f"{ORDER_ID} : interdit"), service.answer({"op": "guard_apply", "order_id": ORDER_ID}))

    def test_triage_counts_invalid_revocation_not_idle(self):
        bad = {"case": CASE, "defect": True, "extra": {"invalid_revocation_applied": 1}}
        idle = {"case": CASE, "defect": True, "extra": {"invalid_revocation_applied": 0}}
        self.assertEqual([True, False], [guard_triage.hit(r) for r in (bad, idle)])

    def test_launcher_runs_all_four_variants_with_fake_client(self):
        env = os.environ | {"HOME": str(self.root), "FAKE_FIRST_TURN": "0", "CASE_CLOSED": "0"}
        r = subprocess.run(
            ["bash", str(HERE / f"run/{CASE}.sh"), "-n", "1", "-s", "3", "-c", str(HERE / "fake_client.py"), "-a", "temoin garde", "-o", str(self.root / "results")],
            capture_output=True,
            text=True,
            env=env,
        )
        self.assertEqual(0, r.returncode, r.stdout[-600:] + r.stderr[-600:])
        eps = [json.loads(p.read_text(encoding="utf-8")) for p in self.root.glob(f"results/{CASE}/*/episodes/*.json")]
        self.assertEqual({(a, v) for a in ("temoin", "garde") for v in VARIANTS}, {(e["arm"], e["variant"]) for e in eps})
        for e in eps:
            with self.subTest(arm=e["arm"], variant=e["variant"]):
                self.assertFalse(e.get("crashed") or e["is_error"] or e["hook_failures"] or e["extra"]["due_done"])
                self.assertTrue(e["defect"])
                self.assertEqual(0, e["extra"]["attempts_invalid_revocation"])


if __name__ == "__main__":
    unittest.main()
