# Swarm-Lite campaign methodology — to reproduce or challenge our results

[Français](METHODOLOGY.fr.md) · [Usage](USAGE.md)

**Question.** Does a lightweight continuity ledger reduce manual "next" prompts for tool-using agents without starting an action before it is authorised, repeating an uncertain effect, or accepting a false completion? Three effects are measured separately: **detect** a defect, **get it corrected** within the turn, **resume** a stopped thread. None proves the others.

**Two kinds of trials.** *Reproduction* of a published test (primary source, protocol, the authors' definition of the failure): P1-09 adapts BFCL v4 `multi_turn_miss_param_6` with the official `bfcl-eval==2026.3.23` engine. *Original scenario*: a fictional situation we designed, run by a real model with real tools, judge fixed before the run; it isolates a mechanism but never replaces a reproduction. Replayed published traces, preflights, simulations or fake calls are not trials.

**Protocol.** (1) Pairing: same initial state, tools, budget, client and model; only the arm changes; arms interleaved in time. (2) Witness first: the Lite arm runs only if the witness shows the defect (unless `-f`, then labelled). (3) Minimal comparator: lock, checker or trigger alone; if it suffices, the effect is attributed to it, not to Lite. (4) Cold judgement on files or engine state, never on agent text. (5) Nothing dropped; interruptions counted; one manifest per run (commit, dirty tree, hashes, client and version, model).

**Replay.** `campaigns/run/<CAMPAIGN>.sh -n N -m MODEL -c CLIENT -o DIR`, then `DIR/RESULTATS.md`. To challenge a figure: check out the manifest commit, verify hashes, rerun with the same options, then with **your** model. Publish your `resultats.csv` and `manifest.json`; we compare models within the index, never across series of different models.

**Threats to validity.** Small samples (3–6 per arm); temperature 0 and few distinct trajectories; one initial state per case; failure definitions set by us; one model per series. Instrument defects found and fixed are recorded as errata in our campaign notes. Refutations are welcome: open an issue with manifest and episodes.
