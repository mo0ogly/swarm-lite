# Replicating the Swarm-Lite studies

[Français](REPLICATION.fr.md) · [Usage](USAGE.md) · [Methodology](METHODOLOGY.md)

Everything starts from one command, `python3 campaigns/replicate.py`, run at the root of a clone. No Python package is needed, except for `false-finish`.

| Level | Command | Needs | What it establishes |
|---|---|---|---|
| 1. Verify | `replicate.py verify` | Python 3.10+, any OS, under a minute | our published reports follow from the published **masked** episodes (identical once line endings are normalised); not that the raw records are authentic or complete, nor that the judges are right |
| 2. Smoke | `replicate.py smoke` | Linux, bash, git, about 40 s | the P0-01b bench, its triggers, guards and judge work on your machine; no model involved, and the other benches are not tested |
| 3. Rerun | `replicate.py run STUDY -o DIR --yes` | Linux, a client and a model | your own measurement |
| 4. Compare | `replicate.py compare STUDY DIR` | any OS | your counts next to ours |

`replicate.py list` shows the studies. `replicate.py plan STUDY` prints the exact command, run order and seeds, and starts nothing. `run` without `--yes` does the same: a study calls a model many times and may cost money.

## Rerun a study

```sh
python3 campaigns/replicate.py plan next
python3 campaigns/replicate.py run next -c claude --models "MODEL" -n 1 -R 1 -o "$HOME/swarm-lite-results/next" --yes   # short trial
python3 campaigns/replicate.py run next -c claude --models "MODEL" -o "$HOME/swarm-lite-results/next-full" --yes         # same size as ours
python3 campaigns/replicate.py compare next "$HOME/swarm-lite-results/next-full"
```

- Run from a clean, committed checkout: `series.sh` refuses anything else. `/tmp` and `/dev/shm` are refused as results folders.
- `--as-published` runs the code of the commit that produced our runs, in a separate checkout under the results folder (`git worktree remove` deletes it). Without it you test the current code, which is a different condition.
- Keep one client at a time. With several, memory pressure slowed start-up and spoiled part of our first P0-01 series (deviation E8).
- Decide your models, size and success criterion before the first episode, and keep failed runs.

`false-finish` (P1-09) calls an OpenAI-compatible API directly:

```sh
python3 -m venv bfcl && bfcl/bin/pip install --no-deps bfcl-eval==2026.3.23
export P109_PYTHON="$PWD/bfcl/bin/python" CAMPAIGN_API_URL=https://HOST/v1/chat/completions CAMPAIGN_API_KEY_ENV=MY_KEY
python3 campaigns/replicate.py run false-finish --models "MODEL" -o "$HOME/swarm-lite-results/ff" --yes   # MY_KEY holds your key
```

Its frozen inputs are in `p1_09/inputs/` (BFCL material, Apache 2.0, see `NOTICE.md`). No other package was needed (checked 19 Dec 2026 from a fresh clone, against a fake API).

## Choose your models

The benches need a model behind a Claude Code-compatible client. Two ways:

1. **A hosted model your client already supports**: pass its name with `--models`.
2. **An open-weight model you serve**: put an endpoint that speaks the Anthropic Messages API, with tool calls, in front of it (for example a LiteLLM proxy before vLLM), then set `ANTHROPIC_BASE_URL` and `ANTHROPIC_AUTH_TOKEN` for the client.

Our settings, so you can match them or report a difference:

| Setting | Our runs |
|---|---|
| Client | Claude Code 2.1.336 (`npm install -g @anthropic-ai/claude-code@2.1.336`) |
| Python, system | 3.14.4, Linux |
| Endpoint | Anthropic Messages API in front of an OpenAI-compatible server; unsupported request fields dropped, tool schemas normalised |
| Client's small model | `glm-5.3-flash` for background calls, whatever the tested model |
| Context compaction | configurable per model in the launcher; value not recorded per episode |
| Effort | `medium` for qwen3.6, client default elsewhere |
| Temperature | 0 for P1-09; not set by us, nor recorded, for client runs |

## What cannot be reproduced exactly

- **The served models.** Names are those under which the endpoint served them. Exact weights, quantisation and serving options were not recorded. `glm-5.2` was in fact GLM 5.3 according to the operator. Same name does not mean same model.
- **Model output.** Seeds fix the order of episodes, not what a model writes, nor that episodes are independent. In P1-09 on foundationsec, two control arms each show one distinct trajectory in ten episodes: Fisher and Holm do not correct this, so their p values overstate the evidence (deviation E7). The number of distinct trajectories is a warning sign, not a measure of independence.
- **H01 Astra (Codex).** The operator's global instructions were loaded in every arm, and its raw records are not published.
- **Full transcripts** of the agents are not published; episode records are.
- **Exploratory campaigns** can be rerun one by one (`USAGE.md`) but have no frozen series plan.

The old P0-01 runs of the confirmation family are left out of the studies: they are not interpretable (deviation E8). `kill-4models` replaces them.

## Read and report your result

`compare` judges both sides with the same code. If we did not test your model, it pools our other models: that is a description, not a matched control or a replication test. Holm covers your tests of that study only. A non-significant difference is not an equivalence, and overlapping intervals do not prove a replication. At 10 episodes per arm, only large differences can be detected.

A result that contradicts ours is as useful as one that agrees. Open an issue or a pull request with the study, commit, model and how it was served, client version, episode counts including interrupted ones, and the output of `compare`. Before sharing raw files, mask them: `publish_results.py` refuses paths, user names and addresses left in the records, but check names it cannot know.

## Platforms tested

| | Linux | macOS | Windows |
|---|---|---|---|
| `verify` | CI, Python 3.10 and 3.12; 3.14 locally | CI, Python 3.10 and 3.12 | CI, Python 3.10 and 3.12 |
| `smoke` | CI, Python 3.12; 3.14 locally | not supported | not supported |
| `run` with real models | our runs | not supported | not supported |

Benches rely on Linux process groups and `/proc`. Windows users can use WSL 2 (not tested).
