# RETEX: 12 cases, one evidence trail

[Français](retex-lab.fr.md) · [Test and CI appendix](test-map.en.md) · [Research and sources](evidence.en.md) · [Qualification backlog: blockage and identity](retex-gaps.en.md)

**[21 cases: retry, wait, or verify?](campaigns/README.md)**

Start here. The nine hook/pilot cases and three diagnoses are historical; their rewritten examples use fictitious data. The current portable tests check specific analogues, not a production deployment or automatic wake-up.

## Choose a path

- **Quick walkthrough (6 min):** start with [D01](retex-analysis.en.md#case-d01), then [H03](retex-hooks.en.md#case-h03) and [P01](retex-pilot.en.md#case-p01). Finish with the [conference demo](CONTROLLED-ORCHESTRATION.en.md).
- **Execute:** follow [installation](../INSTALL.md), then the [commands and profiles](test-map.en.md#profiles-and-commands). Use fictitious data and a disposable checkout. A paper rehearsal is an illustration, not a passing test.
- **Audit:** use the case IDs below and the [research-to-evidence map](evidence.en.md). Exact test methods, the CI link and historical counts are kept in the [appendix](test-map.en.md).

To replay examples and counterexamples: [campaigns with and without the harness](retex-campaign.en.md).

## Case navigator

| ID | Case | Evidence or portable analogue |
|---|---|---|
| H01 | [Ready after the last Stop](retex-hooks.en.md#case-h01) | Historical; local readiness check |
| H02 | [Four Stops, one review prompt](retex-hooks.en.md#case-h02) | Local lab; prompt ≠ action |
| H03 | [Lost response, retained receipt](retex-hooks.en.md#case-h03) | Portable regression: no receipt replay |
| H04 | [Indeterminate effect](retex-hooks.en.md#case-h04) | Portable: unknown state, no replay |
| H05 | [Revoked mandate or stale revision](retex-hooks.en.md#case-h05) | Portable regressions: revocation and wrong revision |
| H06 | [Final human decision](retex-hooks.en.md#case-h06) | Portable regression: receipt is not approval |
| P01 | [Two concurrent claims](retex-pilot.en.md#case-p01) | Portable demo: one claim; no external effect shown |
| P02 | [Revoked mandate, uncertain result](retex-pilot.en.md#case-p02) | Separate portable checks: revocation and uncertainty |
| P03 | [Receipt present, claim uncertain](retex-pilot.en.md#case-p03) | Portable: no replay; envelope ≠ delivery |
| D01 | [Pause builds without blocking review](retex-analysis.en.md#case-d01) | Historical: selector reviewed, Rust test not run |
| D02 | [Delivery before Stop](retex-analysis.en.md#case-d02) | Historical timeline diagnosis |
| D03 | [B r7 ready, receipt belongs to r6](retex-analysis.en.md#case-d03) | Historical diagnosis; portable revision refusal |

## Interpret the evidence

```mermaid
flowchart LR
  A["State the expected result before execution"] --> B["Fix task, revision, authorization and environment"]
  B --> C["Change one condition"]
  C --> D["Inspect the command, exit code and before/after state"]
  D --> E{"Is the relevant evidence present?"}
  E -->|Yes| F["Conclude only at the tested level"]
  E -->|No| G["Unknown or refused, depending on the protocol"]
  G --> H["Seek the missing evidence without a blind retry"]
```

A structured record is a claim. A local test can establish a behavior under its tested conditions. Neither is independent evidence of an external effect. A rejected request is an observed refusal; a missing receipt after a possible action leaves the effect unknown. The portable suite contains 35 Swarm-Lite tests and 5 model examples; the optional Linux lab contains 57 tests; see the [appendix](test-map.en.md) for what actually ran and the separate historical counts.
