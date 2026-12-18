"""Acceptance tests for independent, scoped, result-level postconditions."""
import json
import unittest
from pathlib import Path
import graph_check
import test_graph as fixtures
from reprise import hook
from wait_watch import identity


class PostconditionTests(unittest.TestCase):
    setUp = fixtures.GraphTests.setUp
    cli, write, check = fixtures.GraphTests.cli, fixtures.GraphTests.write, fixtures.GraphTests.check
    pin, contract = fixtures.GraphTests.pin, fixtures.GraphTests.contract

    def contract_with_observation(self, states, *, attach=True):
        self.observation = self.root / "observable.json"
        if not self.observation.exists():
            self.observation.write_text(json.dumps(states))
            self.observation.chmod(0o600)
        unit = fixtures.node(verdict="pass", postconditions=states)
        data = dict(version=1, project=self.scope[0], session=self.scope[1],
                    criteria=[dict(self.wait, unit=unit)])
        if attach:
            data["sources"] = {str(self.observation): identity(str(self.observation))}
        self.criteria.write_text("```reprise-criteria\n"+json.dumps(data)+"\n```\n")

    def test_partial_refuses_wait_without_creating_ready_work(self):
        states = dict(report_at_target="pass", count_at_target="fail", no_duplicate="unknown")
        self.contract_with_observation(states)
        self.pin()
        v = self.cli("pending", "--next", "--require-wait", code=3)
        self.assertIn("graph_postcondition_failed", str(v["next_checks"]))
        self.assertEqual(v["ready"], [])
        self.assertEqual(v["plan_check"]["postconditions"][0]["checks"], states)

    def test_hook_does_not_expose_private_labels(self):
        self.contract_with_observation(dict(private_label_never_in_hook="fail"))
        self.pin()
        msg = hook(self.path, dict(self.stop, turn_id="private-label-test"))
        self.assertEqual(msg["decision"], "block")
        self.assertNotIn("private_label_never_in_hook", json.dumps(msg))
        self.assertNotIn(str(self.observation), json.dumps(msg))

    def test_stale_evidence_no_longer_routes_correction(self):
        self.contract_with_observation(dict(report_at_target="fail"))
        self.pin()
        self.observation.write_text("changed source")
        v = self.cli("pending", "--next", "--require-wait", code=3)["plan_check"]
        self.assertNotIn("postconditions", v)
        self.assertIn("result_input_changed", str(v["checks"]))
        self.assertIn("graph_reconcile_no_replay", str(v["checks"]))
        self.assertNotIn("graph_postcondition_failed", str(v["checks"]))

    def test_observation_requires_independent_source(self):
        self.contract_with_observation(dict(report_at_target="pass"), attach=False)
        self.pin(code=1)

    def test_unknown_not_confused_with_failure(self):
        self.contract_with_observation(dict(report_at_target="unknown"))
        self.pin()
        self.assertIn("graph_postcondition_unknown", str(self.check()["checks"]))

    def test_invalid_labels_or_values(self):
        for states in ({}, {"x/y":"pass"}, {"no_duplicate":True}, {"no_duplicate":"ok"}):
            self.contract_with_observation(states)
            self.pin(code=1)

    def test_pass_requires_original_receipt_and_first_action(self):
        good = dict(task="p", revision=2, state="delivered", receipt="receipt",
                    unit=fixtures.node(verdict="pass", postconditions={"report_at_target":"pass"},
                                       first_action="readback", evidence="trace"))
        self.assertEqual(graph_check.audit({"p":good}, {"p"})[1]["accepted"], 1)
        self.assertEqual(graph_check.audit({"p":good}, set())[0][0]["check"], "graph_check_receipt")
        good["unit"]["first_action"] = "receipt"
        self.assertEqual(graph_check.audit({"p":good}, {"p"})[0][0]["check"], "graph_check_action")
