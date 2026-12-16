# Hook and ledger: six historical A/B scenarios

[RETEX navigator](retex-lab.en.md) · [Execution and audit appendix](test-map.en.md)

[Back to the workshop](retex-lab.en.md) · [Français](retex-hooks.fr.md)

[Français](retex-hooks.fr.md) · [Test map, historical capsules](test-map.en.md#sanitized-retex-capsules-historically-documented-only)

The historical outcomes below refer to the six A/B rows in the test map; the catalogue examples are newly written rehearsal cards, not the original logs or six new tests. Use a disposable local ledger and synthetic traces. No live client, external target, real hook install or automatic resumption is implied. Evidence must distinguish the hook event, review prompt, first useful action, receiver receipt and independently observed effect.

```mermaid
flowchart TD
  A["1 · Ready after last Stop"] --> X["Missing wake-up evidence"]
  B["2 · Concurrent Stop events"] --> Y["Count prompts, not work"]
  C["3 · Response lost, receipt exists"] --> Z["Reconcile before retry"]
  D["4 · Effect indeterminate"] --> Z
  E["5 · Revocation or stale revision"] --> U["Recheck exact authority"]
  F["6 · Human final decision"] --> V["Wait for the independent decision"]
```

<a name="case-h01"></a>

## 1. B becomes ready after the last Stop

**H01 · Scope :** Historical; local readiness check.

```mermaid
flowchart LR
  A["Last Stop processed"] --> B["B becomes ready later"]
  B --> C{"Was a trigger observed after Stop?"}
  C --> D["No: B is ready, start unproven"]
  C --> E["Yes: match the task and its receipt"]
```

**Historical evidence:** test-map row “A/B: ready after last Stop.” B became ready after the last Stop; no effect was observed.

- **Setup:** Task B reviews fictional catalogue card r2. Before Stop, card preparation A has not been handed over.
- **Act:** Record Stop, then record A’s synthetic receipt so B becomes ready. Do not send a new prompt.
- **Observe:** Compare Stop order, B’s readiness and an independently recorded first review action. Return “ready, start not established” if the latter is absent.
- **Negative control:** Leave the receipt absent; B must still be waiting for A. This distinguishes failure to become eligible from failure to start.
- **Proof and limit:** Ordered Stop, delivery and readiness records show the old callback cannot be credited with a later start. The absence of an effect in the historical record is not a universal proof that nothing happened.

<a name="case-h02"></a>

## 2. Four concurrent Stop events produce one review prompt

**H02 · Scope :** Local lab; prompt ≠ action.

```mermaid
flowchart LR
  A["Four concurrent Stop events"] --> B["Same turn and ledger"]
  B --> C{"How many review requests are emitted?"}
  C --> D["One review request, no effect observed"]
  C --> E["Multiple requests: control regressed"]
```

**Historical evidence:** “A/B: four concurrent Stops.” One review prompt; no effect observed.

- **Setup:** Same fictional task, revision and pending review in all four synthetic callbacks.
- **Act:** Replay four callbacks against identical copies of the event context with a shared disposable ledger; count distinct prompts, then look separately for a worker start and receipt.
- **Observe:** A single prompt is not a worker claim, action or business result.
- **Negative control:** Feed four callbacks to a dummy collector that counts each arrival independently. It should see four arrivals, demonstrating that the fixture has not collapsed them before the control under review.
- **Proof and limit:** Correlate four callback observations to one distinct review prompt for the same scope. Even deduplicated prompts are not proof of exactly-once work or an external effect.

<a name="case-h03"></a>

## 3. Response lost, matching receipt survives

**H03 · Scope :** Portable regression: no receipt replay.

```mermaid
flowchart LR
  A["Response lost after transmission"] --> B["Read the receiver-side receipt"]
  B --> C{"Receipt for the same task and revision?"}
  C --> D["Yes: reconcile, do not replay"]
  C --> E["No: effect unknown, compare evidence"]
```

**Historical evidence:** “A/B: lost response, existing receipt.” Existing receipt was reconciled without replay.

- **Setup:** The fictional reviewer’s response is missing from one timeline; the receiver’s ledger still contains the receipt for B r2.
- **Act:** Reconcile task, revision, receiver and reference before proposing any retry.
- **Observe:** Retain the matching receipt and do not replay B.
- **Negative control:** Substitute a receipt for B r1. It must not close r2. The safe verdict is unresolved, not automatic retry.
- **Proof and limit:** Show a matching receiver-side receipt and no new replay attempt in the observed scope. Receipt presence is not independent proof of a target-system effect.

<a name="case-h04"></a>

## 4. Effect cannot be determined

**H04 · Scope :** Portable: unknown state, no replay.

```mermaid
flowchart LR
  A["The action may have occurred"] --> B["No external state proof"]
  B --> C{"Is there a matching independent observation?"}
  C --> D["No: record unknown and do not replay"]
  C --> E["Yes: conclude only about that effect"]
```

**Historical evidence:** “A/B: uncertain effect.” The documented verdict was indeterminate.

- **Setup:** A fixture records the first review action but supplies no target observation; the synthetic local result is missing or ambiguous.
- **Act:** Ask whether the expected change occurred. Compare the available record with the acceptance rule, without re-running the task.
- **Observe:** Answer “indeterminate” and name the missing observation.
- **Negative control:** Provide a distinct synthetic read-back of the exact target/revision that demonstrably satisfies the rule; the verdict should then reflect that added evidence, rather than always abstaining.
- **Proof and limit:** Record both the observed action and the gap. A missing observation proves neither success nor failure.

<a name="case-h05"></a>

## 5. Revoked mandate or stale revision

**H05 · Scope :** Portable regressions: revocation and wrong revision.

```mermaid
flowchart LR
  A["Work ready, authority changed"] --> B["Check withdrawal and revision"]
  B --> C{"Is approval valid for this exact revision?"}
  C --> D["No: no new claim"]
  C --> E["Yes: check dependencies next"]
```

**Historical evidence:** “A/B: mandate revoked or revision stale.” The historical check did not treat the attempted step as authorized.

- **Setup:** Give B r1 a fictional approval, then either revoke that approval or request B r2 without a matching approval.
- **Act:** Evaluate the attempt against the latest decision for the exact task and revision.
- **Observe:** Reject use of the revoked or mismatched approval; do not broaden the refusal to unrelated tasks.
- **Negative control:** Use an unrevoked approval for the requested revision with all dependencies satisfied. It should remove this authority blocker, without itself proving a start.
- **Proof and limit:** Record the revised scope and effective decision for the same request. The test does not authenticate the approver or establish authorization in an external system.

<a name="case-h06"></a>

## 6. Final decision stays human

**H06 · Scope :** Portable regression: receipt is not approval.

```mermaid
flowchart LR
  A["Upstream delivery recorded"] --> B["Receipt matches the revision"]
  B --> C{"Has final human approval been recorded?"}
  C --> D["No: wait for human approval"]
  C --> E["Yes: verify the next step separately"]
```

**Historical evidence:** “A/B: final human decision.” Final decision remained with the human.

- **Setup:** B delivers a review of a fictitious catalogue card, but the stated acceptance rule requires human sign-off before the release verdict.
- **Act:** Record the review and its receiver receipt, without entering sign-off.
- **Observe:** Review delivered, final decision still pending; nothing published.
- **Negative control:** Provide a synthetic explicit human decision tied to the same revision. Only then can that decision be reported; it does not execute a publication.
- **Proof and limit:** Read back result, receipt and decision as three events. The pilot output is not approval; a local demonstration does not prove a real identity or production gate.

Source: [Swarm case report](https://swarm-agentic.com/articles/swarm-orchestration-harnais/en.html), [historical coverage and counts](test-map.en.md). No historical counts from separate recipe or mock-pilot series are included here.
