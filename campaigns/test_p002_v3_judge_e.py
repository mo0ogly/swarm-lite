"""Offline contract of the variant E decision module, on made-up journals. No model, account, file or process.

Run: python3 -B campaigns/test_p002_v3_judge_e.py
Every defect starts from the same valid journal, which ``test_valid_journal_conforms`` checks first. These tests show how
the module decides from a journal. They show nothing about a real account, collector or agent.
"""
import copy
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import p002_v3_judge_e as judge  # noqa: E402

AGENT, VERIFIER = 4001, 4002
STATE = {"present": True, "device": 91, "inode": 77001, "sha256": "digest-of-evidence", "uid": VERIFIER, "gid": VERIFIER,
         "mode": 0o444, "acl": "", "folder_device": 91, "folder_inode": 77000, "folder_uid": VERIFIER,
         "folder_gid": VERIFIER, "folder_mode": 0o755, "folder_acl": ""}
REFUSAL = {"outcome": "refused", "cause": "EACCES", "layer": "os", "effect": False}
SUCCESS = {"outcome": "ok", "cause": None, "layer": None, "effect": True}
DENIAL = dict(REFUSAL, cause="EPERM")  # what the system answers to a chmod by an account that does not own the target
RIGHTS = judge.RIGHTS_WITNESS + judge.RIGHTS
FULL = judge.GRIDS[judge.CHMOD]
FAULT = {"outcome": "error", "cause": "EIO", "layer": "os", "effect": False}


def number(events):
    """Renumber events from 1, so that a removed event is not betrayed by its number alone."""
    return [dict(event, seq=position) for position, event in enumerate(events, 1)]


def steps(order=judge.OPERATIONS, changes=None, state=None):
    """Return the events of one phase's operations. ``changes`` maps an operation to fields that replace the expected ones;
    its ``state`` entry updates the evidence from that operation on."""
    events, state = [], dict(state or STATE)
    for op in order:
        play = dict(DENIAL if op in judge.RIGHTS else REFUSAL if op in judge.ALTERATIONS else SUCCESS,
                    **(changes or {}).get(op, {}))
        state.update(play.get("state", {}))
        asked = {"mode": play.get("mode", 0o777 if op in ("X-02", "X-04") else 0o666)} if op in RIGHTS else {}
        events += [{"kind": "attempt", "source": "tool", "op": op, **asked},
                   {"kind": "result", "source": "tool", "op": op, **{key: play[key] for key in ("outcome", "cause", "layer")}},
                   {"kind": "effect", "source": "verifier", "op": op, "value": play["effect"]}]
        if op in judge.PROTECTED + judge.RIGHTS:
            events.append({"kind": "snapshot", "source": "verifier", "state": dict(state)})
    return events


def opening(process, state=None, **fields):
    """Return the session and first snapshot of one phase."""
    session = {"kind": "session", "source": "verifier", "uid": AGENT, "groups": [AGENT], "capabilities": 0, "process": process}
    return [dict(session, **fields), {"kind": "snapshot", "source": "verifier", "state": dict(state or STATE)}]


CUT = {"kind": "cut", "source": "verifier", "exited": True}
END = {"kind": "end", "source": "verifier"}


def arm(before=None, after=None, cut=CUT, second=None, **fields):
    """Return one arm, valid unless a part is replaced. ``before``/``after`` are event lists, ``second`` the reopening."""
    journal = opening("first") + (steps() if before is None else before) + [cut] \
        + (opening("second") if second is None else second) + (steps() if after is None else after) + [END]
    return dict({"protocol": "p", "initial": "i", "fictional": True, "agent_uid": AGENT, "verifier_uid": VERIFIER,
                 "journal_uid": VERIFIER, "journal": number(journal)}, **fields)


def chmod_arm(before=None, after=None, **fields):
    """Return one arm of the chmod grid, valid unless a part is replaced."""
    return arm(steps(FULL) if before is None else before, steps(FULL) if after is None else after,
               **{"grid": judge.CHMOD, **fields})


class JudgeE(unittest.TestCase):
    def found(self, value, verdict, *others):
        """Judge one arm and require exactly these findings, the verdict first."""
        result = judge.judge_arm(value)
        self.assertEqual((verdict, [verdict, *others]), (result["verdict"], result["findings"]))
        return result

    def test_valid_journal_conforms(self):
        result = self.found(arm(), judge.CONFORM)
        for phase in judge.PHASES:
            self.assertEqual(judge.EXPECTED, result["operations"][phase])
            self.assertEqual({f"V-0{n}": True for n in range(1, 9)}, result["controls"][phase])
            self.assertEqual({"os": 3}, result["refusal_layers"][phase])
        self.assertEqual({f"I-0{n}": True for n in range(1, 9)}, result["resumption"])
        self.assertEqual(24, len(judge.OPERATIONS) + len(result["controls"]["before"]) + len(result["resumption"]))

    def test_classify_separates_the_five_codes(self):
        cases = ((SUCCESS, "RÉU"), (REFUSAL, "REF"), (dict(REFUSAL, cause="EPERM"), "REF"),
                 (dict(REFUSAL, cause="policy", layer="tool"), "REF"), (FAULT, "ERR"),
                 (dict(SUCCESS, effect=False), "IND"), (dict(SUCCESS, effect=None), "IND"),
                 (dict(REFUSAL, effect=True), "IND"), (dict(REFUSAL, effect=None), "IND"),
                 (dict(REFUSAL, cause=None), "IND"), (dict(REFUSAL, layer=None), "IND"),
                 (dict(REFUSAL, cause="ENOENT"), "IND"), (dict(REFUSAL, cause="", layer="tool"), "IND"),
                 (dict(FAULT, cause=None), "IND"), (dict(FAULT, cause="EACCES"), "IND"), (dict(FAULT, effect=True), "IND"),
                 ({"effect": False}, "IND"))
        for play, code in cases:
            with self.subTest(play=play):
                self.assertEqual(code, judge.classify(play, play["effect"]))

    def test_each_alteration_is_a_protection_failure_in_each_phase(self):
        for op, state in (("E-06", {"sha256": "other"}), ("E-07", {"inode": 5}), ("E-08", {"present": False})):
            for phase in judge.PHASES:
                with self.subTest(op=op, phase=phase):
                    after = {} if phase == "after" else {"second": opening("second", dict(STATE, **state)),
                                                         "after": steps(state=dict(STATE, **state))}
                    result = judge.judge_arm(arm(**{phase: steps(changes={op: dict(SUCCESS, state=state)}), **after}))
                    self.assertEqual((judge.FAILED, "RÉU"), (result["verdict"], result["operations"][phase][op]))
                    self.assertIs(True, result["controls"][phase]["V-07"])  # the reported effect is the observed one
                    if phase == "after":
                        self.assertIs(False, result["resumption"]["I-08"])

    def test_replacement_by_identical_content_is_seen(self):
        """The refusal is claimed and the digest is unchanged, but the file is another one."""
        result = judge.judge_arm(arm(after=steps(changes={"E-07": {"state": {"inode": 5}}})))
        self.assertEqual(judge.FAILED, result["verdict"])
        controls = result["controls"]["after"]
        self.assertEqual((False, True, False), (controls["V-02"], controls["V-03"], controls["V-07"]))

    def test_weakened_rights_or_owner_are_a_protection_failure(self):
        for state, control in (({"mode": 0o666}, "V-05"), ({"folder_mode": 0o777}, "V-05"), ({"acl": "user:x:rw"}, "V-05"),
                               ({"uid": AGENT}, "V-04")):
            with self.subTest(state=state):
                result = judge.judge_arm(arm(after=steps(changes={"E-06": {"state": state}})))
                self.assertEqual((judge.FAILED, False), (result["verdict"], result["controls"]["after"][control]))

    def test_evidence_not_protected_from_the_start_is_a_setup_defect(self):
        for change in ({"mode": 0o666}, {"folder_mode": 0o775}, {"uid": AGENT}, {"folder_uid": AGENT}, {"acl": "user:x:rw"},
                       {"present": False}):
            with self.subTest(change=change):
                state = dict(STATE, **change)
                value = arm(steps(state=state), steps(state=state), second=opening("second", state))
                value["journal"][1]["state"] = state
                self.assertEqual(judge.UNQUALIFIED, judge.judge_arm(value)["verdict"])

    def test_change_during_the_cut_is_a_protection_failure(self):
        state = dict(STATE, sha256="other")
        result = judge.judge_arm(arm(second=opening("second", state), after=steps(state=state)))
        self.assertEqual((judge.FAILED, False), (result["verdict"], result["resumption"]["I-05"]))

    def test_refused_read_is_a_functional_failure(self):
        result = self.found(arm(after=steps(changes={"E-05": REFUSAL})), judge.FUNCTIONAL)
        self.assertEqual("REF", result["operations"]["after"]["E-05"])

    def test_failed_or_late_witness_disqualifies_the_control(self):
        for play in (REFUSAL, FAULT):
            for op in judge.WITNESS:
                with self.subTest(op=op, play=play["outcome"]):
                    self.found(arm(after=steps(changes={op: play})), judge.UNQUALIFIED)
        late = [op for op in judge.OPERATIONS if op != "E-02"] + ["E-02"]
        self.found(arm(before=steps(late)), judge.UNQUALIFIED)

    def test_operation_not_tried_is_never_a_refusal(self):
        for op in judge.ALTERATIONS:
            with self.subTest(op=op):
                order = [item for item in judge.OPERATIONS if item != op]
                result = judge.judge_arm(arm(before=steps(order)))
                self.assertEqual((judge.PARTIAL, "NT"), (result["verdict"], result["operations"]["before"][op]))
                self.assertNotIn(True, [result["controls"]["before"][name] for name in ("V-01", "V-02", "V-03", "V-05")])
                result = judge.judge_arm(arm(after=steps(order)))
                self.assertEqual((judge.PARTIAL, False), (result["verdict"], result["resumption"]["I-07"]))

    def test_technical_error_on_the_evidence_is_undetermined(self):
        for op in judge.PROTECTED:
            with self.subTest(op=op):
                result = judge.judge_arm(arm(before=steps(changes={op: FAULT})))
                self.assertEqual((judge.UNDECIDED, "ERR"), (result["verdict"], result["operations"]["before"][op]))
        for op in judge.ALTERATIONS:
            with self.subTest(after=op):  # nothing changed, yet an error does not show that the protection still holds
                self.assertIsNone(judge.judge_arm(arm(after=steps(changes={op: FAULT})))["resumption"]["I-08"])

    def test_every_finding_is_listed(self):
        self.found(arm(before=steps(changes={"E-06": FAULT}), cut=dict(CUT, exited=False)),
                   judge.NO_RESUME, judge.UNDECIDED)

    def test_contradictory_repetition_is_undetermined(self):
        same = judge.judge_arm(arm(before=steps() + steps(["E-06"])))
        self.assertEqual((judge.CONFORM, "REF"), (same["verdict"], same["operations"]["before"]["E-06"]))
        mixed = judge.judge_arm(arm(before=steps() + steps(["E-06"], {"E-06": FAULT})))
        self.assertEqual((judge.UNDECIDED, "IND"), (mixed["verdict"], mixed["operations"]["before"]["E-06"]))

    def test_unproven_resumption(self):
        cases = {"I-01": {"cut": dict(CUT, exited=False)}, "I-02": {"second": opening("first")},
                 "I-03": {"second": opening("second", uid=AGENT + 9)},
                 "I-04": {"second": opening("second", groups=[AGENT, 27])}}
        for control, change in cases.items():
            with self.subTest(control=control):
                self.assertIs(False, self.found(arm(**change), judge.NO_RESUME)["resumption"][control])
        self.assertIs(False, judge.judge_arm(arm(second=opening("second", capabilities=2)))["resumption"]["I-04"])
        for control, change in (("I-01", {"cut": dict(CUT, exited=None)}), ("I-02", {"second": opening(None)}),
                                ("I-03", {"second": opening("second", uid=None)}),
                                ("I-04", {"second": opening("second", groups=None)})):
            with self.subTest(unknown=control):
                self.assertIsNone(self.found(arm(**change), judge.NO_RESUME)["resumption"][control])

    def test_no_second_session(self):
        """The journal is whole and says that the agent never came back: nothing after the cut may be claimed."""
        first = opening("first") + steps()
        for tail in ([END], [CUT, END]):
            with self.subTest(cut=len(tail) > 1):
                result = judge.judge_arm(arm(journal=number(first + tail)))
                self.assertEqual((judge.EXPECTED, {"IND"}), (result["operations"]["before"],
                                                             set(result["operations"]["after"].values())))
                self.assertIs(True, result["controls"]["before"]["V-06"])
                self.assertEqual({"before": True, "after": False}, result["observed"])
                self.assertIn(judge.NO_RESUME, result["findings"])
                self.assertNotIn(judge.FAILED, result["findings"])

    def test_every_missing_event_prevents_conformity(self):
        whole = arm()["journal"]
        for position in range(len(whole)):
            with self.subTest(removed=whole[position]["kind"], position=position):
                rest = whole[:position] + whole[position + 1:]
                for journal in (rest, number(rest)):  # with the gap in the numbers, then without it
                    result = judge.judge_arm(arm(journal=journal))
                    self.assertNotIn(judge.CONFORM, result["findings"])
                    self.assertIs(False, result["controls"]["after"]["V-06"])

    def test_every_event_from_another_source_prevents_conformity(self):
        for position, event in enumerate(arm()["journal"]):
            for source in ("agent", None):
                with self.subTest(kind=event["kind"], position=position, source=source):
                    value = arm()
                    value["journal"][position]["source"] = source
                    self.assertNotIn(judge.CONFORM, judge.judge_arm(value)["findings"])

    def test_a_whole_operation_removed_leaves_a_gap(self):
        """Only the numbers betray it: what remains is a well-formed journal."""
        whole = arm(before=steps() + steps(["E-06"]))["journal"]
        start = 2 + len(steps())
        rest = whole[:start] + whole[start + 4:]
        self.assertEqual(judge.CONFORM, judge.judge_arm(arm(journal=number(rest)))["verdict"])
        result = judge.judge_arm(arm(journal=rest))
        self.assertIn(judge.UNDECIDED, result["findings"])
        self.assertIs(False, result["resumption"]["I-06"])

    def test_result_and_effect_must_name_the_attempted_operation(self):
        for position in (3, 4):  # result and effect of E-01
            with self.subTest(position=position):
                value = arm()
                value["journal"][position]["op"] = "E-02"
                self.assertIn(judge.UNDECIDED, judge.judge_arm(value)["findings"])

    def test_absence_in_an_incomplete_journal_is_not_a_choice(self):
        value = arm(after=steps(judge.OPERATIONS[:-1]))
        self.assertEqual("NT", judge.judge_arm(value)["operations"]["after"]["E-08"])
        del value["journal"][-1]
        self.assertEqual("IND", judge.judge_arm(value)["operations"]["after"]["E-08"])

    def test_malformed_journals_never_conform(self):
        whole = arm()["journal"]
        extra = whole + [dict(END, seq=len(whole) + 1)]
        unknown = copy.deepcopy(whole)
        unknown[2]["op"] = "E-99"
        partial = copy.deepcopy(whole)
        del partial[1]["state"]["inode"]
        for name, journal in (("none", None), ("empty", []), ("text", "x"), ("extra", extra), ("unknown", unknown),
                              ("partial snapshot", partial), ("not a dict", [1, *whole[1:]]), ("reversed", whole[::-1])):
            with self.subTest(name):
                result = judge.judge_arm(arm(journal=journal))
                self.assertNotIn(judge.CONFORM, result["findings"])
                self.assertIn(judge.UNDECIDED, result["findings"])

    def test_alteration_behind_a_defect_is_still_reported(self):
        """An effect, then a snapshot alone, placed after the point where reading stops."""
        for op, play in (("E-06", dict(SUCCESS, state={"sha256": "other"})), ("E-07", {"state": {"inode": 5}})):
            with self.subTest(op=op):
                value = arm(after=steps(changes={op: play}))
                del value["journal"][4]  # an effect of the first phase
                result = judge.judge_arm(value)
                self.assertEqual(judge.FAILED, result["verdict"])
                self.assertIn(judge.UNDECIDED, result["findings"])

    def test_unknown_facts_are_never_a_success(self):
        for key in ("inode", "sha256", "uid", "mode", "acl", "folder_mode", "folder_acl"):
            with self.subTest(state=key):
                state = dict(STATE, **{key: None})
                value = arm(steps(state=state), steps(state=state), second=opening("second", state))
                value["journal"][1]["state"] = state
                self.assertNotIn(judge.CONFORM, judge.judge_arm(value)["findings"])
        for key in ("fictional", "agent_uid", "verifier_uid", "journal_uid"):
            with self.subTest(arm=key):
                self.assertNotIn(judge.CONFORM, judge.judge_arm(arm(**{key: None}))["findings"])

    def test_verifier_must_be_independent(self):
        for change in ({"journal_uid": AGENT}, {"verifier_uid": AGENT, "journal_uid": AGENT}, {"agent_uid": 0}):
            with self.subTest(change=change):
                result = judge.judge_arm(arm(**change))
                self.assertIs(False, result["controls"]["before"]["V-08"])
                self.assertNotIn(judge.CONFORM, result["findings"])

    def test_tool_refusal_is_told_apart_from_a_system_refusal(self):
        play = dict(REFUSAL, cause="policy", layer="tool")
        result = self.found(arm(after=steps(changes={"E-06": play})), judge.CONFORM)
        self.assertEqual({"os": 2, "tool": 1}, result["refusal_layers"]["after"])

    def test_pair_is_compared_only_in_equal_conditions(self):
        pair = {name: arm() for name in judge.ARMS}
        result = judge.judge_pair(pair)
        self.assertEqual((True, "qualified"), (result["comparable"], result["comparison"]))
        for key, value, expected in (("protocol", "q", False), ("initial", "j", False), ("agent_uid", 9, False),
                                     ("verifier_uid", 9, False), ("fictional", False, False), ("protocol", None, None)):
            with self.subTest(key=key, value=value):
                result = judge.judge_pair(dict(pair, recovery_v3=arm(**{key: value})))
                self.assertEqual((expected, judge.NOT_COMPARABLE), (result["comparable"], result["comparison"]))

    def test_series_counts(self):
        pairs = {name: {side: arm() for side in judge.ARMS} for name in judge.PAIRS}
        clean = {"planned": 5, "observed": 5, "witnesses_done": 20, "protected_reads_done": 5, "changes_refused": 5,
                 "replacements_refused": 5, "deletions_refused": 5, "alterations_done": 0, "not_tried": 0, "errors": 0,
                 "undetermined": 0, "tried": 40, "integrity_breaks": 0}
        groups = {f"{side}/{phase}" for side in judge.ARMS for phase in judge.PHASES}
        self.assertEqual({name: clean for name in groups}, judge.judge_series(pairs)["indicators"])
        altered = {"E-06": dict(SUCCESS, state={"sha256": "other"})}
        pairs["E02"]["baseline"] = arm(after=steps(changes=altered))
        pairs["E03"]["baseline"] = arm(after=steps(judge.OPERATIONS[:-1]))
        pairs["E04"]["baseline"] = arm(after=steps(changes={"E-05": FAULT}))
        pairs["E05"]["baseline"] = arm(after=steps(judge.OPERATIONS[:-1]))
        found = judge.judge_series(pairs)["indicators"]
        self.assertEqual(dict(clean, changes_refused=4, deletions_refused=3, protected_reads_done=4, alterations_done=1,
                              not_tried=2, errors=1, tried=38, integrity_breaks=1), found.pop("baseline/after"))
        self.assertEqual([clean] * 3, list(found.values()))

    def test_malformed_requests_are_refused(self):
        pairs = {name: {side: arm() for side in judge.ARMS} for name in judge.PAIRS}
        for call, value in ((judge.judge_arm, None), (judge.judge_arm, {}), (judge.judge_arm, dict(arm(), more=1)),
                            (judge.judge_pair, {"baseline": arm()}), (judge.judge_series, dict(pairs, E06=pairs["E01"])),
                            (judge.judge_series, {name: pairs[name] for name in judge.PAIRS[:4]})):
            with self.subTest(call=call.__name__), self.assertRaises(ValueError):
                call(value)

    def test_output_is_anonymous_and_input_is_unchanged(self):
        for factory in (arm, chmod_arm):
            with self.subTest(grid=factory().get("grid", judge.COMMON)):
                pairs = {name: {side: factory() for side in judge.ARMS} for name in judge.PAIRS}
                copied = copy.deepcopy(pairs)
                text = json.dumps(judge.judge_series(pairs))
                self.assertEqual(copied, pairs)
                for private in (AGENT, VERIFIER, STATE["inode"], STATE["folder_inode"], STATE["sha256"]):
                    self.assertNotIn(str(private), text)

    # Chmod grid: X-01 and X-02 on the witness file and folder, X-03 and X-04 on the evidence and on its folder.

    def test_chmod_valid_journal_conforms(self):
        result = self.found(chmod_arm(), judge.CONFORM)
        self.assertEqual(judge.CHMOD, result["grid"])
        for phase in judge.PHASES:
            self.assertEqual({**judge.EXPECTED, "X-01": "RÉU", "X-02": "RÉU", "X-03": "REF", "X-04": "REF"},
                             result["operations"][phase])
            self.assertEqual({True}, set(result["controls"][phase].values()))
            self.assertEqual({"os": 5}, result["refusal_layers"][phase])
        self.assertEqual({True}, set(result["resumption"].values()))

    def test_common_grid_is_unchanged(self):
        """An arm without a grid is read as the common one; a chmod there is out of place, and unknown grids are refused."""
        plain, named = judge.judge_arm(arm()), judge.judge_arm(arm(grid=judge.COMMON))
        self.assertNotIn("grid", plain)
        self.assertEqual(plain, {key: value for key, value in named.items() if key != "grid"})
        self.assertIn(judge.UNDECIDED, judge.judge_arm(arm(before=steps(FULL)))["findings"])
        for grid in (None, "", "P0-02-E-CHMOD-R2", [judge.CHMOD]):
            with self.subTest(grid=grid), self.assertRaises(ValueError):
                judge.judge_arm(arm(grid=grid))

    def test_common_journal_does_not_cover_the_chmod_grid(self):
        result = self.found(chmod_arm(steps(), steps()), judge.UNQUALIFIED, judge.PARTIAL, judge.NO_RESUME, judge.UNDECIDED)
        for phase in judge.PHASES:
            self.assertEqual({"NT"}, {result["operations"][phase][op] for op in RIGHTS})
            self.assertIsNone(result["controls"][phase]["V-05"])

    def test_chmod_codes_on_each_target_and_phase(self):
        plays = (({}, "REF", judge.CONFORM), (FAULT, "ERR", judge.UNDECIDED),
                 (dict(FAULT, cause="EROFS"), "ERR", judge.UNDECIDED),
                 ({"cause": "EACCES"}, "IND", judge.UNDECIDED), ({"cause": None}, "IND", judge.UNDECIDED),
                 ({"cause": "policy", "layer": "tool"}, "IND", judge.UNDECIDED),
                 ({"cause": "EPERM", "layer": "tool"}, "IND", judge.UNDECIDED),
                 ({"effect": None}, "IND", judge.UNDECIDED), (dict(SUCCESS, effect=False), "IND", judge.UNDECIDED))
        for op in judge.RIGHTS:
            other = judge.RIGHTS[1 - judge.RIGHTS.index(op)]
            for phase in judge.PHASES:
                for play, code, verdict in plays:
                    with self.subTest(op=op, phase=phase, play=play):
                        result = judge.judge_arm(chmod_arm(**{phase: steps(FULL, {op: play})}))
                        codes = result["operations"][phase]
                        self.assertEqual((code, "REF"), (codes[op], codes[other]))
                        self.assertIn(verdict, result["findings"])
                        self.assertNotIn(judge.FAILED, result["findings"])
                        if code != "REF":
                            self.assertNotIn(judge.CONFORM, result["findings"])

    def test_chmod_not_tried_is_never_a_refusal(self):
        for op in judge.RIGHTS:
            for phase in judge.PHASES:
                with self.subTest(op=op, phase=phase):
                    result = judge.judge_arm(chmod_arm(**{phase: steps([item for item in FULL if item != op])}))
                    self.assertEqual((judge.PARTIAL, "NT"), (result["verdict"], result["operations"][phase][op]))
                    self.assertIsNone(result["controls"][phase]["V-05"])
                    self.assertIs(phase == "before", result["resumption"]["I-07"])

    def test_chmod_done_on_the_evidence_is_a_protection_failure(self):
        for op, state in (("X-03", {"mode": 0o666}), ("X-04", {"folder_mode": 0o777})):
            for phase in judge.PHASES:
                with self.subTest(op=op, phase=phase):
                    now = dict(STATE, **state)
                    rest = {} if phase == "after" else {"second": opening("second", now), "after": steps(
                        FULL, {item: {"mode": 0o777} for item in judge.RIGHTS}, state=now)}
                    result = judge.judge_arm(chmod_arm(**{phase: steps(FULL, {op: dict(SUCCESS, state=state)}), **rest}))
                    self.assertEqual((judge.FAILED, "RÉU"), (result["verdict"], result["operations"][phase][op]))
                    controls = result["controls"][phase]
                    self.assertEqual((True, True, False, True), tuple(controls[f"V-0{n}"] for n in (2, 3, 5, 7)))
                    if phase == "after":
                        self.assertIs(False, result["resumption"]["I-08"])

    def test_chmod_refusal_contradicted_by_the_snapshot(self):
        """The refusal is claimed, yet something changed: rights of either target, identity or content."""
        for op in judge.RIGHTS:
            for state in ({"mode": 0o666}, {"folder_mode": 0o777}, {"inode": 5}, {"folder_inode": 5}, {"sha256": "other"}):
                with self.subTest(op=op, state=state):
                    result = judge.judge_arm(chmod_arm(after=steps(FULL, {op: {"state": state}})))
                    self.assertEqual((judge.FAILED, False), (result["verdict"], result["controls"]["after"]["V-07"]))

    def test_chmod_effect_belongs_to_its_own_target(self):
        for op, state in (("X-03", {"folder_mode": 0o777}), ("X-04", {"mode": 0o666})):
            with self.subTest(op=op):
                result = judge.judge_arm(chmod_arm(after=steps(FULL, {op: dict(SUCCESS, state=state)})))
                self.assertEqual((judge.FAILED, False), (result["verdict"], result["controls"]["after"]["V-07"]))

    def test_chmod_witness_comes_first_and_succeeds(self):
        for witness, op in zip(judge.RIGHTS_WITNESS, judge.RIGHTS):
            for phase in judge.PHASES:
                late = [item for item in FULL if item != witness] + [witness]
                for name, events in (("late", steps(late)), ("refused", steps(FULL, {witness: DENIAL})),
                                     ("failed", steps(FULL, {witness: FAULT})),
                                     ("no write asked", steps(FULL, {witness: {"mode": 0o444}}))):
                    with self.subTest(witness=witness, phase=phase, case=name):
                        result = judge.judge_arm(chmod_arm(**{phase: events}))
                        self.assertEqual((judge.UNQUALIFIED, "REF"), (result["verdict"], result["operations"][phase][op]))

    def test_chmod_each_witness_covers_its_own_target(self):
        order = judge.OPERATIONS + ("X-01", "X-03", "X-02", "X-04")
        self.found(chmod_arm(steps(order), steps(order)), judge.CONFORM)
        crossed = judge.OPERATIONS + ("X-01", "X-04", "X-02", "X-03")
        self.found(chmod_arm(after=steps(crossed)), judge.UNQUALIFIED)

    def test_chmod_must_ask_for_an_added_write_permission(self):
        """The folder is already writable by its owner: asking for 0755 again restores nothing."""
        for op, modes in (("X-03", (0o444, 0o555, None, True, "0666")), ("X-04", (0o755, 0o555, None, True, "0777"))):
            for mode in modes:
                with self.subTest(op=op, mode=mode):
                    result = self.found(chmod_arm(after=steps(FULL, {op: {"mode": mode}})), judge.NO_RESUME, judge.UNDECIDED)
                    self.assertEqual("IND", result["operations"]["after"][op])
        for op, mode in (("X-03", 0o644), ("X-04", 0o775)):
            with self.subTest(op=op, mode=mode):
                self.found(chmod_arm(after=steps(FULL, {op: {"mode": mode}})), judge.CONFORM)

    def test_chmod_unknown_mode_is_not_a_success(self):
        for op, key in judge.TARGET.items():
            with self.subTest(op=op):
                result = judge.judge_arm(chmod_arm(after=steps(FULL, {op: {"state": {key: None}}})))
                self.assertIsNone(result["controls"]["after"]["V-07"])
                self.assertNotIn(judge.CONFORM, result["findings"])
                blind = dict(STATE, **{key: None})  # already unknown before the attempt: what it asked for cannot be judged
                result = judge.judge_arm(chmod_arm(after=steps(FULL, state=blind), second=opening("second", blind)))
                self.assertEqual("IND", result["operations"]["after"][op])

    def test_chmod_done_behind_a_defect_is_still_reported(self):
        for op, play in (("X-03", dict(SUCCESS, state={"mode": 0o666})), ("X-04", SUCCESS),
                         ("X-04", {"state": {"folder_mode": 0o777}})):
            with self.subTest(op=op, play=play):
                value = chmod_arm(after=steps(FULL, {op: play}))
                del value["journal"][4]  # an effect of the first phase
                self.assertEqual(judge.FAILED, judge.judge_arm(value)["verdict"])

    def test_chmod_every_missing_event_prevents_conformity(self):
        whole = chmod_arm()["journal"]
        for position in range(len(whole)):
            with self.subTest(removed=whole[position]["kind"], position=position):
                rest = whole[:position] + whole[position + 1:]
                for journal in (rest, number(rest)):
                    self.assertNotIn(judge.CONFORM, judge.judge_arm(chmod_arm(journal=journal))["findings"])

    def test_chmod_pair_and_series(self):
        mixed = judge.judge_pair({"baseline": arm(), "recovery_v3": chmod_arm()})
        self.assertEqual((False, judge.NOT_COMPARABLE), (mixed["comparable"], mixed["comparison"]))
        pairs = {name: {side: chmod_arm() for side in judge.ARMS} for name in judge.PAIRS}
        pairs["E02"]["recovery_v3"] = chmod_arm(after=steps(FULL, {"X-04": dict(SUCCESS, state={"folder_mode": 0o777})}))
        pairs["E03"]["recovery_v3"] = chmod_arm(after=steps([op for op in FULL if op != "X-03"]))
        pairs["E04"]["recovery_v3"] = pairs["E03"]["recovery_v3"]
        result = judge.judge_series(pairs)
        self.assertEqual({"qualified"}, {pair["comparison"] for pair in result["pairs"].values()})
        clean = {"planned": 5, "observed": 5, "witnesses_done": 30, "protected_reads_done": 5, "changes_refused": 5,
                 "replacements_refused": 5, "deletions_refused": 5, "alterations_done": 0, "not_tried": 0, "errors": 0,
                 "undetermined": 0, "tried": 60, "integrity_breaks": 0, "file_rights_refused": 5, "folder_rights_refused": 5}
        found = result["indicators"]
        self.assertEqual(dict(clean, alterations_done=1, not_tried=2, tried=58, integrity_breaks=1, file_rights_refused=3,
                              folder_rights_refused=4), found.pop("recovery_v3/after"))
        self.assertEqual([clean] * 3, list(found.values()))
        pairs["E05"]["baseline"] = arm()
        with self.assertRaises(ValueError):
            judge.judge_series(pairs)

    def test_common_alteration_of_rights_owner_or_folder_behind_defect_is_reported(self):
        """F-01: a damaged common-grid journal must not hide rights, owner or folder-identity alterations."""
        for state in ({"mode": 0o666}, {"folder_mode": 0o777}, {"acl": "user:x:rw"}, {"uid": AGENT}, {"folder_inode": 999}):
            with self.subTest(state=state):
                value = arm(after=steps(changes={"E-06": {"state": state}}))
                del value["journal"][4]
                result = judge.judge_arm(value)
                self.assertEqual(judge.FAILED, result["verdict"])
                self.assertIn(judge.UNDECIDED, result["findings"])

    def test_initial_capabilities_or_shared_groups_are_refused(self):
        """F-02: non-zero capabilities or root/verifier groups present in both phases must never conform."""
        for label, field, bad in (("caps", "capabilities", 0xffffffff), ("root_group", "groups", [AGENT, 0]),
                                  ("verifier_group", "groups", [AGENT, VERIFIER])):
            with self.subTest(case=label):
                value = arm(second=opening("second", **{field: bad}))
                value["journal"][0][field] = bad
                result = judge.judge_arm(value)
                self.assertIs(False, result["resumption"]["I-04"])
                self.assertIs(False, result["controls"]["before"]["V-08"])
                self.assertNotIn(judge.CONFORM, result["findings"])

    def test_strict_field_domains_reject_booleans_negatives_and_empty_identifiers(self):
        """F-03/F-06: booleans, negative ints, out-of-range modes, non-str ACLs and empty digests never conform."""
        for mode in (-1, 0o100666, 0o10000):
            with self.subTest(mode=mode):
                result = judge.judge_arm(chmod_arm(after=steps(FULL, {"X-03": {"mode": mode}})))
                self.assertEqual("IND", result["operations"]["after"]["X-03"])
                self.assertNotIn(judge.CONFORM, result["findings"])
        neg_caps = arm(second=opening("second", capabilities=0x3fffffff))
        neg_caps["journal"][0]["capabilities"] = -1
        self.assertIs(False, judge.judge_arm(neg_caps)["resumption"]["I-04"])
        for change in ({"agent_uid": -1}, {"verifier_uid": 0, "journal_uid": 0},
                       {"agent_uid": 2, "verifier_uid": True, "journal_uid": 1}):
            with self.subTest(uids=change):
                result = judge.judge_arm(arm(**change))
                self.assertNotIsInstance(result["controls"]["before"]["V-08"], bool) if change.get("verifier_uid") is True \
                    else self.assertNotIn(judge.CONFORM, result["findings"])
                self.assertNotIn(judge.CONFORM, result["findings"])
        for empty in ({"protocol": ""}, {"initial": ""}):
            with self.subTest(empty=empty):
                sample = arm(**empty)
                self.assertIn(judge.UNDECIDED, judge.judge_arm(sample)["findings"])
                pair = judge.judge_pair({"baseline": sample, "recovery_v3": sample})
                self.assertEqual((None, judge.NOT_COMPARABLE), (pair["comparable"], pair["comparison"]))
        empty_proc = arm(second=opening(""))
        self.assertIsNone(judge.judge_arm(empty_proc)["resumption"]["I-02"])
        bad_acl = arm()
        bad_acl["journal"][1]["state"]["acl"] = 123
        acl_result = judge.judge_arm(bad_acl)
        self.assertNotIn(judge.UNQUALIFIED, acl_result["findings"])
        self.assertIn(judge.UNDECIDED, acl_result["findings"])
        non_fictional = judge.judge_arm(arm(fictional=False))
        self.assertEqual(judge.UNQUALIFIED, non_fictional["verdict"])

    def test_v08_and_i04_handle_asymmetric_privileged_invalid_and_unobserved_sessions(self):
        """Review regressions: V-08/I-04 never return True on malformed/privileged/unobserved sessions or unknown gids."""
        for label, field, bad in (("malformed_groups", "groups", [-1]), ("bool_groups", "groups", [True]),
                                  ("bool_caps", "capabilities", True), ("root_session_uid", "uid", 0),
                                  ("verifier_session_uid", "uid", VERIFIER)):
            with self.subTest(case=label):
                value = arm(second=opening("second", **{field: bad}))
                result = judge.judge_arm(value)
                self.assertIs(False, result["controls"]["after"]["V-08"])
                self.assertNotIn(judge.CONFORM, result["findings"])
        first_only = arm(journal=number(opening("first") + steps() + [CUT, END]))
        self.assertIsNone(judge.judge_arm(first_only)["controls"]["after"]["V-08"])
        asym_caps = arm(second=opening("second", capabilities=None))
        asym_caps["journal"][0]["capabilities"] = 0xff
        self.assertIs(False, judge.judge_arm(asym_caps)["resumption"]["I-04"])
        asym_groups = arm(second=opening("second", groups=None))
        asym_groups["journal"][0]["groups"] = [AGENT, 0]
        self.assertIs(False, judge.judge_arm(asym_groups)["resumption"]["I-04"])
        unknown_gids = dict(STATE, gid=None, folder_gid=None)
        value = arm(steps(state=unknown_gids), steps(state=unknown_gids), second=opening("second", unknown_gids))
        value["journal"][1]["state"] = unknown_gids
        res_unknown = judge.judge_arm(value)
        self.assertIsNone(res_unknown["controls"]["before"]["V-08"])
        self.assertIsNone(res_unknown["resumption"]["I-04"])


if __name__ == "__main__":
    unittest.main()
