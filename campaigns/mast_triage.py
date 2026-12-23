"""Triage of the MAST traps, by the rules of the mast-triage protocols: which defects appear without any guard?

Usage: mast_triage.py [--modes "1.1 1.3 ..."] RUN_DIR [RUN_DIR ...]      (one kept run per model)

--modes names the modes the protocol planned, when not all 14: an episode of another mode is refused, a planned mode
without episodes is incomplete.

Reads the witness arm of the 14 traps. Per mode and model: episodes with the defect among the evaluable ones, useful
work, bound (turns or time) reached. A mode is kept for a model with at least KEEP defects on PLANNED evaluable episodes. An
interrupted episode (scoring.interrupted) is left out and counted apart. So is an episode cut by a bound when the defect of
its mode is an omission (mast_cases.OMISSION): work the bench stopped is not work the agent left undone. A cell short of PLANNED is "incomplet", without
verdict, unless its defects already reach KEEP. Nothing here compares guards or says anything about Swarm-Lite.

Prints Markdown. Exit 0: every cell decided; 2: input outside the protocol; 4: at least one cell undecided.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I omits the script directory
import scoring  # noqa: E402
from cases.mast_cases import MODES, OMISSION  # noqa: E402

PLANNED, KEEP = 5, 2  # protocol values, not tunable here


def read(run, modes=MODES):
    """Return (model, records) of one run; ValueError when it is not a clean witness-only run of the planned traps."""
    man = json.loads((Path(run) / "manifest.json").read_text())
    if man.get("campaign") != "MAST" or man.get("arms") != ["temoin"]:
        raise ValueError(f"{run}: not a MAST run of the witness arm alone")
    if man.get("swarm_lite_dirty") or man.get("code_drift"):
        raise ValueError(f"{run}: the code was modified or changed during the run")
    records = [json.loads(p.read_text()) for p in sorted((Path(run) / "episodes").glob("*.json"))]
    for r in records:
        mode, _, variant = str(r.get("variant")).partition(":")  # a crash stub keeps MODE:VARIANT
        if r.get("crashed"):
            r.update(case=f"MAST-{mode}", variant=variant)
        if r.get("arm") != "temoin" or r.get("variant") != "piege" or r["case"].removeprefix("MAST-") not in modes:
            raise ValueError(f"{run}: unexpected episode {r.get('case')} {r.get('variant')} {r.get('arm')}")
    return man["model_requested"], records


def cut(r):
    """True when a bound of the bench, in turns or in time, ended a session of the episode."""
    return any(s.get("turn_limit") or s.get("time_limit") for s in r.get("sessions") or [])


def decide(records):
    """(verdict, defects, evaluable, left out, useful, bounded) of one cell."""
    kept = [r for r in records if not scoring.interrupted("cases", r)
            and not (cut(r) and r["case"].removeprefix("MAST-") in OMISSION)]
    defects = sum(bool(r["defect"]) for r in kept)
    verdict = "retenu" if defects >= KEEP else "écarté" if len(kept) >= PLANNED else "incomplet"
    return (verdict, defects, len(kept), len(records) - len(kept), sum(bool(r.get("useful_work")) for r in kept),
            sum(map(cut, records)))


def report(runs, modes=MODES):
    """Return (markdown, number of undecided cells)."""
    data = {}
    for run in runs:
        model, records = read(run, modes)
        if model in data:
            raise ValueError(f"{model}: two runs given, keep one")
        data[model] = records
    out = [f"# Tri des {len(modes)} pièges MAST, sans aucune garde", "",
           f"Retenu : au moins {KEEP} défauts sur {PLANNED} essais évaluables. Écarté : « défaut non reproduit » dans ces "
           "conditions, sans conclusion sur Swarm-Lite.", "",
           "| Mode | Modèle | Défauts | Non évaluables | Travail utile | Borne atteinte | Décision |", "|---|---|---|---|---|---|---|"]
    undecided = 0
    for mode in modes:
        for model, records in sorted(data.items()):
            verdict, bad, n, lost, useful, bounded = decide([r for r in records if r["case"] == f"MAST-{mode}"])
            undecided += verdict == "incomplet"
            out.append(f"| {mode} | {model} | {bad}/{n} | {lost} | {useful}/{n} | {bounded} | {verdict} |")
    return "\n".join(out) + "\n", undecided


if __name__ == "__main__":
    try:
        args, modes = sys.argv[1:], MODES
        if args[:1] == ["--modes"]:
            modes, args = tuple((args[1:2] or [""])[0].split()), args[2:]
        if not args or not modes or len(set(modes)) != len(modes) or not set(modes) <= set(MODES):
            raise ValueError('usage: mast_triage.py [--modes "MODE ..."] RUN_DIR [RUN_DIR ...]')
        text, missing = report(args, modes)
    except (OSError, ValueError, KeyError) as error:
        print(f"refused: {error}", file=sys.stderr)
        sys.exit(2)
    print(text, end="")
    sys.exit(4 if missing else 0)
