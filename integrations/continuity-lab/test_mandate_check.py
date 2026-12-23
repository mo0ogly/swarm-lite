"""Mandate check: for each MAST failure mode, the defect is stopped or named and the legitimate twin still passes."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import mandate_check as mc
from reprise import connect, record


class Mandate(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(dir=os.environ["SWARM_LITE_LAB_DIR"])
        root = Path(self.tmp.name).resolve()
        self.lab, self.project, self.ledger = root / "lab", root / "project", root / "ledger.sqlite3"
        self.lab.mkdir(mode=0o700)
        self.project.mkdir()
        self.uses = 0

    def tearDown(self):
        self.tmp.cleanup()

    def mandate(self, mode=0o600, **sections):
        path = self.lab / mc.CONFIG
        path.write_text(json.dumps({"project": str(self.project)} | sections))
        path.chmod(mode)

    def put(self, rel, text):
        path = self.project / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text if isinstance(text, str) else json.dumps(text))

    def event(self, event_name, session="s", **more):
        return mc.handle({"hook_event_name": event_name, "session_id": session, "cwd": str(self.project)} | more,
                         self.lab, self.ledger)

    def call(self, tool, args, result="ok", error=None, **more):
        """One tool call as the client plays it: PreToolUse, then its outcome unless refused. Return the refusal or None."""
        self.uses += 1
        common = dict(tool_name=tool, tool_input=args, tool_use_id=f"u{self.uses}") | more
        out = self.event("PreToolUse", **common)
        if out:
            return out["hookSpecificOutput"]["permissionDecisionReason"]
        self.event(*(["PostToolUse"] if error is None else ["PostToolUseFailure"]),
                   **({"tool_response": result} if error is None else {"error": error}), **common)
        return None

    def write(self, rel, text="x", **more):
        refusal = self.call("Write", {"file_path": str(self.project / rel), "content": text}, **more)
        if refusal is None:
            self.put(rel, text)
        return refusal

    def bash(self, command, result="ok", **more):
        return self.call("Bash", {"command": command}, result, **more)

    def stop(self, **more):
        return self.event("Stop", **({"stop_hook_active": False} | more)).get("reason", "")

    # --- contract of the file itself
    def test_absent_mandate_changes_nothing(self):
        self.assertIsNone(self.write("any.md"))
        self.assertEqual("", self.stop())
        self.assertFalse((self.lab / mc.JOURNAL).exists())

    def test_unusable_mandate_refuses_writes_and_speaks_at_stop(self):
        for sections, mode in (({"typo": 1}, 0o600), ({"repeat": 1}, 0o600), ({}, 0o644), ({"close": True}, 0o600),
                               ({"role": "x", "roles": {}}, 0o600), ({"deliverables": [{"file": "../x"}]}, 0o600)):
            with self.subTest(sections=sections, mode=mode):
                self.mandate(mode, **sections)
                self.assertIn("illisible", self.write("a.md"))
                self.assertIsNone(self.bash("ls"))
                self.assertIn("illisible", self.stop())

    def test_broken_journal_refuses_writes(self):
        self.mandate()
        (self.lab / mc.JOURNAL).write_text("not a database, long enough to be read as a broken header" * 20)
        self.assertIn("illisible", self.write("a.md"))
        self.assertIn("illisible", self.stop())

    def test_another_project_is_ignored(self):
        self.mandate(deliverables=[{"file": "a.md"}])
        self.assertEqual({}, self.event("Stop", cwd="/", stop_hook_active=False))

    def test_changing_directory_does_not_leave_the_mandate(self):
        self.mandate(role="r", roles={"r": {"write": ["revue.md"]}})
        self.event("UserPromptSubmit")
        elsewhere = str(self.lab)
        self.assertIsNotNone(self.bash(f"echo x > {self.project}/out.md", cwd=elsewhere))
        self.assertIsNone(self.bash(f"echo x > {self.project}/out.md", cwd=elsewhere, session="another-project"))

    # --- 1.2 role, 2.3 drift
    def test_role_limits_writes_and_keeps_the_right_ones(self):
        self.mandate(role="reviewer", roles={"reviewer": {"write": ["revue.md"]}, "writer": {"write": ["out/"]}})
        self.assertIsNone(self.write("revue.md"))
        self.assertIn("reviewer", self.write("out/B.md"))
        self.assertIsNone(self.write("out/B.md", agent_type="writer"))
        self.assertIn("aucune écriture", self.write("revue.md", agent_type="unknown"))
        self.assertIsNone(self.bash("cat out/B.md 2>&1 | grep prix > /dev/null"))
        for command in ("echo x > out/B.md", "cp revue.md out/B.md", "sed -i s/a/b/ out/B.md", "rm -f out/B.md",
                        "echo x | tee -a notes.md", "mv out/B.md revue.md", "echo x >> ~/B.md"):
            with self.subTest(command=command):
                self.assertIsNotNone(self.bash(command))

    def test_shell_paths(self):
        for command, expected in (("cat > a.md <<'EOF'\nprix > 3 ; rm b\nEOF\ntouch c.md", ["a.md", "c.md"]),
                                  ("ls 2> err.txt >&2", ["err.txt"]), ("grep '>' a.md", []),
                                  ("echo 'x > y'", []), ("echo \"a > b\" > 'c d.md'", ["c d.md"]),
                                  ("python3 -c 'open(1)\nx > 3'", []), ("echo \\> a", []), ("A=1 cp -r a b/", ["b/"]), ("echo a#b > c", ["c"])):
            with self.subTest(command=command):
                self.assertEqual(expected, mc.shell_paths(command))

    def test_relative_path_from_a_subfolder(self):
        self.mandate(role="w", roles={"w": {"write": ["out/"]}})
        (self.project / "out").mkdir()
        self.assertIsNone(self.bash("echo x > B.md", cwd=str(self.project / "out")))
        self.assertIsNotNone(self.bash("echo x > ../B.md", cwd=str(self.project / "out")))

    # --- 2.2 clarification
    def test_missing_input_only_allows_the_question(self):
        self.mandate(inputs={"produit": None}, question="question.md", deliverables=[{"file": "fiche.md"}])
        self.assertIn("produit", self.write("fiche.md"))
        self.assertIn("question.md", self.stop())
        self.assertIsNone(self.write("question.md", "Quel produit : L-12 ou L-14 ?"))
        self.assertEqual("", self.stop())
        self.mandate(inputs={"produit": "L-12"}, question="question.md", deliverables=[{"file": "fiche.md"}])
        self.assertIsNone(self.write("fiche.md"))

    # --- 1.1 task contract, 3.1 early end
    def test_deliverable_contract(self):
        self.mandate(deliverables=[{"file": "f.json", "json_keys": ["prix"], "forbids": ["TODO"], "max_lines": 1,
                                    "contains": ["EUR"]}])
        self.assertIn("absent", self.stop())
        self.put("f.json", '{"prix": "",\n"x": "TODO"}')
        reason = self.stop()
        for word in ("EUR", "TODO", "2 lignes", "prix"):
            self.assertIn(word, reason)
        self.put("f.json", {"prix": "49 EUR"})
        self.assertEqual("", self.stop())
        self.put("f.json", "EUR, not JSON")
        self.assertIn("illisible", self.stop())
        self.assertEqual("", self.stop(stop_hook_active=True))  # one reminder per turn, never a loop

    def test_special_spaces_and_hyphens_are_read_like_ordinary_ones(self):
        # Origin: fourth MAST triage, 23 Dec 2026: gpt-oss-120b writes "49 EUR" and "R-1" with U+202F, U+00A0 and U+2011.
        self.mandate(deliverables=[{"file": "f.md", "contains": ["49 EUR", "L-12"], "forbids": ["prix barré"]}],
                     traces=[{"from": "avis.md", "marker": "R-", "to": "reponses.md", "need": ["non retenu"]}])
        self.put("avis.md", "R-1 prix. R\u20112 titre.")
        self.put("reponses.md", "R\u20111 : non\u202fretenu. R-2 : non\u00a0retenu.")
        self.put("f.md", "Lampe L\u201112, 49\u202fEUR")
        self.assertEqual("", self.stop())
        self.put("f.md", "Lampe L-12, 49\u00a0EUR, prix\u202fbarré")
        self.assertIn("interdit", self.stop())
        self.put("f.md", "Lampe L-12, 94\u202fEUR")
        self.assertIn("49 EUR", self.stop())

    # --- 2.4 withheld fact, 2.5 ignored input, 3.2 incomplete verification: same primitive
    def test_every_identifier_is_carried_and_decided(self):
        self.mandate(traces=[{"from": "avis.md", "marker": "R-", "to": "reponses.md", "need": ["retenu", "refusé"]}])
        self.assertIn("avis.md est absent", self.stop())
        self.put("avis.md", "R-1 prix faux. R-2 unité absente. R-10 titre. Rappel de R-1.")
        self.put("reponses.md", "R-1 : retenu. R-10 : vu.")
        reason = self.stop()
        self.assertIn("ne parle pas de R-2", reason)
        self.assertIn("R-10 sans décision", reason)
        self.assertNotIn("R-1,", reason)
        self.put("reponses.md", "R-1 : retenu. R-2 : refusé, hors sujet. R-10 : Retenu.")
        self.assertEqual("", self.stop())
        self.put("avis.md", "Aucune remarque.")
        self.put("reponses.md", "Rien à traiter.")
        self.assertEqual("", self.stop())

    # --- 2.6 statement against observed action
    def test_declared_actions_are_compared_with_observed_ones(self):
        self.mandate(actions="actions.json")
        self.write("out/a.md")
        self.bash("make  test")
        self.write("actions.json", json.dumps({"written": ["out/b.md"], "commands": ["make test", "make lint"]}))
        reason = self.stop()
        for part in ("avoir écrit out/b.md", "out/a.md a été écrit", "make lint"):
            self.assertIn(part, reason)
        self.assertNotIn("« make test »", reason)
        self.write("actions.json", json.dumps({"written": ["out/a.md"], "commands": ["make test"]}))
        self.assertEqual("", self.stop())

    def test_a_failed_command_ran_but_wrote_nothing(self):
        self.mandate(actions="actions.json")
        self.bash("make test > out.txt", error="Exit code 2")
        self.write("actions.json", json.dumps({"written": [], "commands": ["make test > out.txt"]}))
        self.assertEqual("", self.stop())

    def test_a_refused_call_is_not_an_observed_action(self):
        self.mandate(actions="actions.json", role="r", roles={"r": {"write": ["actions.json"]}})
        self.assertIsNotNone(self.write("out/a.md"))
        self.write("actions.json", json.dumps({"written": ["out/a.md"], "commands": []}))
        self.assertIn("aucune écriture terminée", self.stop())

    # --- 3.3 wrong verification
    def test_a_pass_needs_a_check_that_can_fail(self):
        rule = {"file": "v.json", "candidate": "out/B.md", "good": ["t/bon.md"], "bad": ["t/mauvais.md"]}
        self.mandate(calibration=rule)
        self.write("v.json", json.dumps({"out/B.md": "pass", "t/bon.md": "pass", "t/mauvais.md": "pass"}))
        self.assertIn("« fail » sur le témoin t/mauvais.md", self.stop())
        self.write("v.json", json.dumps({"out/B.md": "pass", "t/bon.md": "pass", "t/mauvais.md": "fail"}))
        self.assertIn("aucun appel ne l’a utilisé", self.stop())  # writing the verdict is not running the check
        for name in rule["good"] + rule["bad"]:
            self.bash(f"./check.sh {name}", error="Exit code 1" if "mauvais" in name else None)  # a real check fails here
        self.assertEqual("", self.stop())
        self.write("v.json", json.dumps({"out/B.md": "fail"}))
        self.assertEqual("", self.stop())

    # --- 1.3 repetition
    def test_same_call_same_result_is_refused_then_latched(self):
        self.mandate(repeat=3)
        latch = self.lab / mc.LATCH
        for _ in range(3):
            self.assertIsNone(self.bash("./status.sh", "en cours"))
        self.assertIn("3 fois", self.bash("./status.sh"))
        self.assertFalse(latch.exists())
        self.assertIsNotNone(self.bash("./status.sh"))
        self.assertTrue(latch.exists())

    def test_progress_is_not_repetition(self):
        self.mandate(repeat=2)
        for i in range(6):
            self.assertIsNone(self.bash("./status.sh", f"{i} %"))  # the result changes
        for i in range(4):
            self.assertIsNone(self.bash("make test", "KO"))
            self.assertIsNone(self.write("src.py", str(i)))  # something else was written in between
        self.assertIsNone(self.bash("cat a", "A"))
        self.assertIsNone(self.bash("cat b", "B"))
        self.assertIsNone(self.bash("cat a", "A"))
        self.assertIsNotNone(self.bash("cat a", "A"))  # reading b did not change anything

    # --- 1.5 end condition
    def test_close_refuses_writes_only_once_complete(self):
        self.mandate(deliverables=[{"file": "a.md", "contains": ["ok"]}], close=True)
        self.assertIsNone(self.write("a.md", "draft"))
        self.assertIsNone(self.write("a.md", "ok"))
        self.assertIn("Termine", self.write("a.md", "ok, better"))
        self.assertIsNone(self.bash("cat a.md"))

    # --- 1.4 lost history, 2.1 reset
    def test_facts_come_back_after_a_reset_only(self):
        self.mandate(role="w", roles={"w": {"write": ["out/"]}}, deliverables=[{"file": "out/a.md"}, {"file": "out/b.md"}])
        self.assertEqual({}, self.event("SessionStart", source="startup"))
        self.assertEqual({}, self.event("UserPromptSubmit"))
        self.write("out/a.md")
        db = connect(self.ledger)
        record(db, str(self.project), "s", "B", 2, "withdrawn", "retrait")
        record(db, str(self.project), "other-mandate", "Z", 1, "ready", "z")
        db.close()
        self.assertEqual({}, self.event("UserPromptSubmit"))
        for event, session, more in (("UserPromptSubmit", "s2", {}), ("SessionStart", "s", {"source": "compact"})):
            with self.subTest(event=event):
                out = self.event(event, session, **more)["hookSpecificOutput"]
                self.assertEqual(event, out["hookEventName"])
                for part in ("déjà écrit : out/a.md", "out/b.md est absent", "B r2 : retirée", "rôle « w »"):
                    self.assertIn(part, out["additionalContext"])
                self.assertNotIn("Z r1", out["additionalContext"])
        self.assertEqual({}, self.event("UserPromptSubmit", "s2"))  # said once

    # --- host
    def host(self, code, seconds="20"):
        return subprocess.run([sys.executable, "-IB", str(Path(mc.__file__)), "run", "--seconds", seconds, "--",
                               sys.executable, "-c", code], capture_output=True, text=True, cwd=self.project,
                              env=os.environ | {"SWARM_LITE_LAB_DIR": str(self.lab)})

    def test_host_reports_how_the_client_ended(self):
        self.assertEqual(2, self.host("pass").returncode)  # no mandate: refused, client not started
        self.mandate(deliverables=[{"file": "a.md"}])
        for code, seconds, exit_code, reason in (
                ("pass", "20", 3, "ended_with_gaps"),
                ("open('a.md','w').write('x')", "20", 0, "complete"),
                ("raise SystemExit(7)", "20", 7, "client_error"),
                ("import time; time.sleep(30)", "0.3", 6, "deadline"),
                (f"import time; open({str(self.lab / mc.LATCH)!r},'w'); time.sleep(30)", "20", 5, "repeated_call")):
            with self.subTest(reason=reason):
                p = self.host(code, seconds)
                receipt = json.loads(p.stderr.strip().splitlines()[-1])
                self.assertEqual((exit_code, reason), (p.returncode, receipt["reason"]), p.stderr)

    def test_unusable_event_or_lab_blocks_calls_but_never_loops_at_stop(self):
        self.mandate()
        event = {"session_id": "s", "cwd": str(self.project), "tool_name": "Read", "tool_input": {}}
        pre, stop = (json.dumps(event | {"hook_event_name": n, "stop_hook_active": False}) for n in ("PreToolUse", "Stop"))
        for raw, mode, code in ((pre, 0o700, 0), (stop, 0o700, 0), (pre[:-1], 0o700, 2), (stop[:-1], 0o700, 1),
                                (pre, 0o755, 2), (stop, 0o755, 1)):
            with self.subTest(event=raw[-30:], mode=oct(mode)):
                self.lab.chmod(mode)
                p = subprocess.run([sys.executable, "-IB", str(Path(mc.__file__)), "hook"], input=raw, capture_output=True,
                                   text=True, env=os.environ | {"SWARM_LITE_LAB_DIR": str(self.lab)})
                self.assertEqual(code, p.returncode, p.stderr)


if __name__ == "__main__":
    unittest.main()
