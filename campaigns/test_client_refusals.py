"""Checks of the Messages API stand-in used by probes/client_refusals.py (no client, no model, no network beyond 127.0.0.1).

The stand-in must answer with the Bash tool call until a tool result comes back (witness) or until its own limit
(denied situations), stream valid server-sent events, and record the tool results it receives.
"""
import json
import sys
import unittest
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "probes"))
import client_refusals as cr  # noqa: E402


def post(url, body):
    req = urllib.request.Request(url + "/v1/messages", data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=10) as r:
        return r.read().decode()


def events(raw):
    return [json.loads(l[6:]) for l in raw.splitlines() if l.startswith("data: ")]


class StandInTest(unittest.TestCase):
    def test_tool_call_then_text_after_a_result_for_the_witness(self):
        s = cr.StandIn(end_after_result=True)
        try:
            first = events(post(s.url, {"stream": True, "messages": [{"role": "user", "content": "go"}]}))
            self.assertEqual(first[1]["content_block"]["type"], "tool_use")
            self.assertEqual(json.loads(first[2]["delta"]["partial_json"])["command"], cr.COMMAND)
            self.assertEqual(first[4]["delta"]["stop_reason"], "tool_use")
            result = {"role": "user", "content": [{"type": "tool_result", "tool_use_id": "toolu_0001", "content": "ok"}]}
            second = events(post(s.url, {"stream": True, "messages": [result]}))
            self.assertEqual(second[1]["content_block"]["type"], "text")
            self.assertEqual(second[4]["delta"]["stop_reason"], "end_turn")
            self.assertEqual((s.requests, s.tool_results), (2, [{"is_error": False, "text": "ok"}]))
        finally:
            s.close()

    def test_denied_situation_keeps_asking_until_its_own_limit(self):
        s = cr.StandIn(end_after_result=False)
        refusal = {"role": "user", "content": [{"type": "tool_result", "tool_use_id": "t", "is_error": True,
                                                "content": [{"type": "text", "text": "This command requires approval"}]}]}
        try:
            kinds = [events(post(s.url, {"stream": True, "messages": [refusal]}))[1]["content_block"]["type"]
                     for _ in range(cr.STAND_IN_LIMIT + 1)]
            self.assertEqual(kinds[:-1], ["tool_use"] * cr.STAND_IN_LIMIT)
            self.assertEqual(kinds[-1], "text")
            self.assertTrue(all(r["is_error"] and r["text"] == "This command requires approval" for r in s.tool_results))
        finally:
            s.close()

    def test_non_streaming_request_gets_a_plain_message(self):
        s = cr.StandIn(end_after_result=False)
        try:
            msg = json.loads(post(s.url, {"messages": [{"role": "user", "content": "titre"}]}))
            self.assertEqual((msg["type"], msg["stop_reason"], msg["content"][0]["type"]), ("message", "end_turn", "text"))
        finally:
            s.close()

    def test_volatile_output_directory_is_refused(self):
        import subprocess
        p = subprocess.run([sys.executable, "-I", str(Path(cr.__file__)), "--out", "/tmp/probe"], capture_output=True, text=True)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("volatile", p.stderr)


if __name__ == "__main__":
    unittest.main()
