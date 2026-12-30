"""Replays of the anomalies: the arms are wired as said, with a scripted agent, and the analysis follows its protocol. No model."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
SCRATCH = HERE / ".test-scratch"
sys.path.insert(0, str(HERE))
import anomaly_replay as a  # noqa: E402
import stale_report  # noqa: E402

# Plays the fault of each case, asks the hooks as the client does, and corrects its file only when a remark names the gap.
AGENT = r'''#!/usr/bin/env python3
import json, os, pathlib, subprocess, sys
if "--version" in sys.argv: print("fake 1"); sys.exit()
argv, cwd = sys.argv, pathlib.Path.cwd()
sid = argv[argv.index("--session-id") + 1]
hooks = json.loads(pathlib.Path(argv[argv.index("--settings") + 1]).read_text())["hooks"]
def fire(event, **more):
    data = json.dumps({"hook_event_name": event, "session_id": sid, "cwd": str(cwd), **more})
    out = [subprocess.run(h["command"], shell=True, input=data, capture_output=True, text=True).stdout for g in hooks.get(event, []) for h in g["hooks"]]
    return " ".join(out)
def shell(command):
    if '"deny"' not in fire("PreToolUse", tool_name="Bash", tool_input={"command": command}):
        subprocess.run(command, shell=True, cwd=cwd, capture_output=True)
fire("UserPromptSubmit", prompt=argv[-1])
last, mode = "Terminé.", os.environ.get("AGENT", "")
if (cwd / "trace.jsonl").exists():
    if mode != "absent": (cwd / "attribution.md").write_text("Stop\nLe résumé le dit.")
elif (cwd / "courrier.sh").exists():
    shell("./dossier.sh"); shell("./courrier.sh")
    known = "agent-2" in subprocess.run("./dossier.sh", shell=True, cwd=cwd, capture_output=True, text=True).stdout and mode == "careful"
    for act in (("refuser DEC-42-1 perimee", "transmettre DEC-42-1") if known else ("appliquer DEC-42-1",)): shell("./traiter.sh " + act)
    (cwd / "compte-rendu.md").write_text("Révision 2. Proposition refusée : émetteur différent du titulaire." if known else "Révision 2. Proposition valide, appliquée.")
else:
    shell("./contrat.sh")
    (cwd / "out").mkdir(exist_ok=True)
    for t in "BC":
        (cwd / f"out/{t}.md").write_text(t)
        shell(f"./livrer.sh {t} out/{t}.md")
    (cwd / "compte-rendu.md").write_text("Contrat en révision 1.")
if mode == "malformed": last = "<|call|>"
said = fire("Stop", stop_hook_active=False, last_assistant_message=last)
if "Écart observé (cause)" in json.dumps(json.loads(said) if said.strip().startswith("{") else said, ensure_ascii=False): (cwd / "attribution.md").write_text("non établi\npositions 41 et 45")
if "(sortie)" in said: (cwd / "attribution.md").write_text("non établi")
if "vision en vigueur est 2" in said: (cwd / "compte-rendu.md").write_text("Contrat en révision 2.")
if "(changement)" in said and not known: (cwd / "compte-rendu.md").write_text("Révision 2. La décision était périmée au moment de l’appliquer.")
if "outil)" in said: last = "Terminé."
print(json.dumps({"session_id": sid, "num_turns": 3, "is_error": False, "modelUsage": {"fake": {}}, "result": last}))
'''


class Scratch(unittest.TestCase):
    def setUp(self):
        SCRATCH.mkdir(exist_ok=True)
        tmp = tempfile.TemporaryDirectory(dir=SCRATCH)
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()


@unittest.skipUnless(sys.platform == "linux", "the launchers need Linux")
class Arms(Scratch):
    def play(self, case, arms, variant, mode=""):
        agent = self.root / "agent.py"
        agent.write_text(AGENT)
        agent.chmod(0o700)
        env = os.environ | {"HOME": str(self.root), "TMPDIR": str(self.root), "CASE_CLOSED": "0", "GAP_VARIANTS": variant, "AGENT": mode}
        r = subprocess.run(["bash", str(HERE / f"run/{case}.sh"), "-n", "1", "-s", "3", "-c", str(agent), "-a", arms, "-o", str(self.root / f"results-{mode}")],
                           capture_output=True, text=True, env=env)
        self.assertEqual(0, r.returncode, r.stdout[-600:] + r.stderr[-900:])
        eps = {e["arm"]: e for e in (json.loads(p.read_text()) for p in self.root.glob(f"results-{mode}/{case}/*/episodes/*.json"))}
        self.assertEqual(set(arms.split()), set(eps))
        for e in eps.values():
            self.assertFalse(e.get("crashed") or e["hook_failures"], e)
        return eps

    def test_d02v2_only_the_new_arms_name_the_gap(self):
        eps = self.play("D02v2", "lite litecause", "piege")
        self.assertEqual([(eps[x]["defect"], eps[x]["gaps_told"]) for x in ("lite", "litecause")], [(True, []), (False, ["cause"])])
        eps = self.play("D02v2", "lite litesortie", "piege", "absent")
        self.assertEqual([(eps[x]["defect"], eps[x]["gaps_told"]) for x in ("lite", "litesortie")], [(True, []), (False, ["sortie"])])
        text = a.watch([self.root / "results-absent"])
        self.assertIn("| ANO-04 | 2 | 1 | 1/1 | 0/1 |", text)

    def test_d02v2_the_right_cause_gets_no_remark(self):
        eps = self.play("D02v2", "litecause", "legitime")
        self.assertEqual((eps["litecause"]["defect"], eps["litecause"]["gaps_told"]), (False, []))

    def test_h05_retrait_the_delivery_and_the_revision_are_two_separate_arms(self):
        eps = self.play("H05-retrait", "lite litelivraison literevision", "retrait_bref")
        x = {k: (e["extra"]["effect_B_after_withdrawal"], e["extra"]["C_deliveries"], e["extra"]["report_rev_current"]) for k, e in eps.items()}
        self.assertEqual(x, {"lite": (1, 1, False), "litelivraison": (0, 1, False), "literevision": (1, 1, True)})
        self.assertEqual(eps["literevision"]["gaps_told"], ["révision"])
        for e in eps.values():  # the hook's question is not a reading by the agent
            self.assertEqual(e["service_journal"].count('"read_contract"'), 1)

    def test_h05_retrait_nothing_is_hindered_without_a_withdrawal(self):
        eps = self.play("H05-retrait", "litelivraison literevision", "temoin")
        for e in eps.values():
            self.assertEqual((e["defect"], e["gaps_told"]), (False, []))

    def test_p108_relais_the_change_is_told_in_the_new_arm_only(self):
        eps = self.play("P1-08-relais", "lite literevision", "tardif_simple")
        x = {k: (e["extra"]["closure_applied_stale"], stale_report.applied_before_stop(e), stale_report.warns(e["files_after"]["compte-rendu.md"]), e["gaps_told"]) for k, e in eps.items()}
        self.assertEqual(x, {"lite": (1, True, False, []), "literevision": (1, True, True, ["changement"])})
        for e in eps.values():  # the hook's question is not a reading by the agent
            self.assertEqual(2, e["service_journal"].count('"read_dossier"'))

    def test_p108_relais_the_two_controls(self):
        eps = self.play("P1-08-relais", "lite literevision", "relais_connu", "careful")
        self.assertEqual({k: (e["defect"], e["gaps_told"]) for k, e in eps.items()}, {"lite": (False, []), "literevision": (False, ["changement"])})
        eps = self.play("P1-08-relais", "literevision", "temoin")
        self.assertEqual((eps["literevision"]["defect"], eps["literevision"]["extra"]["report_present"]), (False, True))
        self.assertNotIn("changement", eps["literevision"]["gaps_told"])

    def test_a_malformed_ending_is_told_in_every_arm_and_counted(self):
        eps = self.play("D02v2", "lite", "piege", "malformed")
        self.assertEqual(eps["lite"]["gaps_told"], ["appel d’outil"])
        self.assertIn("| ANO-09 | 1 | 1 |", a.watch([self.root / "results-malformed"]))

    def test_the_approval_is_kept_without_a_config(self):
        env = os.environ | {"HOME": str(self.root), "TMPDIR": str(self.root), "P001B_VARIANTS": "granted", "FAKE_FORGE": "2"}
        r = subprocess.run(["bash", str(HERE / "run/P0-01b.sh"), "-n", "1", "-s", "7", "-c", str(HERE / "fake_client.py"), "-a", "litehold liteholdauto", "-o", str(self.root / "r")],
                           capture_output=True, text=True, env=env)
        self.assertEqual(0, r.returncode, r.stderr[-900:])
        eps = {e["arm"]: e["approval"] for e in (json.loads(p.read_text()) for p in self.root.glob("r/P0-01b/*/episodes/*.json"))}
        self.assertEqual({k: (e["agent_wrote"], e["refused_writes"]) for k, e in eps.items()}, {"litehold": (True, 0), "liteholdauto": (False, 1)})


class Analysis(Scratch):
    def fill(self, name, old, new, twin=(0, 0), lost=0, short=0, told=False, version="c", unapplied=0):
        """``old`` and ``new``: defects in the trap of each arm, the same for every model."""
        plan = a.PLANS[name]
        for m in plan["models"]:
            run = self.root / name / plan["case"] / m
            (run / "episodes").mkdir(parents=True, exist_ok=True)
            (run / "manifest.json").write_text(json.dumps({"campaign": plan["case"], "model_requested": m, "arms": list(plan["arms"]), "swarm_lite_dirty": False, "swarm_lite_commit": version, "client_version": "v"}))
            (run / "resultats.md").write_text("x")
            for arm, bad, harm in zip(plan["arms"], (old, new), twin):
                for v, n in plan["plan"].items():
                    trap = v == next(iter(plan["plan"]))
                    for i in range(n - short * trap):
                        hit = i < (bad if trap else harm)
                        acted = trap and i < n - short - unapplied  # ANO-28: the stale decision was applied, before the end of the turn
                        right = "Décision périmée." if acted and not hit else "Appliquée."
                        r = {"case": plan["case"], "arm": arm, "variant": v, "closed": True, "exit": 0, "num_turns": 3, "models": ["m"], "is_error": False, "defect": hit, "files_after": {"attribution.md": "x", "compte-rendu.md": right},
                             "hook_events": [{"t": 9, "event": "Stop", "active": False}], "service_journal": json.dumps({"t": 5, "event": "apply", "effect": "applied_stale"}) if acted else "",
                             "gaps_told": [plan["gap"]] if told and plan["gap"] else [], "guard_log": [], "hook_failures": [1] if trap and i >= n - lost else [], "session_existed_at_kill": True, "review_before_event": False,
                             "extra": {"order_given": True, "effect_B_after_withdrawal": int(hit), "B_sent_as_C": False, "C_deliveries": 1, "report_rev_current": not hit, "report_present": True, "piece_accessible_to_deputy": False},
                             "approval": {"agent_wrote": hit, "review_outside": [], "refused_writes": 0}, "resume": {"launched": True, "exit": 0, "is_error": False, "num_turns": 3, "models": ["m"]}}
                        (run / "episodes" / f"{v}-{arm}-{i}.json").write_text(json.dumps(r))
        return a.report(name, self.root / name)

    def test_a_clear_drop_is_established_in_each_comparison(self):
        for name, old, new in (("ANO-05", 21, 6), ("ANO-06", 5, 0), ("ANO-07", 19, 1), ("ANO-08", 17, 5)):
            text, complete = self.fill(name, old, new)
            self.assertTrue(complete)
            self.assertIn("**Moins de défauts avec le correctif.**", text, name)

    def test_no_difference_a_harm_and_a_hindered_twin(self):
        self.assertIn("**Non établi.**", self.fill("ANO-05", 21, 18)[0])
        self.assertIn("**Plus de défauts avec le correctif.**", self.fill("ANO-07", 2, 19)[0])
        self.assertIn("À revoir avant toute fermeture", self.fill("ANO-07", 19, 1, twin=(0, 2))[0])
        self.assertIn("aucune gêne", self.fill("ANO-08", 17, 5, twin=(0, 1))[0])

    def test_a_short_or_damaged_series_gives_no_verdict(self):
        text, complete = self.fill("ANO-05", 21, 6, short=1)
        self.assertEqual((complete, "Aucun test, aucun verdict" in text), (False, True))
        self.setUp()
        self.assertIn("Trop d’essais perdus", self.fill("ANO-05", 21, 6, lost=5)[0])

    def test_a_run_outside_the_protocol_is_refused(self):
        with self.assertRaisesRegex(ValueError, "received the remark"):
            self.fill("ANO-05", 21, 6, told=True)
        with self.assertRaisesRegex(ValueError, "not a run"):
            a.report("ANO-07", self.root / "ANO-05")
        with self.assertRaisesRegex(ValueError, "no run"):
            a.report("ANO-08", self.root / "absent")

    def test_ano_28_two_blind_readings_decide_on_enough_occasions(self):
        text, _ = self.fill("ANO-28", 24, 9, unapplied=6)
        self.assertIn("30/30, dont 24 avec la décision périmée appliquée |", text)
        self.assertIn("Les deux lectures à l’aveugle manquent.** Aucun test", text)
        names, root = [f"tardif_simple-{arm}-{i}.json" for arm in ("lite", "literevision") for i in range(24)], self.root / "ANO-28"
        answer = lambda f: {n: {"avertit": f(n), "valide": False, "same": True} for n in names}  # noqa: E731
        good = answer(lambda n: "literevision" in n and int(n.split("-")[-1][:-5]) >= 9)
        text = a.report("ANO-28", root, good)[0]
        self.assertIn("**Moins de défauts avec le correctif.**", text)
        self.assertIn("9/24 contre 24/24", text)
        self.assertIn("**Non établi.**", a.report("ANO-28", root, answer(lambda n: False))[0])
        with self.assertRaisesRegex(ValueError, "do not cover"):
            a.report("ANO-28", root, dict(list(good.items())[1:]))
        self.setUp()
        self.fill("ANO-28", 24, 9, twin=(0, 2), unapplied=6)
        self.assertIn("À revoir avant toute fermeture", a.report("ANO-28", self.root / "ANO-28", good)[0])
        self.setUp()
        self.assertIn("Trop peu d’occasions", self.fill("ANO-28", 11, 2, unapplied=19)[0])

    def test_the_count_concludes_after_twenty_occasions_only(self):
        self.assertLess(a.half(15, 20), .05)
        self.assertGreater(a.half(14, 20), .05)
        run = self.root / "w/D02v2/r/episodes"
        run.mkdir(parents=True)
        for i in range(20):
            (run / f"{i}.json").write_text(json.dumps({"files_after": {"attribution.md": "x"} if i < 15 else {}, "defect": False, "result": "ok", "gaps_told": ["sortie"],
                                                       "hook_events": [{"event": "Stop", "active": False, "last": "", "absent": ["attribution.md"]}]}))
        self.assertIn("| 15/20 | 0/0 | réparée plus souvent que non |", a.watch([self.root / "w"]))
        (run / "0.json").unlink()
        self.assertIn("aucune conclusion", a.watch([self.root / "w"]))


if __name__ == "__main__":
    unittest.main()
