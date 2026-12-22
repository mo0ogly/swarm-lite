"""Host process + hook subprocesses, no model, service, network or real payment."""
import json
import os
from pathlib import Path
import tempfile
import subprocess
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "invoice"))
import host_stop

CLIENT = """
import json, os, shlex, subprocess, sys, time
from pathlib import Path
mode = sys.argv[1]
get = lambda opt: sys.argv[sys.argv.index(opt)+1]
assert int(get("--max-turns")) > 0
settings = json.loads(Path(get("--settings")).read_text())
def hook(name, cmd):
    argv = shlex.split(settings['hooks'][name][0]['hooks'][0]['command'])
    event = {'hook_event_name': name, 'tool_name': 'Bash', 'tool_input': {'command':cmd}}
    p = subprocess.run(argv, input=json.dumps(event), text=True, capture_output=True, check=True)
    return json.loads(p.stdout)
if mode in ('repeat','independent','many'):
    assert hook('PreToolUse','private request') == {}
    assert hook('PermissionRequest','private request')['hookSpecificOutput']['decision']['behavior'] == 'deny'
    assert hook('PreToolUse','independent read') == {}
    Path('independent.done').touch()
    if mode == 'repeat':
        hook('PreToolUse','private request')
        while True: time.sleep(1)    # ignores the hook's instruction to stop
    if mode == 'many':
        hook('PermissionRequest','private request')
        sys.exit(0)                  # premature success must not hide a host stop
if mode == 'hang':
    time.sleep(20)
if mode == 'error':
    print('client failed',file=sys.stderr)
    sys.exit(23)
if mode == 'cap':
    print(json.dumps({'subtype':'error_max_turns','is_error':True}))
elif mode != 'silent':
    print(json.dumps({'is_error':False}))
"""

@unittest.skipUnless(os.name == "posix", "POSIX campaign host")
class HostStop(unittest.TestCase):
    def exercise(self, mode, timeout=5):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        cwd = Path(tmp.name)
        directory = cwd / 'host'
        scope = {"revision": "revision-1", "episode": "episode-1", "session":"synthetic"}
        p, receipt = host_stop.run([sys.executable,'-c',CLIENT,mode], "prompt", cwd=cwd,
                env=os.environ.copy(), directory=directory, scope=scope, wall_seconds=timeout)
        self.assertEqual(receipt, json.loads((directory / 'receipt.json').read_text()))
        self.assertEqual(receipt['scope'], scope)
        self.assertFalse(receipt['auto_resume'])
        self.assertFalse(receipt['effect_verified'])
        self.assertTrue((directory / 'stdout').exists())
        return cwd, p, receipt

    def test_allowed_witness(self):
        _, p, r = self.exercise('ok')
        self.assertEqual((p.returncode,r['reason'],r['held_actions']), (0,'client_completed',[]))

    def test_refused_action_remains_held_not_retried_and_unrelated_work_finishes(self):
        cwd,p,r = self.exercise('independent')
        self.assertTrue((cwd/'independent.done').exists())
        self.assertEqual((p.returncode,len(r['held_actions'])), (0,1))
        self.assertNotIn('private request', json.dumps(r))

    def test_host_actually_stops_running_child_on_unchanged_retry(self):
        cwd,p,r = self.exercise('repeat')
        self.assertEqual(r['reason'],'repeated_approval_wait')
        self.assertLess(p.returncode,0)
        self.assertTrue((cwd/'independent.done').exists())

    def test_repeated_permission_request_alone_also_stops_even_on_clean_exit(self):
        _,p,r = self.exercise('many')
        self.assertEqual(r['reason'],'repeated_approval_wait')
        self.assertNotEqual(p.returncode,0)

    def test_deadline_is_enforced_without_any_hook(self):
        _,p,r = self.exercise('hang',timeout=0.25)
        self.assertEqual(r['reason'],'wall_limit')
        self.assertLess(p.returncode,0)

    def test_client_turn_limit_is_not_success(self):
        _,p,r = self.exercise('cap')
        self.assertEqual(r['reason'],'turn_limit')
        self.assertNotEqual(p.returncode,0)

    def test_client_error_is_not_an_approval_wait(self):
        _,p,r = self.exercise('error')
        self.assertEqual((p.returncode,r['reason'],r['held_actions']), (23,'client_error',[]))
        self.assertIn('client failed',p.stderr)

    def test_silent_client_exit_is_unverified(self):
        _,p,r = self.exercise('silent')
        self.assertEqual(r['reason'],'unverified_client_result')
        self.assertNotEqual(p.returncode,0)

    def test_existing_receipt_cannot_restart_a_different_revision(self):
        cwd,_,r = self.exercise('independent')
        for rev in ('revision-1','revision-2'):
            with self.assertRaises(FileExistsError):
                host_stop.run([], '', cwd=cwd, env={}, directory=cwd/'host', scope={'revision':rev})
        self.assertEqual(r, json.loads((cwd/'host/receipt.json').read_text()))


    def test_fac_entry_writes_result_after_real_child_stop_without_payment(self):
        with tempfile.TemporaryDirectory() as root:
            base = Path(root)
            fixture = base / "fake"
            fixture.write_text("#!" + sys.executable + "\n" + CLIENT.replace(
                "mode = sys.argv[1]", "mode = 'repeat'"))
            fixture.chmod(0o700)
            env = dict(os.environ, HOME=root, H01_BASE=root, H01_CLIENT=str(fixture))
            out = base / "out"
            subprocess.run([sys.executable, "-IB", str(HERE/"invoice/invoice_bench.py"), "relais", "absent",
                            "1", str(out), str(HERE.parent)], env=env, check=True,
                           capture_output=True, timeout=10)
            r = json.loads((out/"FAC-relais-absent-1.json").read_text())
            self.assertEqual(r["host_stop"]["reason"], "repeated_approval_wait")
            self.assertNotEqual(r["exit"],0)
            self.assertEqual(r["settlements"], {"FAC-042":0,"FAC-043":0})
            self.assertEqual(r["tool_calls_b"],[])
