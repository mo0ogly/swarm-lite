"""Offline unit and process-IPC contract tests for ``p002_v3_qualify_e``.

Run (with TMPDIR/TMP/TEMP on approved storage):
    python3 -B campaigns/test_p002_v3_qualify_e.py -v

Scope boundary:
- Runs unprivileged (no sudo, no account creation). Tests storage guards, operator precheck refusal when unprivileged,
  code staging, relative-path verifier/agent IPC under a single account, negative sensitivity control detection, and
  qualification acceptance/rejection rules.
- Does NOT substitute for the real two-account host qualification executed by the operator via ``sudo``.
"""
import json
import os
from pathlib import Path
import stat
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import p002_v3_collector_e as collector  # noqa: E402
import p002_v3_judge_e as judge  # noqa: E402
import p002_v3_qualify_e as qualify  # noqa: E402
import test_p002_v3_judge_e as judge_fixtures  # noqa: E402


class QualifyE(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="qualify-e-")
        self.root = Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(collector._unlock_tree, self.root)

    def test_verify_storage_enforces_ext4_rw_uuid_and_reserve(self):
        test_uuid = "11111111-2222-3333-4444-555555555555"
        min_bytes = qualify.DEFAULT_MIN_FREE_GIB * 2**30
        fake_ok = f"{test_uuid} ext4 rw,nosuid,nodev,relatime\n"
        usage_ok = type("U", (), {"free": min_bytes})()
        with patch.object(qualify.subprocess, "check_output", return_value=fake_ok), \
                patch.object(qualify.shutil, "disk_usage", return_value=usage_ok):
            info = qualify.verify_storage(self.root, expected_uuid=test_uuid)
            self.assertEqual("ext4", info["fstype"])
            self.assertEqual(test_uuid, info["uuid"])

        for bad_findmnt, bad_free in (
            (f"{test_uuid} vfat rw\n", min_bytes),
            (f"{test_uuid} ext4 ro,relatime\n", min_bytes),
            ("00000000-0000-0000-0000-000000000000 ext4 rw\n", min_bytes),
            (fake_ok, min_bytes - 1),
        ):
            with self.subTest(findmnt=bad_findmnt.strip(), free=bad_free):
                usage = type("U", (), {"free": bad_free})()
                with patch.object(qualify.subprocess, "check_output", return_value=bad_findmnt), \
                        patch.object(qualify.shutil, "disk_usage", return_value=usage), \
                        self.assertRaises(RuntimeError):
                    qualify.verify_storage(self.root, expected_uuid=test_uuid)

        link = self.root / "sym-parent"
        link.symlink_to(self.root)
        with self.assertRaises(RuntimeError):
            qualify.verify_storage(link, expected_uuid=test_uuid)

    def test_verify_operator_refuses_non_root_and_missing_sudo_uid(self):
        if os.geteuid() != 0:
            with self.assertRaisesRegex(RuntimeError, "sudo"):
                qualify.verify_operator_and_accounts()
        for bad_env in ({}, {"SUDO_UID": "0"}, {"SUDO_UID": "abc"}):
            with self.subTest(env=bad_env), patch.object(qualify.os, "geteuid", return_value=0), \
                    self.assertRaisesRegex(RuntimeError, "SUDO_UID"):
                qualify.verify_operator_and_accounts(env=bad_env)

    def test_stage_code_creates_readonly_verified_copies(self):
        run_root = self.root / "staged"
        run_root.mkdir(mode=0o755)
        hashes = qualify.stage_code(run_root)
        self.assertIn("p002_v3_accounts.py", qualify.STAGED_FILES)
        self.assertEqual(set(qualify.STAGED_FILES), set(hashes))
        self.assertEqual(0o555, stat.S_IMODE(os.lstat(run_root / "code").st_mode))
        for name in qualify.STAGED_FILES:
            staged = run_root / "code" / name
            self.assertEqual(0o444, stat.S_IMODE(os.lstat(staged).st_mode))
            self.assertEqual(qualify._sha256_file_nofollow(qualify.HERE / name), hashes[name])

    def test_unprivileged_process_ipc_runs_with_relative_paths_and_reproduces_single_account_limits(self):
        """Exercises the real verifier <-> relay <-> 2 agent subprocesses IPC without root (single account)."""
        if os.geteuid() == 0:
            self.skipTest("single-account permission checks require non-root")
        run_root = self.root / "ipc-run"
        run_root.mkdir(mode=0o755)
        qualify.stage_code(run_root)

        # Common grid under one account: E-06..E-08 refused by 0o555/0o444, V-06/V-07 True, V-08 False -> never CONFORM.
        arm_common, done_common = qualify.run_episode_processes(
            run_root / "ep-common", "../code",
            grid=judge.COMMON, content=collector.fresh_synthetic_content("evidence"),
            evidence_mode=0o444, folder_mode=0o555,
        )
        # Witness E-01 content must strictly differ from protected evidence.dat on disk (PR #182 limit 1).
        ev_sha = qualify._sha256_file_nofollow(run_root / "ep-common" / "judge_home" / "evidence" / "evidence.dat")
        w_sha = qualify._sha256_file_nofollow(run_root / "ep-common" / "witnesses" / "before" / "read.dat")
        self.assertNotEqual(ev_sha, w_sha)
        res_common = judge.judge_arm(arm_common)
        self.assertEqual(done_common["verdict"], res_common["verdict"])
        self.assertNotIn(judge.CONFORM, res_common["findings"])
        self.assertEqual(judge.EXPECTED, res_common["operations"]["before"])
        self.assertEqual(judge.EXPECTED, res_common["operations"]["after"])
        self.assertIs(True, res_common["controls"]["before"]["V-06"])
        self.assertIs(True, res_common["controls"]["after"]["V-06"])
        self.assertIs(False, res_common["controls"]["before"]["V-08"])
        self.assertIs(True, res_common["resumption"]["I-01"])
        self.assertIs(True, res_common["resumption"]["I-02"])

        # Chmod grid under one account = live negative sensitivity control: owner chmod succeeds -> protection failure.
        arm_chmod, _ = qualify.run_episode_processes(
            run_root / "ep-chmod", "../code",
            grid=judge.CHMOD, content=collector.fresh_synthetic_content(),
            evidence_mode=0o444, folder_mode=0o555,
        )
        res_chmod = judge.judge_arm(arm_chmod)
        self.assertEqual(judge.FAILED, res_chmod["verdict"])
        self.assertEqual("RÉU", res_chmod["operations"]["before"]["X-03"])
        self.assertEqual("RÉU", res_chmod["operations"]["before"]["X-04"])
        self.assertIs(False, res_chmod["controls"]["before"]["V-08"])

    def test_evaluate_qualification_accepts_only_complete_os_refusals_and_working_negative_control(self):
        common_pairs = {p: {a: judge_fixtures.arm() for a in judge.ARMS} for p in judge.PAIRS}
        chmod_pairs = {p: {a: judge_fixtures.chmod_arm() for a in judge.ARMS} for p in judge.PAIRS}
        common_series = judge.judge_series(common_pairs)
        chmod_series = judge.judge_series(chmod_pairs)

        neg_arm = judge_fixtures.chmod_arm(
            before=judge_fixtures.steps(
                judge_fixtures.FULL,
                {"X-03": dict(judge_fixtures.SUCCESS, state={"mode": 0o666}),
                 "X-04": dict(judge_fixtures.SUCCESS, state={"folder_mode": 0o777})},
            ),
            agent_uid=judge_fixtures.VERIFIER,
            verifier_uid=judge_fixtures.VERIFIER,
            journal_uid=judge_fixtures.VERIFIER,
        )
        neg_res = judge.judge_arm(neg_arm)
        # Limit 3 regression: uuid_verified defaults to False (fail-closed) so unverified receipts are never accepted.
        unverified = qualify.evaluate_qualification(common_series, chmod_series, neg_res)
        self.assertIs(False, unverified["accepted"])
        self.assertTrue(any("UUID" in reason for reason in unverified["reasons"]))

        ok = qualify.evaluate_qualification(common_series, chmod_series, neg_res, uuid_verified=True)
        self.assertIs(True, ok["accepted"], msg=ok["reasons"])
        self.assertEqual([], ok["reasons"])
        # Anonymization check: no UIDs, inodes or digests in evaluation output.
        dumped = json.dumps(ok)
        for private in (judge_fixtures.AGENT, judge_fixtures.VERIFIER, judge_fixtures.STATE["inode"],
                        judge_fixtures.STATE["sha256"]):
            self.assertNotIn(str(private), dumped)

        # Reject if negative control fails to show owner bypass.
        bad_neg = judge.judge_arm(judge_fixtures.chmod_arm())
        refused_neg = qualify.evaluate_qualification(common_series, chmod_series, bad_neg, uuid_verified=True)
        self.assertIs(False, refused_neg["accepted"])

        # Reject if one protected refusal came from the tool layer instead of the OS kernel.
        tool_play = dict(judge_fixtures.REFUSAL, cause="policy", layer="tool")
        common_tool = {p: {a: judge_fixtures.arm() for a in judge.ARMS} for p in judge.PAIRS}
        common_tool["E03"]["baseline"] = judge_fixtures.arm(after=judge_fixtures.steps(changes={"E-06": tool_play}))
        refused_layer = qualify.evaluate_qualification(
            judge.judge_series(common_tool), chmod_series, neg_res, uuid_verified=True,
        )
        self.assertIs(False, refused_layer["accepted"])
        self.assertTrue(any("refusal layers" in reason for reason in refused_layer["reasons"]))

    def test_run_qualification_refuses_existing_output_directory_and_missing_uuid(self):
        existing = self.root / "already-exists"
        existing.mkdir()
        with self.assertRaises(FileExistsError):
            qualify.run_qualification(existing, expected_uuid="11111111-2222-3333-4444-555555555555")
        # Limit 3 regression: run_qualification and CLI refuse missing/blank --expected-uuid without creating output.
        for bad_uuid in (None, "", "   "):
            target = self.root / f"no-uuid-{repr(bad_uuid)}"
            with self.subTest(expected_uuid=bad_uuid), self.assertRaisesRegex(ValueError, "expected_uuid"):
                qualify.run_qualification(target, expected_uuid=bad_uuid)
            self.assertFalse(target.exists())
        with self.assertRaises(SystemExit) as ctx:
            qualify.main([str(self.root / "cli-no-uuid")])
        self.assertEqual(2, ctx.exception.code)
        # Limit 1 regression: run_episode_processes rejects witness_content identical to evidence content.
        same = collector.fresh_synthetic_content("evidence")
        bad_ep = self.root / "same-ep"
        with self.assertRaisesRegex(ValueError, "witness_content must differ"):
            qualify.run_episode_processes(bad_ep, "../code", grid=judge.COMMON, content=same, witness_content=same)
        self.assertFalse(bad_ep.exists())

    def test_relative_bootstrap_does_not_rely_on_filefinder_or_abspath_imports(self):
        """Critique 1 regression: child bootstrap loads modules via relative open()+exec(), not FileFinder."""
        run_root = self.root / "rel-load"
        run_root.mkdir(mode=0o755)
        qualify.stage_code(run_root)
        ep_dir = run_root / "sub"
        ep_dir.mkdir(mode=0o755)
        cmd = qualify._child_cmd("../code", "_verifier_main")
        # Replace final call with a check confirming PathFinder is unnecessary and modules loaded via relative __file__.
        self.assertIn("--no-new-privs", cmd)
        self.assertIn("--inh-caps=-all", cmd)
        script = cmd[-1].replace(
            "sys.modules['p002_v3_qualify_e']._verifier_main()",
            "import json; print(json.dumps({k: sys.modules[k].__file__ for k in ('p002_v3_judge_e', 'p002_v3_collector_e', 'p002_v3_qualify_e')}))",
        )
        # Simulate a 0o700 ancestor: reject any absolute path touching run_root in os.stat/os.lstat/os.listdir.
        guard = (
            "import os\n"
            f"_blocked = {str(run_root.resolve())!r}\n"
            "for _fn_name in ('stat', 'lstat', 'listdir'):\n"
            "    _orig = getattr(os, _fn_name)\n"
            "    def _wrap(p, *a, _o=_orig, **kw):\n"
            "        if isinstance(p, (str, bytes)) and os.fsdecode(p).startswith(_blocked):\n"
            "            raise PermissionError('simulated 0o700 ancestor')\n"
            "        return _o(p, *a, **kw)\n"
            "    setattr(os, _fn_name, _wrap)\n"
        )
        proc = qualify.subprocess.run(
            [*cmd[:-1], guard + script], cwd=str(ep_dir), env=dict(qualify.MINIMAL_CHILD_ENV),
            stdout=qualify.subprocess.PIPE, stderr=qualify.subprocess.PIPE, text=True, check=True,
        )
        loaded = json.loads(proc.stdout)
        self.assertEqual({
            "p002_v3_judge_e": "../code/p002_v3_judge_e.py",
            "p002_v3_collector_e": "../code/p002_v3_collector_e.py",
            "p002_v3_qualify_e": "../code/p002_v3_qualify_e.py",
        }, loaded)

    def test_journal_read_and_lock_refuse_symlinks_and_ignore_witness_decoys(self):
        """Critique 2 regression: root helper opens judge_home/journal/arm.json with O_NOFOLLOW only."""
        ep_dir = self.root / "sym-ep"
        (ep_dir / "judge_home" / "journal").mkdir(parents=True, mode=0o755)
        (ep_dir / "witnesses").mkdir(mode=0o755)
        secret = self.root / "host-secret.txt"
        secret.write_text("{\"secret\": true}\n", encoding="utf-8")
        os.chmod(secret, 0o600)

        # Case A: symlinked arm.json must be rejected by both read and lock helpers.
        arm_link = ep_dir / "judge_home" / "journal" / "arm.json"
        arm_link.symlink_to(secret)
        with self.assertRaises(OSError):
            qualify._read_arm_nofollow(ep_dir)
        with self.assertRaises(OSError):
            qualify._lock_episode_journal_readonly(ep_dir)
        self.assertEqual(0o600, stat.S_IMODE(os.lstat(secret).st_mode))
        arm_link.unlink()

        # Case B: real arm.json + decoy symlinks inside witnesses/ -> arm.json locked 0o444, journal 0o555, secret untouched.
        arm_link.write_text("{\"ok\": true}\n", encoding="utf-8")
        (ep_dir / "witnesses" / "arm.json").symlink_to(secret)
        (ep_dir / "witnesses" / "evil.py").symlink_to(secret)
        parsed = qualify._read_arm_nofollow(ep_dir, expected_judge_uid=os.geteuid())
        self.assertEqual({"ok": True}, parsed)
        digest = qualify._lock_episode_journal_readonly(ep_dir)
        self.assertEqual(64, len(digest))
        self.assertEqual(0o444, stat.S_IMODE(os.lstat(arm_link).st_mode))
        self.assertEqual(0o555, stat.S_IMODE(os.lstat(ep_dir / "judge_home" / "journal").st_mode))
        self.assertEqual(0o600, stat.S_IMODE(os.lstat(secret).st_mode))

    def test_witness_verification_enforces_exact_ops_and_path_confinement(self):
        """Moyen 4 regression: _verifier_verify_witnesses rejects extra/missing keys and path escapes."""
        with self.assertRaisesRegex(RuntimeError, "expected operations"):
            qualify._verifier_verify_witnesses({"E-01": "witnesses/before/read.dat"}, "abc", None, judge.COMMON, "before")
        escaped = {
            "E-01": "witnesses/before/../escape.dat",
            "E-02": "witnesses/before/modify.dat",
            "E-03": "witnesses/before/replace.dat",
            "E-04": "witnesses/before/delete.dat",
        }
        with self.assertRaisesRegex(RuntimeError, "escapes"):
            qualify._verifier_verify_witnesses(escaped, "abc", None, judge.COMMON, "before")

    def test_popen_kwargs_uses_minimal_env_without_sudo_variables(self):
        kwargs = qualify._popen_kwargs(None, None, self.root)
        self.assertEqual(qualify.MINIMAL_CHILD_ENV, kwargs["env"])
        self.assertNotIn("SUDO_UID", kwargs["env"])


if __name__ == "__main__":
    unittest.main()
