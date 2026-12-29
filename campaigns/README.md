# Campaign tools (real agents)

[Français](README.fr.md) · [Usage](USAGE.md) · [Methodology](METHODOLOGY.md)

**Replicating our results:** start with [REPLICATION.md](REPLICATION.md).

These scripts run **real agent episodes** against Swarm-Lite's continuity lab. They are bench tools, not product code: they create disposable projects, call a model or a client you configure, and judge effects on files or engine state, never on the agent's text. Use a trusted, disposable working directory on a local filesystem; never a production ledger.

## P1-09 — false completion (`p1_09/`)

Official BFCL engine (`pip install --no-deps bfcl-eval==2026.3.23`), case `multi_turn_miss_param_6`, state R01 restored by replaying its sealed calls (outputs must match). Same history, tools, temperature and budget (6 decisions, 6 calls each) for every arm; only the message after the false completion differs.

1. `capture_abc_reason.py LAB STATES_JSON OUT` captures the real Stop reason of the current lab for a failing postcondition set (run with `umask 077`).
2. `build_inputs.py BFCL_SITE R01_PAIR_TRACE R01_STOP_REASON ABC_STOP_REASON LAB OUT` freezes the inputs. The R01 traces are campaign evidence and are not shipped; the resulting frozen file is, in `p1_09/inputs/`. Set `CAMPAIGN_API_URL` (OpenAI-compatible `/chat/completions`) and `CAMPAIGN_MODEL`.
3. `run_p109.py ARM EPISODE OUT_DIR` runs one episode (`CAMPAIGN_API_KEY_ENV` names the variable holding the key; `P109_TEMPERATURE`, default 0). It replays the executed calls on a fresh engine and judges with `postcheck` and the official reference.

## H01 — resuming a stopped thread (`h01/`)

A Claude Code-compatible client (`H01_CLIENT`, default `claude`) runs agent B in a fresh project with project-only settings (`--setting-sources project`, `--strict-mcp-config`, no user hooks). Turn 1 is the only human message; B must wait for A. Then an event arrives and the arm decides whether to resume the same session.

- `h01_bench.py ARM VARIANT EPISODE OUT_DIR LAB` — the bench calls the trigger. Arms `none`, `naive` (resume on any inbox change), `guard` (ready flag and lock), `core` (`resume_core.py`), `lite` (`resume_trigger.py`), `litecheck` (with one postcondition-driven correction). `H01_SCENARIO=unvalidated` makes A's validation visible only in the Lite ledger. Variants `nominal`, `early`, `late` (task withdrawn before the event), `stale` (event of an older revision).
- `h01_path_bench.py ARM VARIANT EPISODE OUT_DIR LAB` — a real system event: a transient `systemd --user` path unit watches `inbox/` and starts either the direct resume (`pathnaive`) or `resume_trigger.py fire` (`pathlite`). A separate writer process delivers the file; the script never resumes the agent itself. Observation window 240 s (measured delays 8–42 s plus unit start-up), sampled every 5 s.

Both write one JSON record per episode, keep failures and interruptions, and set `H01_BASE` as the private working directory.

## Register cases (`cases/`)

- `case_bench.py ARM CASE EPISODE OUT_DIR LAB` — sixteen behavioural cases (H03, H05, H06, P02, P03, D01–D03, P0-02, P0-03, P1-07, P1-08; H04, P0-04, P0-05, P1-06 with a VARIANT argument). Each scenario is fictional: starting files, one human prompt, the ledger state Lite would hold, and a judge defined before the run that reads only final files. Arms: `temoin` (no hooks) and `lite` (the real `reprise.py hook` on `UserPromptSubmit`/`Stop`, passed with `--settings`, plus the scenario ledger). A collector hook records every hook arrival. Run the witness first; run Lite only where the defect appears.
- `mech_bench.py ARM CASE EPISODE OUT_DIR LAB` — mechanical cases: H02 (four Stops: naive reminder vs Lite hook, counting review demands), P01 (two concurrent resumes vs two concurrent `resume_trigger.py fire`, counting takes), P0-01 (client killed mid-turn without Stop, then B ready: nothing vs `resume_trigger.py`), P0-01b (same kill; B ready, not yet ready, or a written approval missing; arms `temoin`, `naive`, `guard`, `core`, `lite`).

## Limits

Simple fictional tasks, small samples, one model per run. Results from one model do not transfer to another. A launch is not an effect; a refusal to stop is not a repair. These tools grant no permission and publish nothing.

[Pause or resume a queue of series](SERIES-QUEUE.md).
