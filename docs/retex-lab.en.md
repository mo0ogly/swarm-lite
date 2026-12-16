# Retrospective workshop: match the decision to the evidence

[Français](retex-lab.fr.md) · [Historical map](test-map.en.md) · [Sources and evidence](evidence.en.md) · [Installation](../INSTALL.md)

This workbook expands **nine comparative scenarios recorded in the retrospective and three analysis cases**. The examples use fictional data. Original logs, identifiers and private notes are not published. The historical scenarios are not presented as reruns against the current kit.

## Workbook

| Group | Cases | Guide |
|---|---:|---|
| Hooks and ledger: readiness, reconciliation, receipt, authorization and final decision | 6 | [Six A/B cases](retex-hooks.en.md) |
| Mock pilot: competing claims, revocation and ambiguous evidence | 3 | [Three pilot cases](retex-pilot.en.md) |
| Analysis: selecting the right test, ordering observations and matching revisions | 3 | [Three analysis cases](retex-analysis.en.md) |

## How to qualify a test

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

- **Level 1:** a structured assertion exists. A claim is not a start event; a receipt says what its source reports receiving.
- **Level 2:** a local test observes a defined behavior on controlled data. This is the level of the regressions below.
- **Level 3:** a separate check verifies an external effect for the same task and revision. This workshop does not demonstrate that level.
- **Distinguish refusal from uncertainty.** A wrong-revision request can be observed to be refused. A missing receipt after an action that may have occurred leaves the effect unknown.

## Portable controller regressions

From the repository root in a trusted clone:

```sh
python -B -m unittest discover -s tests -p test_retex_regressions.py -v
```

The [six regressions](../tests/test_retex_regressions.py) create a new disposable ledger for each case. They check that:

1. an existing receipt cannot be replayed or replaced;
2. approval revoked before claim cannot be reused;
3. an uncertain task blocks its dependent task but not an unrelated task that already has valid approval;
4. upstream receipts do not imply final human approval or an external effect;
5. rereading a work envelope creates no receipt and does not expose the coordinator token;
6. a wrong-task or wrong-revision return is refused without mutation; the matching return completes the tested revision.

These are six additional cases for the **portable kit**. They are not added to the 103 historical invocations and do not simulate a real client shutdown, wake a stopped thread or act on a production system.

## Conference demo

Show a successful case and then the negative control: **approval is present but a prerequisite receipt is missing**. Run the same case with the receipt, leaving approval unchanged. Ask what `ready` proves. Expected answer: a claim is admissible, not observed. For a paper demo, use the same graph and two before/after cards, and explicitly describe the result as an illustration rather than an executed test.
