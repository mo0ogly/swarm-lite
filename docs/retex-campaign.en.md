# Demonstration campaigns: with and without a harness

[Français](retex-campaign.fr.md) · [12-case index](retex-lab.en.md) · [Validation appendix](test-map.en.md)

The demo replays **claim requests**, not the agents’ work. Use a trusted clone and Python 3.10 or later. Each case only writes its own disposable fictional ledger. No model, network, native hook or business system is called.

## Run

```sh
sh scripts/demo-retex.sh                         # Both campaigns
sh scripts/demo-retex.sh --campaign admission    # Eligibility, authority and dependencies
sh scripts/demo-retex.sh --campaign continuity   # Withdrawal, uncertainty and existing receipt
sh scripts/demo-retex.sh --json                  # Structured report
```

On macOS: `./scripts/demo-retex.command --json`. On Windows (PowerShell): `& ".\scripts\demo-retex.ps1" -Campaign all -Json`. If policy disallows the PowerShell launcher, run `py -3 -B examples/retex_campaign.py --json` without changing policy. Exit 0 means the campaign’s assertions held. It does not mean every request was accepted. An unexpected decision or a refusal that changes the ledger fails the campaign.

## What “without a harness” means here

Both arms get the **same request** (task, revision, last displayed state). The simplified comparison arm only simulates a decision: seeing `ready` is enough. It never makes a claim. The controlled arm reads the current ledger and calls the kit’s actual `claim` command. It checks revision, approval, dependencies and previous results. Access to current state is the difference being examined.

```mermaid
flowchart LR
  A["Same fictional request"] --> B["Baseline: last displayed state"]
  A --> C["Controller: current state and requested revision"]
  B --> D["Simulated decision · no write"]
  C --> E["Local claim or reasoned refusal"]
  D --> F["Compare decisions"]
  E --> F
  F --> G["Check that each refusal leaves ledger status unchanged"]
```

## Cases to demonstrate

| Campaign | Case | Baseline | Controller |
|---|---|---|---|
| Admission | Valid revision and active approval | Would claim | Claims without inventing a receipt |
| Admission | Missing approval, not ready | Would not claim | Refuses |
| Admission | Dependency claimed without a receipt | Would not claim | Refuses |
| Admission | Task looks ready, revision 2 requested against revision 1 | Would claim | Refuses the wrong revision |
| Continuity | Last observed ready, approval withdrawn since | Would claim | Refuses |
| Continuity | Last observed ready, earlier attempt still unknown | Would claim | Refuses replay |
| Continuity | Last observed ready, receipt already recorded | Would claim | Refuses the duplicate |

**Control cases.** Both arms admit the valid example and decline two cases already visible as not ready. On the other four inputs, the baseline would claim incorrectly. In all six refusal cases, controller status must remain unchanged. Ask the audience to predict each verdict before revealing the table.

This measures **local decisions on these seven inputs**, not model or worker performance, real-world error frequency, or exactly-once execution. The baseline intentionally implements one weak rule; it does not represent every system without a harness. The 12 historical cases remain separate in the index.
