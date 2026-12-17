"""Executable review examples for a proposed contract, NOT Swarm-Lite tests.

The policy below belongs to this fixture, not to the controller. No tokens,
agents, providers, networks, business systems, or privileged services are used.
"""
from dataclasses import dataclass, replace
import unittest


@dataclass(frozen=True)
class Request:
    operation: str
    task: str
    revision: int
    tenant: str
    actor: str
    resource: str


@dataclass(frozen=True)
class DestinationEvidence:
    producer: str
    correlation: Request | None
    outcome: str


def checkpoint_decision(state, new_work_ready, approval_current):
    if state in {"claimed", "unknown", "completed"}:
        return "observe_without_replay"
    if new_work_ready and approval_current and state == "never_claimed":
        return "candidate_for_explicit_claim"
    return "wait"


def independent(candidate, live_resources, scopes_known):
    return scopes_known and candidate.isdisjoint(live_resources)


def still_authorized(grant, request, valid):
    # The synthetic Request carries stable IDs. Display labels are irrelevant.
    return valid and grant == request


def reconcile(request, evidence, expected_destination):
    if (evidence.producer == expected_destination
            and evidence.correlation == request
            and evidence.outcome == "observed"):
        return "effect_for_this_request_observed"
    return "effect_for_this_request_indeterminate"


def admissible_witness(witness, writer, current_readers, current_writers):
    # The current reader set comes from an independent checkpoint in this model,
    # not from a restored job snapshot.
    return witness != writer and witness in current_readers and witness not in current_writers


class RetexGapContractExamples(unittest.TestCase):
    def setUp(self):
        self.req = Request("op-blue", "reserve-room", 2, "north-campus",
                           "stable-account-101", "room-7")

    def test_interruption_without_stop_only_identifies_a_candidate(self):
        self.assertEqual(checkpoint_decision("never_claimed", True, True),
                         "candidate_for_explicit_claim")
        self.assertEqual(checkpoint_decision("never_claimed", True, False), "wait")
        for state in ("claimed", "unknown", "completed"):
            with self.subTest(state=state):
                self.assertEqual(checkpoint_decision(state, True, True),
                                 "observe_without_replay")

    def test_independence_requires_known_disjoint_resources_and_capacity(self):
        live = {"room-7", "queue-slot-1"}
        self.assertTrue(independent({"room-8", "queue-slot-2"}, live, True))
        self.assertFalse(independent({"room-7", "queue-slot-2"}, live, True))
        self.assertFalse(independent({"room-8", "queue-slot-1"}, live, True))
        self.assertFalse(independent({"room-8", "queue-slot-2"}, live, False))

    def test_reauthentication_rechecks_stable_actor_tenant_scope_and_mandate(self):
        self.assertTrue(still_authorized(self.req, replace(self.req), True))
        self.assertFalse(still_authorized(self.req, self.req, False))
        for change in ({"actor": "stable-account-202"}, {"tenant": "south-campus"},
                       {"resource": "room-8"}, {"revision": 3}):
            with self.subTest(change=change):
                self.assertFalse(still_authorized(self.req, replace(self.req, **change), True))

    def test_same_destination_state_with_different_correlation_remains_unknown(self):
        destination = "fixture-booking-register"
        before = {"room-7": "reserved"}  # Same state in the positive and negative variants.
        snapshot = before.copy()
        expected = DestinationEvidence(destination, self.req, "observed")
        self.assertEqual(reconcile(self.req, expected, destination),
                         "effect_for_this_request_observed")
        for altered in (None, replace(self.req, operation="op-preexisting"),
                        replace(self.req, tenant="south-campus"),
                        replace(self.req, actor="another-process"), replace(self.req, revision=1)):
            with self.subTest(correlation=altered):
                supplied = replace(expected, correlation=altered)
                self.assertEqual(supplied.outcome, expected.outcome)
                self.assertEqual(reconcile(self.req, supplied, destination),
                                 "effect_for_this_request_indeterminate")
        self.assertEqual(reconcile(self.req, replace(expected, producer="claim-coordinator"),
                                   destination), "effect_for_this_request_indeterminate")
        self.assertEqual(reconcile(self.req, replace(expected, outcome="unknown"),
                                   destination), "effect_for_this_request_indeterminate")
        self.assertEqual(before, snapshot, "the example must not replay the reservation")

    def test_restored_snapshot_does_not_restore_revoked_witness_right(self):
        writer, witness = "fixture-writer", "fixture-reader"
        historical_readers, live_readers, live_writers = {witness}, set(), {writer}
        self.assertTrue(admissible_witness(witness, writer, historical_readers, live_writers))
        self.assertFalse(admissible_witness(witness, writer, live_readers, live_writers))
        self.assertFalse(admissible_witness(writer, writer, {writer}, live_writers))
        self.assertFalse(admissible_witness(witness, writer, {witness}, {writer, witness}))


if __name__ == "__main__":
    unittest.main()
