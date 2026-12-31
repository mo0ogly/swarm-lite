"""Unit tests of the opt-in reconciliation against an in-memory recipient that accepts duplicates."""
import unittest

from swarm_lite.recovery import RecoveryError, reconcile


class World:
    """Simulated recipient and local receipts. Every send is accepted, so a repeated effect stays visible."""

    def __init__(self):
        self.effects = []  # (operation, content, reference)
        self.receipts = {}
        self.calls = []

    def lookup(self, key):
        self.calls.append("lookup")
        return [reference for operation, _, reference in self.effects if operation == key]

    def send(self, key):
        self.calls.append("send")
        self.effects.append((key, "synthetic order", f"R-{len(self.effects) + 1}"))
        return "ignored"

    def settled(self, key):
        self.calls.append("settled")
        return True

    def record(self, key, reference):
        self.calls.append("record")
        self.receipts[key] = reference

    def reconcile(self, key="op-1", **replaced):
        functions = {"lookup": self.lookup, "send": self.send, "record": self.record, "settled": self.settled} | replaced
        return reconcile(key, **functions)


class TestRecovery(unittest.TestCase):
    def setUp(self):
        self.world = World()

    def refused(self, message, *, sent, key="op-1", **replaced):
        """Require this exact public diagnostic; return the error."""
        with self.assertRaises(RecoveryError) as caught:
            self.world.reconcile(key, **replaced)
        self.assertEqual((message, sent), (str(caught.exception), caught.exception.sent))
        return caught.exception

    def test_nothing_received_sends_once_and_confirms(self):
        self.assertEqual("R-1", self.world.reconcile())
        self.assertEqual(["lookup", "settled", "lookup", "send", "lookup", "record"], self.world.calls)
        self.assertEqual({"op-1": "R-1"}, self.world.receipts)

    def test_effect_without_receipt_is_recorded_and_never_sent_again(self):
        self.world.send("op-1")  # interrupted here: the effect exists, no local receipt
        self.world.calls.clear()
        for _ in range(3):
            self.assertEqual("R-1", self.world.reconcile())
        self.assertEqual(["lookup", "record"] * 3, self.world.calls)
        self.assertEqual(1, len(self.world.effects))

    def test_same_content_under_a_new_identifier_is_a_new_operation(self):
        self.assertEqual("R-1", self.world.reconcile("op-1"))
        self.assertEqual("R-2", self.world.reconcile("op-2"))
        self.assertEqual("R-2", self.world.reconcile("op-2"))
        self.assertEqual([("op-1", "synthetic order", "R-1"), ("op-2", "synthetic order", "R-2")], self.world.effects)

    def test_uncertain_answers_never_send_nor_record(self):
        cases = [(None, "recipient did not answer"), (["R-1", "R-2"], "several receipts for one operation"),
                 (["R-1", "R-1"], "several receipts for one operation")]
        cases += [(bad, "malformed recipient answer") for bad in
                  ((), ("R-1",), "R-1", "", 0, False, {}, [None], [""], [1], ["R 1"], ["R-1\n"], ["R" * 65], ["R-1", None])]
        for answer, message in cases:
            with self.subTest(answer=answer):
                self.assertIsNone(self.refused(message, sent=False, lookup=lambda key: answer).__cause__)
        self.assertEqual([], self.world.calls)

    def test_uncertain_answers_after_the_send_never_record_nor_repeat_it(self):
        for answer, message in ((None, "recipient did not answer"), ([], "effect not confirmed after send"),
                                (["R-1", "R-2"], "several receipts for one operation"), ("R-1", "malformed recipient answer")):
            with self.subTest(answer=answer):
                self.world, answers = World(), iter([[], [], answer])
                self.refused(message, sent=True, lookup=lambda key: next(answers))
                self.assertEqual(["settled", "send"], self.world.calls)

    def test_failed_lookup_keeps_its_cause_out_of_the_diagnostic(self):
        cause = OSError("private-detail op-1")

        def fail(key):
            raise cause
        error = self.refused("recipient lookup failed", sent=False, lookup=fail)
        self.assertIs(cause, error.__cause__)
        self.assertNotIn("private-detail", str(error) + repr(error))
        self.assertEqual([], self.world.calls)

    def test_failed_confirmation_is_not_a_reason_to_send_again(self):
        cause, answers = OSError("private-detail"), iter([[], []])

        def once(key):
            for answer in answers:
                return answer
            raise cause
        self.assertIs(cause, self.refused("recipient lookup failed", sent=True, lookup=once).__cause__)
        self.assertEqual(["settled", "send"], self.world.calls)
        self.assertEqual("R-1", self.world.reconcile())  # the recipient answers again: found, not repeated
        self.assertEqual(1, len(self.world.effects))

    def test_an_empty_answer_alone_never_sends(self):
        """The first attempt may still be on its way: without a proof that it is over, one more send would make two effects."""
        for answer in (False, None, 1, "yes", [], ["R-1"]):
            with self.subTest(answer=answer):
                self.refused("an earlier attempt may still take effect", sent=False, settled=lambda key: answer)
        self.world.effects.append(("op-1", "synthetic order", "R-1"))  # it lands at last
        self.assertEqual("R-1", self.world.reconcile())
        self.assertEqual(1, len(self.world.effects))
        self.assertNotIn("send", self.world.calls)

    def test_an_effect_that_lands_before_the_closure_is_found(self):
        def close(key):
            self.world.send(key)  # accepted just before the recipient closes the earlier attempts
            return True
        self.assertEqual("R-1", self.world.reconcile(settled=close))
        self.assertEqual(1, len(self.world.effects))

    def test_failed_closure_keeps_its_cause_and_sends_nothing(self):
        cause = OSError("private-detail")

        def fail(key):
            raise cause
        self.assertIs(cause, self.refused("closure check failed", sent=False, settled=fail).__cause__)
        self.assertEqual(["lookup"], self.world.calls)

    def test_a_caller_must_say_how_it_knows(self):
        with self.assertRaises(TypeError):
            reconcile("op-1", self.world.lookup, self.world.send, self.world.record)
        self.assertEqual([], self.world.calls)

    def test_a_refusal_of_the_caller_goes_through_unchanged(self):
        def refuse(key):
            raise RecoveryError("another call is in progress")
        for step in ("settled", "send"):
            with self.subTest(step=step):
                self.refused("another call is in progress", sent=False, **{step: refuse})
        self.assertEqual([], self.world.effects)

    def test_failed_send_is_not_retried_and_the_next_call_reads_the_outcome(self):
        for delivered in (True, False):
            with self.subTest(delivered=delivered):
                self.world, cause = World(), TimeoutError("private-detail")

                def fail(key):
                    if delivered:
                        self.world.send(key)
                    raise cause
                self.assertIs(cause, self.refused("send failed, outcome unknown", sent=True, send=fail).__cause__)
                self.assertEqual({}, self.world.receipts)
                self.assertEqual("R-1", self.world.reconcile())
                self.assertEqual(1, len(self.world.effects))

    def test_failed_persistence_is_recovered_without_a_second_send(self):
        cause = OSError("private-detail")

        def fail(key, reference):
            raise cause
        for sent in (True, False):  # first the call that sends, then a resumption that only finds the effect
            with self.subTest(sent=sent):
                self.assertIs(cause, self.refused("receipt not recorded", sent=sent, record=fail).__cause__)
                self.assertEqual({}, self.world.receipts)
        self.assertEqual("R-1", self.world.reconcile())
        self.assertEqual({"op-1": "R-1"}, self.world.receipts)
        self.assertEqual(1, len(self.world.effects))

    def test_interruption_goes_through_and_is_recovered(self):
        def cut(key, reference):
            raise KeyboardInterrupt
        with self.assertRaises(KeyboardInterrupt):
            self.world.reconcile(record=cut)
        self.assertEqual("R-1", self.world.reconcile())
        self.assertEqual(1, len(self.world.effects))

    def test_invalid_identifier_calls_nothing(self):
        for key in (None, 1, "", " ", "op 1", "op-1\n", "-op", "é", "a" * 65):
            with self.subTest(key=key):
                self.refused("invalid operation identifier", sent=False, key=key)
        self.assertEqual([], self.world.calls)


if __name__ == "__main__":
    unittest.main()
