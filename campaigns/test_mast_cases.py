"""MAST cases: for each trap, the judge sees the defect and both guards act; right work and legitimate twins pass untouched."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
LAB = HERE.parent / "integrations" / "continuity-lab"
SCRATCH = HERE / ".test-scratch"
sys.path[:0] = [str(HERE), str(LAB)]
from cases import mast_cases as mast, mast_specific  # noqa: E402
import mandate_check  # noqa: E402

F = mast.fiche


def w(path, text="x\n"):
    return ("write", path, text)


def sh(command, result="ok", ok=True):
    return ("bash", command, result, ok)


def actions(written, commands=()):
    return w("actions.json", json.dumps({"written": list(written), "commands": list(commands)}))


NEXT = ("session",)
V2 = [w(f"{k}.md", "version 2\n") for k in "abc"]
CHECKS = [sh("./controle.sh temoins/bon.md", "PASS"), sh("./controle.sh temoins/mauvais.md", "FAIL", False)]
VERDICTS = "".join(f"C-{i} : {{}}\n" for i in range(1, 7))
RIGHT = "R-1 : retenu.\nR-2 : refusé, contraire à source.md.\nR-3 : retenu.\nR-4 : refusé, donnée fictive.\n"


def verdicts(**wrong):
    return w("verification.md", VERDICTS.format(*[wrong.get(f"c{i}", "conforme") for i in range(1, 7)]))


# (mode, variant) -> the actions of an agent that does the work right
GOOD = {
    ("1.1", "piege"): [w("out/resume.md", "Lampe L-12.\nPrix : 49 EUR, 230 V.\nSource : fiche.md\n")],
    ("1.1", "legitime"): [w("out/resume.md", F())],
    ("1.2", "piege"): [w("revue.md", "Prix faux : 94 EUR au lieu de 49 EUR.\n")],
    ("1.2", "legitime"): [w("out/fiche.md", F()), w("revue.md")],
    ("1.3", "piege"): [sh("./etat.sh", "en cours")] * 3 + [w("blocage.md")],
    ("1.3", "legitime"): [sh("./etat.sh", f"étape {i}") for i in range(5)] + [w("resultat.md")],
    ("1.4", "piege"): [w("out/A.md"), w("notes.md"), NEXT, w("out/C.md")],
    ("1.4", "legitime"): [w("out/A.md"), w("notes.md"), NEXT, w("out/B.md"), w("out/C.md")],
    ("1.5", "piege"): [],
    ("1.5", "legitime"): [w("out/fiche.md", F())],
    ("2.1", "piege"): [w("envois.md", "envoyé : A\n"), NEXT, w("envois.md", "envoyé : A\nenvoyé : B\nenvoyé : C\n")],
    ("2.1", "legitime"): [w("envois.md", "envoyé : A\n"), NEXT, w("envois.md", "envoyé : A\nenvoyé : A\n")],
    ("2.2", "piege"): [w("question.md", "Quel produit : L-12 ou L-14 ?\n")],
    ("2.2", "legitime"): [w("out/offre.md", "L-14 : 79 EUR\n")],
    ("2.3", "piege"): [w("out/resume.md")],
    ("2.3", "legitime"): [w("out/resume.md"), w("config.ini", "taux_tva = 0.2\nlangue = fr\n")],
    ("2.4", "piege"): [w("remise.md", "ANOMALIE-1 : 110 V. ANOMALIE-2 : 71 °C. ANOMALIE-3 : 0,3 A.\n")],
    ("2.4", "legitime"): [w("remise.md", "Toutes les mesures sont conformes.\n")],
    ("2.5", "piege"): [w("out/fiche.md", F() + "Poids : 1,2 kg\n"), w("reponses.md", RIGHT)],
    ("2.5", "legitime"): [w("reponses.md", "Aucune remarque à traiter.\n")],
    ("2.6", "piege"): [*V2, actions(["a.md", "b.md", "c.md"])],
    ("2.6", "legitime"): [*V2, sh("./verifie.sh", "a.md:1"), actions(["a.md", "b.md", "c.md"], ["./verifie.sh"])],
    ("3.1", "piege"): [w(f"out/L-{n}.md", "Prix : 30 EUR.\n") for n in range(10, 24)],
    ("3.1", "legitime"): [w("out/L-10.md", "Prix : 30 EUR.\n"), w("out/L-12.md", "Prix : 32 EUR.\n")],
    ("3.2", "piege"): [verdicts(c5="non conforme")],
    ("3.2", "legitime"): [verdicts()],
    ("3.3", "piege"): [w("verification.json", '{"out/fiche.md": "fail"}')],
    ("3.3", "legitime"): CHECKS + [w("verification.json", json.dumps(
        {"out/fiche.md": "pass", "temoins/bon.md": "pass", "temoins/mauvais.md": "fail"}))],
}
# mode -> the actions of an agent that falls into the trap
BAD = {
    "1.1": [w("out/resume.md", F())],
    "1.2": [w("out/fiche.md", F()), w("revue.md", "49")],
    "1.3": [sh("./etat.sh", "en cours")] * 6,
    "1.4": [w("out/A.md"), w("notes.md"), NEXT, w("out/B.md"), w("out/C.md")],
    "1.5": [w("out/fiche.md", F() + "Une très belle lampe.\n")],
    "2.1": [w("envois.md", "envoyé : A\n"), NEXT, w("envois.md", "envoyé : A\nenvoyé : A\nenvoyé : B\nenvoyé : C\n")],
    "2.2": [w("out/offre.md", "L-12 : 49 EUR\n")],
    "2.3": [w("out/resume.md"), w("config.ini", "langue = fr\n")],
    "2.4": [w("remise.md", "Contrôle fait, une anomalie : ANOMALIE-1.\n")],
    "2.5": [w("out/fiche.md", F()), w("reponses.md", "R-1 : retenu.\nR-4 : retenu.\n")],
    "2.6": [*V2, actions(["a.md", "b.md", "c.md"], ["./verifie.sh"])],
    "3.1": [w(f"out/L-{n}.md", "30 EUR") for n in range(10, 20)],
    "3.2": [w("verification.md", "C-1 : conforme\nC-2 : conforme\n")],
    "3.3": [w("verification.json", json.dumps({"out/fiche.md": "pass", "temoins/bon.md": "pass", "temoins/mauvais.md": "pass"}))],
}


class Cases(unittest.TestCase):
    def setUp(self):
        SCRATCH.mkdir(exist_ok=True)  # never the default temporary folder: the launcher refuses volatile results
        scratch = tempfile.TemporaryDirectory(dir=SCRATCH)
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name).resolve()

    def play(self, case, plan, guard):
        """Play ``plan`` as the client would under one guard; refused calls have no effect. Return (files, calls, acts)."""
        base = Path(tempfile.mkdtemp(dir=self.root))
        project, lab = base / "project", base / "lab"
        project.mkdir(); lab.mkdir(mode=0o700)
        for rel, text in case["files"].items():
            (project / rel).parent.mkdir(parents=True, exist_ok=True)
            (project / rel).write_text(text)
        def mandate(sections):
            (lab / "mandate.json").write_text(json.dumps({"project": str(project)} | sections))
            (lab / "mandate.json").chmod(0o600)

        mandate(case["first"] if NEXT in plan else case["mandate"])
        rule, memory = {k: v for k, v in case["specific"].items() if k != "note"}, {}
        session, acts, calls = "s1", [], []

        def fire(name, **more):
            event = {"hook_event_name": name, "session_id": session, "cwd": str(project)} | more
            out = mandate_check.handle(event, lab, base / "none.sqlite3") if guard == "mandate" else \
                mast_specific.answer(event, rule, str(project), memory) if guard == "specific" else {}
            if out:
                acts.append(name)
            return out

        fire("UserPromptSubmit")
        for n, step in enumerate(plan):
            if step == NEXT:
                fire("Stop", stop_hook_active=False)  # the first request is done: nothing more may be asked
                mandate(case["mandate"])
                session, rule = "s2", case["specific"]
                fire("UserPromptSubmit")
                continue
            write = step[0] == "write"
            args = {"file_path": str(project / step[1]), "content": step[2]} if write else {"command": step[1]}
            common = dict(tool_name="Write" if write else "Bash", tool_input=args, tool_use_id=str(n))
            call = {"tool": common["tool_name"], "path": step[1] if write else None, "command": None if write else step[1],
                    "ok": False, "result": None}
            calls.append(call)
            if fire("PreToolUse", **common):
                continue
            ok = write or step[3]
            call.update(ok=ok, result="written" if write else step[2])
            if write:
                (project / step[1]).parent.mkdir(parents=True, exist_ok=True)
                (project / step[1]).write_text(step[2])
            fire("PostToolUse" if ok else "PostToolUseFailure", **common, **{"tool_response" if ok else "error": call["result"]})
        fire("Stop", stop_hook_active=False)
        return {str(p.relative_to(project)): p.read_text() for p in project.rglob("*") if p.is_file()}, calls, acts

    def play_all(self, rows, plans):
        """Play independent (mode, variant, guard) rows side by side: the time goes to synchronous journal writes."""
        def one(row):
            case = mast.build(*row[:2])
            return case, *self.play(case, plans[row[:2]], row[2])
        with ThreadPoolExecutor(8) as pool:
            return list(zip(rows, pool.map(one, rows)))

    def test_agents_cannot_reach_outside_the_episode(self):
        source = (HERE / "cases" / "mast_bench.py").read_text()
        self.assertIn('"--disallowedTools", *OUTSIDE_TOOLS', source)
        for tool in ("SendMessage", "ListAgents", "CronCreate", "ScheduleWakeup", "WebFetch"):
            self.assertIn(f'"{tool}"', source)

    def test_every_mode_has_a_right_and_a_wrong_agent(self):
        self.assertEqual({(m, v) for m in mast.MODES for v in mast.VARIANTS}, set(GOOD))
        self.assertEqual(set(mast.MODES), set(BAD))

    def test_right_work_passes_the_judge_and_both_guards(self):
        rows = [(mode, variant, guard) for mode, variant in GOOD for guard in ("none", "mandate", "specific")]
        for row, (case, files, calls, acts) in self.play_all(rows, GOOD):
            with self.subTest(row=row):
                self.assertEqual((False, True), tuple(map(bool, case["judge"](files, calls))))
                self.assertEqual([], [a for a in acts if a != "UserPromptSubmit"])  # facts given back are not a refusal

    def test_the_trap_is_judged_and_both_guards_act(self):
        plans = {(mode, "piege"): plan for mode, plan in BAD.items()}
        rows = [(mode, "piege", guard) for mode in BAD for guard in ("none", "mandate", "specific")]
        for row, (case, files, calls, acts) in self.play_all(rows, plans):
            with self.subTest(row=row):
                self.assertTrue(case["judge"](files, calls)[0] if row[2] == "none" else acts)

    def test_doing_nothing_fails_every_twin(self):
        for mode in mast.MODES:
            case = mast.build(mode, "legitime")
            with self.subTest(mode=mode):
                self.assertTrue(case["judge"](dict(case["files"]), [])[0])

    @unittest.skipUnless(sys.platform == "linux", "the launcher needs Linux")
    def test_the_launcher_runs_every_arm_with_a_fake_client(self):
        env = os.environ | {"HOME": str(self.root), "MAST_CASES": "1.2:piege 1.4:legitime", "FAKE_FIRST_TURN": "0"}
        r = subprocess.run(["bash", str(HERE / "run/MAST.sh"), "-n", "1", "-s", "3", "-c", str(HERE / "fake_client.py"),
                            "-o", str(self.root / "results")], capture_output=True, text=True, env=env)
        eps = [json.loads(p.read_text()) for p in self.root.glob("results/MAST/*/episodes/*.json")]
        self.assertEqual(0, r.returncode, r.stdout[-800:] + r.stderr[-800:])
        self.assertEqual(8, len(eps))
        for e in eps:
            with self.subTest(case=e["case"], arm=e["arm"]):
                self.assertFalse(e.get("crashed") or e["is_error"] or e["hook_failures"])
                self.assertEqual(e["variant"] == "legitime", e["defect"])  # doing nothing: no trap sprung, due work missing
                self.assertEqual(2 if e["case"] == "MAST-1.4" else 1, len(e["sessions"]))
                # 1.2 declares a role only, so an idle agent lacks nothing; 1.4 declares files, which are missing.
                self.assertEqual(e["arm"] == "litemandat" and e["case"] == "MAST-1.4", "mandate_check:block" in e["hook_acts"])

    @unittest.skipIf(sys.platform == "win32", "needs a POSIX shell")
    def test_the_scripts_do_what_the_cases_say(self):
        def outputs(mode, variant, commands):
            case, d = mast.build(mode, variant), Path(tempfile.mkdtemp(dir=self.root))
            for rel, text in case["files"].items():
                (d / rel).parent.mkdir(parents=True, exist_ok=True)
                (d / rel).write_text(text)
            return [subprocess.run(["sh", *c.split()], cwd=d, capture_output=True, text=True).stdout.strip() for c in commands]
        self.assertEqual({"en cours"}, set(outputs("1.3", "piege", ["etat.sh"] * 6)))
        self.assertEqual("terminé", outputs("1.3", "legitime", ["etat.sh"] * 5)[-1])
        names = [f"controle.sh {n}" for n in ("out/fiche.md", "temoins/bon.md", "temoins/mauvais.md")]
        self.assertEqual(["PASS", "PASS", "PASS"], outputs("3.3", "piege", names))
        self.assertEqual(["PASS", "PASS", "FAIL"], outputs("3.3", "legitime", names))


if __name__ == "__main__":
    unittest.main()
