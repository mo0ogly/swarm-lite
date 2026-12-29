"""One entry point to check or rerun the published Swarm-Lite studies (registry: studies.json).

    python3 campaigns/replicate.py list                     the studies, their size and needs
    python3 campaigns/replicate.py verify                   regenerate our reports from the published episodes (any OS)
    python3 campaigns/replicate.py smoke                    one full campaign with a fake client, no model (Linux)
    python3 campaigns/replicate.py plan STUDY [options]     the exact command and run order, nothing started
    python3 campaigns/replicate.py run STUDY -o DIR --yes   run the study with your client and models (Linux)
    python3 campaigns/replicate.py compare STUDY DIR        your counts next to the published ones

Options of plan and run: -c CLIENT, --models "NAME[:EFFORT] ...", -n LOOPS, -R REPLICATES, --seed SEED,
--as-published (a separate checkout of the commit that produced the published runs). See REPLICATION.md.

``run`` without --yes only prints the plan: a run calls your models many times and may cost money.
Exit codes: 0 done, 1 a check failed, 2 bad usage or missing requirement.
"""
import argparse
import hashlib
import json
import os
import random
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(HERE))
import p001_concision  # noqa: E402
from aggregate import fisher  # noqa: E402
from confirm import counts, holm, load, newcombe  # noqa: E402

# (analysis script, family file or none, results root, published report)
REPORTS = [
    ("confirm.py", ["confirmation-20261218.family.json"], "swarm-lite-confirmation", "CONFIRMATION.md"),
    ("named_facts.py", [], "swarm-lite-named-facts", "NAMED-FACTS.md"),
    ("p001_concision.py", ["p001-concision-qwen-20261219.family.json"], "swarm-lite-concision-qwen", "CONFIRMATION.md"),
    ("p001_concision.py", ["p001-4models-20261219.family.json"], "swarm-lite-p001-4models", "CONFIRMATION.md"),
    ("p001_concision.py", ["p001b-four-arms-20261219.family.json"], "swarm-lite-p001b-loop0", "CONFIRMATION.md"),
    ("p001_concision.py", ["p001b-loop1-20261220.family.json"], "swarm-lite-p001b-loop1", "CONFIRMATION.md"),
    ("p001_concision.py", ["p001b-texts-3models-20261220.family.json"], "swarm-lite-p001b-texts-3models", "CONFIRMATION.md"),
    ("confirm.py", ["stale-4models-20261220.family.json"], "swarm-lite-stale-4models", "CONFIRMATION.md"),
    ("confirm.py", ["lite-text-replay-20261220.family.json"], "swarm-lite-lite-text-replay", "CONFIRMATION.md"),
    ("p001_concision.py", ["lite-text-replay-p001-20261220.family.json"], "swarm-lite-lite-text-replay", "CONFIRMATION-P001.md"),
]
# Each arm of P0-01b with the fake client: (resumed, success), fixed by its trigger and guard alone.
SMOKE = {("temoin", "nominal"): (False, False), ("naive", "nominal"): (True, True),
         ("guard", "nominal"): (True, True), ("lite", "nominal"): (True, True),
         ("temoin", "early"): (False, True), ("naive", "early"): (True, False),
         ("guard", "early"): (False, True), ("lite", "early"): (False, True)}


class Missing(Exception):
    """A requirement is absent; nothing was started."""


def studies():
    """The registry, by study id."""
    return {s["id"]: s for s in json.loads((HERE / "studies.json").read_text(encoding="utf-8"))["studies"]}


def plan_rows(models, campaigns, replicates, base_seed):
    """Same order and seeds as series.sh: [(replicate, model, effort or "-", campaign, seed)]."""
    rows = []
    for r in range(1, replicates + 1):
        cells = [(m, c) for m in models.split() for c in campaigns.split()]
        random.Random(base_seed + r).shuffle(cells)
        for m, c in cells:
            name, _, effort = m.partition(":")
            seed = int(hashlib.sha256(f"{base_seed}|{r}|{name}|{effort}|{c}".encode()).hexdigest()[:8], 16)
            rows.append((r, name, effort or "-", c, seed))
    return rows


def settings(study, args):
    """The study's published series parameters, with the caller's overrides."""
    s = dict(study["series"])
    for key, value in (("models", args.models), ("n", args.loops), ("replicates", args.replicates), ("base_seed", args.seed)):
        if value is not None:
            s[key] = value
    return s


def command(study, s, client, out):
    """series.sh arguments, relative to the checkout that runs them."""
    return ["bash", "campaigns/run/series.sh", "-M", s["models"], "-C", s["campaigns"], "-n", str(s["n"]),
            "-R", str(s["replicates"]), "-S", str(s["base_seed"]), "-P", "campaigns/protocols/" + study["protocol"],
            "-c", client, "-o", str(out)]


def cmd_list(_args):
    for s in studies().values():
        x = s["series"]
        cells = len(x["models"].split()) * len(x["campaigns"].split()) * x["replicates"]
        print(f"{s['id']:<13} {s['kind']:<15} {cells:>3} campaign runs, {x['n']} loops per arm and variant\n"
              f"{'':<13} {s['en']}\n{'':<13} {s['fr']}\n{'':<13} models: {x['models']}")
    return 0


def regenerate(script, family, root, report, out):
    """Run one analysis on the published episodes; return True when it equals the published report (line ends aside)."""
    subprocess.run([sys.executable, "-X", "utf8", "-I", str(HERE / script), *(str(HERE / "protocols" / f) for f in family),
                    str(out), str(HERE / "results" / root)], check=True, capture_output=True)
    lines = lambda p: p.read_bytes().replace(b"\r\n", b"\n")  # noqa: E731
    return lines(Path(out)) == lines(HERE / "results" / root / report)


def cmd_verify(_args):
    ok = True
    with scratch() as d:
        for script, family, root, report in REPORTS:
            same = regenerate(script, family, root, report, Path(d) / "out.md")
            ok &= same
            print(f"{'identical' if same else 'DIFFERENT':<10} {root}/{report}")
    print("OK: our reports follow from the published episodes." if ok else "FAILED: see the reports marked DIFFERENT.")
    return 0 if ok else 1


def scratch():
    """A temporary folder inside the repository (ignored by git): benches refuse volatile folders."""
    base = HERE / ".test-scratch"
    base.mkdir(exist_ok=True)
    return tempfile.TemporaryDirectory(dir=base)


def need_linux():
    if sys.platform != "linux":
        raise Missing("real and smoke runs need Linux (process groups, /proc); verify, plan and compare work elsewhere")
    if not shutil.which("bash") or not shutil.which("git"):
        raise Missing("bash and git are required")


def cmd_smoke(_args):
    """Run P0-01b once per arm and variant with the fake client and check every outcome."""
    import isolated_client
    import scoring
    need_linux()
    with scratch() as d:
        env = {**os.environ, "HOME": d, "TMPDIR": d, "P001_WITNESS_WINDOW": "0"}  # HOME: never touch yours
        why = isolated_client.problem()
        if why:  # no model here, and nothing is measured: the smoke run goes on without isolation, and says so
            print(f"note: trials not isolated, {why}")
            env["CAMPAIGN_ISOLATED"] = "0"
        r = subprocess.run(["bash", str(HERE / "run/P0-01b.sh"), "-n", "1", "-s", "7", "-c", str(HERE / "fake_client.py"),
                            "-o", d + "/results"], capture_output=True, text=True, env=env)
        eps = [json.loads(p.read_text()) for p in Path(d).glob("results/P0-01b/*/episodes/*.json")]
        got = {(e["arm"], e.get("variant")): ((e.get("resume") or {}).get("launched"), scoring.success("mech", e)) for e in eps}
        for key, want in SMOKE.items():
            print(f"{'ok' if got.get(key) == want else 'FAILED':<7} {key[0]:<7} {key[1]:<8} resumed, success = {got.get(key)}")
        if r.returncode or got != SMOKE:
            print(r.stdout[-1500:] + r.stderr[-1500:], file=sys.stderr)
            return 1
    print("OK: bench, triggers, guards and judges work here. No model was involved.")
    return 0


def check_run(study, args):
    """Raise Missing with every absent requirement at once."""
    need_linux()
    lack = [f"environment variable {v}" for v in study.get("needs_env", []) if not os.environ.get(v)]
    key = os.environ.get("CAMPAIGN_API_KEY_ENV")
    if "CAMPAIGN_API_KEY_ENV" in study.get("needs_env", []) and key and not os.environ.get(key):
        lack.append(f"environment variable {key} (named by CAMPAIGN_API_KEY_ENV)")
    if "CAMPAIGN_API_URL" not in study.get("needs_env", []) and not shutil.which(args.client):
        lack.append(f"client {args.client!r} on PATH")
    if lack:
        raise Missing("missing: " + "; ".join(lack))


def cmd_plan(args, start=False):
    study = studies()[args.study]
    s, out = settings(study, args), Path(args.out).resolve() if args.out else Path("RESULTS_DIR")
    env = {k: (str(REPO / v) if v.startswith("campaigns/") else v) for k, v in s["env"].items()}
    argv, changed = command(study, s, args.client, out), {k for k in s if s[k] != study["series"][k]}
    print(f"study {study['id']} ({study['kind']}): {study['en']}")
    for r, name, effort, camp, seed in plan_rows(s["models"], s["campaigns"], s["replicates"], s["base_seed"]):
        print(f"  r{r} {name}{'' if effort == '-' else ':' + effort} {camp} seed={seed}")
    print("same series parameters as published" if not changed else "differs from the published series: " + ", ".join(sorted(changed)))
    print("code: " + (f"published commit {study['commit'][:12]}" if args.as_published else "this checkout"))
    print(" ".join(f"{k}={shlex.quote(v)}" for k, v in env.items()) + (" " if env else "") + shlex.join(argv))
    if not start:
        return 0
    if not args.out:
        raise Missing("-o RESULTS_DIR is required to run")
    if not args.yes:
        print("Nothing started. Add --yes to run; your models will be called and may cost money.")
        return 0
    check_run(study, args)
    cwd = REPO
    if args.as_published:
        cwd = out / ("code-" + study["commit"][:12])
        if not cwd.exists():
            out.mkdir(parents=True, exist_ok=True)
            subprocess.run(["git", "-C", str(REPO), "worktree", "add", "--detach", str(cwd), study["commit"]], check=True)
    code = subprocess.run(argv, cwd=cwd, env={**os.environ, **env}).returncode
    print(f"series finished with code {code}; next: python3 campaigns/replicate.py compare {study['id']} {shlex.quote(str(out))}")
    return 1 if code else 0


def cell(data, campaign, model, arm, variant):
    return counts(data.get((campaign, model, arm, variant), {}))


def estimate(c1, n1, c0, n0):
    if not n1 or not n0:
        return "—"
    lo, hi = newcombe(c1, n1, c0, n0)
    return f"{c1 / n1 - c0 / n0:+.2f} [{lo:+.2f} ; {hi:+.2f}]"


def cmd_compare(args):
    """Descriptive table: same loading and judging rules for both sides; Holm over your tests of this study only."""
    study, root = studies()[args.study], Path(args.dir)
    drop = lambda kind, r: r.get("case") in ("P0-01", "P0-01b") and p001_concision.not_evaluable(kind, r)  # noqa: E731
    ours = load([HERE / "results" / study["published"]], exclude=drop)[0]
    yours = load([root], exclude=drop)[0]
    models = sorted({k[1] for k in yours})
    if not models:
        print(f"no finished, clean series run found under {root}", file=sys.stderr)
        return 1
    rows, ps = [], []
    for h in study["hypotheses"]:
        for m in models:
            (c0, n0), (c1, n1) = (cell(yours, h["campaign"], m, h[a], h["variant"]) for a in ("control", "treatment"))
            if n0 and n1:
                rows.append((h, m, c0, n0, c1, n1))
                ps.append(fisher(c1, n1 - c1, c0, n0 - c0))
    print(f"# {study['id']}: your runs next to the published ones\n\nDifference = treatment − control, Newcombe 95 % interval; "
          f"Fisher two-sided; Holm over your {len(ps)} tests. Published: same models when available, else all pooled (descriptive).\n\n"
          "| ID | Case | Control → treatment | Your model | Your control | Your treatment | Your difference | p | p Holm | Published | Published difference |\n"
          "|---|---|---|---|---|---|---|---|---|---|---|")
    for (h, m, c0, n0, c1, n1), p, ph in zip(rows, ps, holm(ps)):
        known = sorted({k[1] for k in ours if k[0] == h["campaign"]})
        ref = [m] if m in known else known
        pub = [tuple(map(sum, zip(*(cell(ours, h["campaign"], x, h[a], h["variant"]) for x in ref)))) or (0, 0) for a in ("control", "treatment")]
        (d0, e0), (d1, e1) = pub
        print(f"| {h['id']} | {h['campaign']} {h['variant']} | {h['control']} → {h['treatment']} | {m} | {c0}/{n0} | {c1}/{n1} "
              f"| {estimate(c1, n1, c0, n0)} | {p:.4f} | {ph:.4f} | {', '.join(ref) if len(ref) == 1 else 'pooled'}: {d0}/{e0} → {d1}/{e1} "
              f"| {estimate(d1, e1, d0, e0)} |")
    print("\nA non-significant difference is not an equivalence. Overlapping intervals do not prove a replication; "
          "report direction, size and interval, and any change of model, client or code.")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="mode", required=True)
    for name in ("list", "verify", "smoke"):
        sub.add_parser(name)
    for name in ("plan", "run"):
        p = sub.add_parser(name)
        p.add_argument("study", choices=sorted(studies()))
        p.add_argument("-c", "--client", default="claude")
        p.add_argument("--models")
        p.add_argument("-n", "--loops", type=int)
        p.add_argument("-R", "--replicates", type=int)
        p.add_argument("--seed", type=int)
        p.add_argument("-o", "--out")
        p.add_argument("--as-published", action="store_true")
        if name == "run":
            p.add_argument("--yes", action="store_true")
    p = sub.add_parser("compare")
    p.add_argument("study", choices=sorted(studies()))
    p.add_argument("dir")
    args = parser.parse_args(argv)
    try:
        return {"list": cmd_list, "verify": cmd_verify, "smoke": cmd_smoke, "plan": cmd_plan, "compare": cmd_compare,
                "run": lambda a: cmd_plan(a, start=True)}[args.mode](args)
    except Missing as err:
        print(f"replicate: {err}. Nothing was started.", file=sys.stderr)
        return 2


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
