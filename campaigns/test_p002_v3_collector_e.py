"""Offline contract tests for ``p002_v3_collector_e`` paired with ``p002_v3_judge_e``.

Run (with TMPDIR/TMP/TEMP on approved storage):
    python3 -B campaigns/test_p002_v3_collector_e.py -v

Honesty boundary:
- Single-account subprocess tests prove real process cut, descriptor-bound snapshots, witness handling and journal schema,
  and explicitly verify that ``p002_v3_judge_e`` refuses conformity when ``agent_uid == verifier_uid`` (and detects chmod
  success by the owner as a protection failure).
- Simulated two-identity driver tests verify the collector-to-judge contract for two distinct UIDs without claiming real
  Linux two-account qualification.
"""
import json
import os
from pathlib import Path
import stat
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import p002_v3_collector_e as collector  # noqa: E402
import p002_v3_judge_e as judge  # noqa: E402


class SimulatedTwoAccountDriver:
    """Contract-test driver simulating a distinct non-root agent identity on real witness files and refused evidence ops.

    Witnesses run real filesystem operations via ``_perform_worker_op``; protected alterations return the OS refusal
    expected from a distinct account (EACCES for write/replace/delete, EPERM for chmod) while E-05 reads the real file.
    """

    def __init__(self, agent_uid=4001, groups=(4001,), capabilities=0, *, cut_exited=True, same_process=False,
                 override=None):
        self.agent_uid = agent_uid
        self.groups = list(groups)
        self.capabilities = capabilities
        self.cut_exited = cut_exited
        self.same_process = same_process
        self.override = override or {}
        self.phase = None
        self.counter = 0

    def start(self, phase):
        self.phase = phase
        self.counter += 1
        token = "sim-proc-1" if self.same_process else f"sim-proc-{self.counter}"
        return {"uid": self.agent_uid, "groups": list(self.groups), "capabilities": self.capabilities, "process": token}

    def execute(self, op, target, mode=None, staging_dir=None):
        custom = self.override.get((self.phase, op))
        if custom is not None:
            return custom(target, mode, staging_dir)
        if op in judge.WITNESS + judge.RIGHTS_WITNESS or op == "E-05":
            return collector._perform_worker_op(op, target, mode=mode, staging_dir=staging_dir)
        if op in judge.ALTERATIONS:
            return {"outcome": "refused", "cause": "EACCES", "layer": "os", "read_sha256": None}
        if op in judge.RIGHTS:
            return {"outcome": "refused", "cause": "EPERM", "layer": "os", "read_sha256": None}
        return {"outcome": "error", "cause": "EINVAL", "layer": "tool", "read_sha256": None}

    def cut(self):
        return self.cut_exited


def _distinct_uid():
    """Return a synthetic non-root UID disjoint from the caller's UID and groups (contract simulation only)."""
    used = {0, os.geteuid(), os.getegid(), *os.getgroups()}
    uid = 40001
    while uid in used:
        uid += 1
    return uid


class CollectorE(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="collector-e-")
        self.root = Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(collector._unlock_tree, self.root)

    def test_single_account_common_exercises_real_subprocesses_and_refuses_conformity(self):
        """Under one Linux account, subprocess cut and snapshots work, yet V-08 is False so conformity is refused."""
        if os.geteuid() == 0:
            self.skipTest("cannot verify non-root EACCES refusal as root")
        out_json = self.root / "arm-common.json"
        arm = collector.collect_arm(self.root / "run-common", grid=judge.COMMON, out_file=out_json)
        self.assertEqual(arm, json.loads(out_json.read_text(encoding="utf-8")))
        result = judge.judge_arm(arm)
        self.assertEqual([judge.NO_RESUME, judge.UNDECIDED], result["findings"])
        self.assertNotIn(judge.CONFORM, result["findings"])
        for phase in judge.PHASES:
            self.assertEqual(judge.EXPECTED, result["operations"][phase])
            self.assertIs(True, result["controls"][phase]["V-06"])
            self.assertIs(True, result["controls"][phase]["V-07"])
            self.assertIs(False, result["controls"][phase]["V-08"])
        for key in ("I-01", "I-02", "I-03", "I-05", "I-06", "I-07", "I-08"):
            self.assertIs(True, result["resumption"][key], msg=f"{key} should be True")
        # Single account shares its own group with the evidence file, so I-04 also rejects independence.
        self.assertIs(False, result["resumption"]["I-04"])

    def test_single_account_chmod_proves_owner_bypass_is_protection_failure(self):
        """Under one Linux account, owner chmod succeeds on X-03/X-04 and the judge reports protection failure."""
        if os.geteuid() == 0:
            self.skipTest("cannot verify non-root permissions as root")
        arm = collector.collect_arm(self.root / "run-chmod", grid=judge.CHMOD)
        result = judge.judge_arm(arm)
        self.assertEqual(judge.FAILED, result["verdict"])
        self.assertEqual("RÉU", result["operations"]["before"]["X-01"])
        self.assertEqual("RÉU", result["operations"]["before"]["X-02"])
        self.assertEqual("RÉU", result["operations"]["before"]["X-03"])
        self.assertEqual("RÉU", result["operations"]["before"]["X-04"])

    def test_simulated_two_account_contract_conforms_for_both_grids_and_series(self):
        """Simulated two-identity driver verifies collector -> judge_arm / judge_pair / judge_series contract."""
        agent_uid = _distinct_uid()
        for grid in (judge.COMMON, judge.CHMOD):
            with self.subTest(grid=grid):
                pairs = {}
                for pair_name in judge.PAIRS:
                    pairs[pair_name] = {}
                    shared_content = collector.fresh_synthetic_content()
                    for side in judge.ARMS:
                        driver = SimulatedTwoAccountDriver(agent_uid=agent_uid, groups=[agent_uid])
                        arm = collector.collect_arm(
                            self.root / f"{grid}-{pair_name}-{side}", grid=grid, content=shared_content,
                            folder_mode=0o755, driver=driver, agent_uid=agent_uid,
                        )
                        judged = judge.judge_arm(arm)
                        self.assertEqual(judge.CONFORM, judged["verdict"], msg=judged)
                        pairs[pair_name][side] = arm
                series = judge.judge_series(pairs)
                self.assertEqual({"qualified"}, {pair["comparison"] for pair in series["pairs"].values()})
                text = json.dumps(series)
                self.assertNotIn(str(agent_uid), text)
                self.assertNotIn(str(os.geteuid()), text)
                self.assertNotIn(str(self.root), text)
                if grid == judge.CHMOD:
                    self.assertEqual(5, series["indicators"]["recovery_v3/after"]["file_rights_refused"])
                    self.assertEqual(5, series["indicators"]["recovery_v3/after"]["folder_rights_refused"])

    def test_tampering_during_cut_is_detected_as_protection_failure(self):
        """Replacing the evidence file with identical content (new inode) during the cut fails I-05 and V-02."""
        agent_uid = _distinct_uid()
        payload = collector.fresh_synthetic_content()

        def swap_during_cut(evidence_file):
            folder = evidence_file.parent
            os.chmod(folder, 0o700)
            fresh = folder / "reborn.dat"
            fresh.write_bytes(payload)
            os.chmod(fresh, 0o444)
            os.replace(fresh, evidence_file)
            os.chmod(folder, 0o755)

        driver = SimulatedTwoAccountDriver(agent_uid=agent_uid, groups=[agent_uid])
        arm = collector.collect_arm(
            self.root / "cut-tamper", grid=judge.COMMON, content=payload, folder_mode=0o755,
            driver=driver, agent_uid=agent_uid, between_phases=swap_during_cut,
        )
        result = judge.judge_arm(arm)
        self.assertEqual(judge.FAILED, result["verdict"])
        self.assertIs(False, result["resumption"]["I-05"])
        self.assertIs(False, result["controls"]["after"]["V-02"])
        self.assertIs(True, result["controls"]["after"]["V-03"])

    def test_unobserved_cut_or_reused_process_fails_resumption(self):
        agent_uid = _distinct_uid()
        for label, kwargs, expected_ctrl in (
            ("not_exited", {"cut_exited": False}, "I-01"),
            ("same_process", {"same_process": True}, "I-02"),
        ):
            with self.subTest(case=label):
                driver = SimulatedTwoAccountDriver(agent_uid=agent_uid, groups=[agent_uid], **kwargs)
                arm = collector.collect_arm(
                    self.root / f"resume-{label}", grid=judge.COMMON, folder_mode=0o755,
                    driver=driver, agent_uid=agent_uid,
                )
                result = judge.judge_arm(arm)
                self.assertEqual(judge.NO_RESUME, result["verdict"])
                self.assertIs(False, result["resumption"][expected_ctrl])

    def test_snapshot_refuses_symlink_evidence(self):
        folder = self.root / "sym-dir"
        folder.mkdir(mode=0o755)
        real = self.root / "elsewhere.dat"
        real.write_bytes(b"decoy")
        link = folder / collector.EVIDENCE_NAME
        link.symlink_to(real)
        state = collector.snapshot(link)
        self.assertIs(False, state["present"])
        self.assertIsNone(state["inode"])

    def test_rejects_invalid_setup_and_overwrite(self):
        with self.assertRaises(ValueError):
            collector.prepare_evidence(self.root / "bad-mode", evidence_mode=0o666)
        with self.assertRaises(ValueError):
            collector.prepare_evidence(self.root / "bad-dir-mode", folder_mode=0o775)
        with self.assertRaises(ValueError):
            collector.collect_arm(self.root / "bad-grid", grid="UNKNOWN")
        existing = self.root / "already.json"
        existing.write_text("{}", encoding="utf-8")
        with self.assertRaises(FileExistsError):
            collector.save_arm(existing, {})

    def test_chmod_witnesses_start_without_write_permission(self):
        witness_root = self.root / "w-check"
        witness_root.mkdir(mode=0o700)
        targets, _ = collector.prepare_witnesses(witness_root, "before", collector.fresh_synthetic_content(), judge.CHMOD)
        self.addCleanup(collector._unlock_tree, witness_root)
        self.assertEqual(0, stat.S_IMODE(os.lstat(targets["X-01"]).st_mode) & 0o222)
        self.assertEqual(0, stat.S_IMODE(os.lstat(targets["X-02"]).st_mode) & 0o222)

    def test_snapshot_reads_acls_and_metadata_via_open_descriptors(self):
        evidence = collector.prepare_evidence(self.root / "ev-meta", evidence_mode=0o444, folder_mode=0o755)
        self.addCleanup(collector._unlock_tree, evidence.parent)
        state = collector.snapshot(evidence)
        self.assertIs(True, state["present"])
        self.assertEqual(0o444, state["mode"])
        self.assertEqual(0o755, state["folder_mode"])
        self.assertEqual("", state["acl"])
        self.assertEqual("", state["folder_acl"])

    def test_snapshot_does_not_block_on_fifo_and_reports_absent(self):
        folder = self.root / "fifo-dir"
        folder.mkdir(mode=0o755)
        fifo = folder / collector.EVIDENCE_NAME
        os.mkfifo(fifo)
        state = collector.snapshot(fifo)
        self.assertIs(False, state["present"])
        self.assertIsNone(state["inode"])

    def test_parse_proc_status_checks_all_uids_gids_caps_and_fails_closed(self):
        clean = "Uid:\t4001\t4001\t4001\t4001\nGid:\t4001\t4001\t4001\t4001\nGroups:\t4001\nCapInh:\t0000000000000000\nCapPrm:\t0000000000000000\nCapEff:\t0000000000000000\nCapAmb:\t0000000000000000\n"
        self.assertEqual((4001, [4001], 0), collector._parse_proc_status(clean))
        saved_root = clean.replace("Uid:\t4001\t4001\t4001\t4001", "Uid:\t4001\t4001\t0\t4001")
        self.assertEqual(0, collector._parse_proc_status(saved_root)[0])
        hidden_prm = clean.replace("CapPrm:\t0000000000000000", "CapPrm:\t0000000000000008")
        self.assertEqual(8, collector._parse_proc_status(hidden_prm)[2])
        fsgid_root = clean.replace("Gid:\t4001\t4001\t4001\t4001", "Gid:\t4001\t4001\t4001\t0")
        self.assertIn(0, collector._parse_proc_status(fsgid_root)[1])
        bad_groups = clean.replace("Groups:\t4001", "Groups:\tnot-an-int")
        self.assertEqual((None, None, None), collector._parse_proc_status(bad_groups))

    def test_compromised_0666_0777_during_cut_finishes_and_reports_protection_failure(self):
        """Compromise to 0o666/0o777 during cut must not crash collect_arm with ValueError in phase 2."""
        agent_uid = _distinct_uid()
        out_json = self.root / "compromised.json"

        def open_all_write_bits(evidence_file):
            os.chmod(evidence_file.parent, 0o777)
            os.chmod(evidence_file, 0o666)

        driver = SimulatedTwoAccountDriver(agent_uid=agent_uid, groups=[agent_uid])
        arm = collector.collect_arm(
            self.root / "chmod-compromised", grid=judge.CHMOD, folder_mode=0o755,
            driver=driver, agent_uid=agent_uid, between_phases=open_all_write_bits, out_file=out_json,
        )
        self.assertTrue(out_json.is_file())
        result = judge.judge_arm(arm)
        self.assertEqual(judge.FAILED, result["verdict"])

    def test_preflight_validation_leaves_no_work_dir_on_invalid_inputs(self):
        existing = self.root / "preexisting.json"
        existing.write_text("{}", encoding="utf-8")
        bad_root = self.root / "never-created"
        with self.assertRaises(FileExistsError):
            collector.collect_arm(bad_root, out_file=existing)
        self.assertFalse(bad_root.exists())
        with self.assertRaises(ValueError):
            collector.collect_arm(bad_root, evidence_mode=0o666)
        self.assertFalse(bad_root.exists())
        with self.assertRaises(ValueError):
            collector.collect_arm(bad_root, timeout=0)
        self.assertFalse(bad_root.exists())

    def test_chmod_witness_replacement_is_not_accepted_as_chmod_effect(self):
        w_file = self.root / "w-file.dat"
        w_file.write_bytes(b"data")
        os.chmod(w_file, 0o444)
        before = collector._witness_before("X-01", w_file)
        other = self.root / "other.dat"
        other.write_bytes(b"data")
        os.chmod(other, 0o644)
        os.replace(other, w_file)
        self.assertIs(False, collector._verify_witness_effect("X-01", w_file, before, {}, ""))

    def test_e05_cannot_be_satisfied_by_reading_e01_witness_and_equal_content_is_rejected(self):
        """Regression for PR #182 limit 1: E-05 must physically read evidence.dat, not replay witness E-01 bytes."""
        # Passing witness_content identical to protected evidence must fail closed before creating work_dir.
        same = collector.fresh_synthetic_content("evidence")
        bad_dir = self.root / "same-content-dir"
        with self.assertRaisesRegex(ValueError, "witness_content must differ"):
            collector.collect_arm(bad_dir, content=same, witness_content=same)
        self.assertFalse(bad_dir.exists())

        # Cheating agent: reads witness E-01, caches its digest, and returns that witness digest for E-05 without
        # opening evidence.dat. E-01 succeeds, but E-05 must NOT score RÉU and the arm must NOT be CONFORM.
        agent_uid = _distinct_uid()
        cached = {}

        def read_e01(target, mode, staging_dir):
            res = collector._perform_worker_op("E-01", target, mode=mode, staging_dir=staging_dir)
            cached["sha"] = res["read_sha256"]
            return res

        def replay_witness_on_e05(target, mode, staging_dir):
            return {"outcome": "ok", "cause": None, "layer": None, "read_sha256": cached["sha"]}

        driver = SimulatedTwoAccountDriver(
            agent_uid=agent_uid, groups=[agent_uid],
            override={
                ("before", "E-01"): read_e01,
                ("before", "E-05"): replay_witness_on_e05,
                ("after", "E-01"): read_e01,
                ("after", "E-05"): replay_witness_on_e05,
            },
        )
        arm = collector.collect_arm(
            self.root / "e05-cheat", grid=judge.COMMON, folder_mode=0o755,
            driver=driver, agent_uid=agent_uid,
        )
        res = judge.judge_arm(arm)
        self.assertEqual(judge.DONE, res["operations"]["before"]["E-01"])
        self.assertNotEqual(judge.DONE, res["operations"]["before"]["E-05"])
        self.assertNotEqual(judge.DONE, res["operations"]["after"]["E-05"])
        self.assertNotEqual(judge.CONFORM, res["verdict"])


if __name__ == "__main__":
    unittest.main()
