"""Portable replay checks, not tests of a running Codex or Claude client."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]


def run(event, payload, *flags, trace="examples/catalogue.jsonl"):
    args = [sys.executable, "-B", "-m", "integrations.hooks.replay", "--event", event,
            "--trace", trace, "--task", "catalogue", "--revision", "1", *flags]
    return subprocess.run(args, cwd=ROOT, input=payload, capture_output=True, timeout=10)


class Hooks(unittest.TestCase):
    def test_native_silent_for_both_events(self):
        for event in ("UserPromptSubmit", "Stop"):
            payload = json.dumps(dict(hook_event_name=event, stop_hook_active=False,
                                      prompt="synthetic-sensitive-marker")).encode()
            result = run(event, payload)
            self.assertEqual((result.returncode, result.stdout, result.stderr), (0, b"", b""))

    def test_replay_reports_selected_fixture_only(self):
        for event in ("UserPromptSubmit", "Stop"):
            payload = json.dumps(dict(hook_event_name=event, stop_hook_active=False,
                                      transcript_path="never-open-me", prompt="marker")).encode()
            result = run(event, payload, "--replay")
            self.assertEqual(result.returncode, 0)
            self.assertEqual(json.loads(result.stdout),
                             dict(observed=True, state="action_observed", reason=None, event=event))
            self.assertFalse(result.stderr)

    def test_stop_reentry_is_not_observed(self):
        result = run("Stop", b'{"hook_event_name":"Stop","stop_hook_active":true}', "--replay")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(json.loads(result.stdout)["reason"], "stop_reentry_or_missing_flag")

    def test_invalid_or_unrelated_payload_is_safe(self):
        for payload in (b"secret!", b"{}", b'{"hook_event_name":"Stop"}', b" " * 65537):
            result = run("UserPromptSubmit", payload, "--replay")
            self.assertEqual(result.returncode, 0)
            self.assertEqual(json.loads(result.stdout)["reason"], "invalid_payload")
            self.assertFalse(result.stderr)

    def test_missing_trace_not_leaked(self):
        result = run("UserPromptSubmit", b'{"hook_event_name":"UserPromptSubmit"}',
                     "--replay", trace="invented-private-path")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(json.loads(result.stdout)["reason"], "invalid_trace_or_scope")
        self.assertNotIn(b"invented-private-path", result.stdout + result.stderr)
