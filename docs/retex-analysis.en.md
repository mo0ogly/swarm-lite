# Three orchestration diagnoses: selection, ordering, and attribution

[RETEX navigator](retex-lab.en.md) · [Execution and audit appendix](test-map.en.md)

[Back to the workshop](retex-lab.en.md) · [Français](retex-analysis.fr.md)

This chapter separates historical observations from the original fictional teaching examples below. The examples describe evidence needed for a conclusion; they are neither production traces nor additional test runs. The [public case report](https://swarm-agentic.com/articles/swarm-orchestration-harnais/en.html) and the [branch test map pinned to commit 5a34b03](https://github.com/mo0ogly/swarm-lite/blob/5a34b033e86ec38c710574b3ec0476aaf10cac06a5bf872e363a5f0897181d24/docs/test-map.en.md) distinguish R1, R2, and B r7 versus the r6 receipt.

<a name="case-d01"></a>

## R1. A paused build does not prohibit all review

**D01 · Scope :** Historical: selector reviewed, Rust test not run.

**Historical observation.** Code inspection established that the filter selected the intended case. Neither a test run nor its expected rejection was observed. The hold covered compilation, not independent review.

**Original example.** The team is preparing a room-record import. Building and running the test are on hold; code review is permitted. The exact selector targets `test_reject_stale_revision`. The source also contains `test_reject_missing_revision`. Check comparison semantics and the qualified identifier against the intended source revision: a shared prefix alone would not distinguish the cases. The review can deliver its conclusion today; it cannot start the binary or say that rejection passed.

```mermaid
flowchart LR
    M["Mandate: review allowed"] --> V["Compare selector, definition, and revision"]
    M --> C["Build and execution on hold"]
    V --> R["Static selection documented"]
    C --> N["No execution verdict"]
```

**Decisive evidence.** The exact selector, definition at the same commit, selection semantics, and authority that distinguishes review from execution. This chain establishes expected selection, not an observed result. **Negative controls.** A broad filter is ambiguous; a mismatched revision invalidates transfer; a review that needs an unavailable binary must wait for that dependency, not hold independent work. The branch test `test_reprise.py::test_build_hold_with_ready_independent_review` checks separation of states; it does not rerun the article's test.

<a name="case-d02"></a>

## R2. A delivery before Stop was not triggered by that Stop

**D02 · Scope :** Historical timeline diagnosis.

**Historical observation.** The delivery was received before Stop. This rules that Stop out as the trigger, without establishing the actual trigger.

**Original example.** A room-record review has reference `review-m01-r4`. The recipient records it at position 41 in an ordered trace; the parent’s Stop occurs at 45. A summary at 47 says that “Stop launched the review.” The receipt contradicts that attribution. Finding the actual trigger requires a correlated first action upstream and a distinction between the author, trigger, and recipient.

```mermaid
sequenceDiagram
    participant A as Producer
    participant D as Recipient
    participant P as Parent
    A->>D: Deliver r4
    D->>D: Receipt r4, position 41
    P->>P: Stop, position 45
    Note over P,D: This Stop occurred too late to cause delivery
```

**Decisive evidence.** Correlate receipt and Stop to the right task and revision, with defensible order (a shared sequence or attested causal order, not two unaligned clocks). **Negative controls.** An r3 receipt, a promise to send, or unaligned clocks leave order unproven; a Stop before a receipt still does not establish causality; a repeated Stop must not resend a delivery. `test_reprise.py::test_duplicate_delivery_and_repeated_stop` checks replay behavior, not the historical chronology. The public case report is the source for that chronology.

<a name="case-d03"></a>

## AnchorOps. An r7 reminder and an r6 receipt do not establish r7

**D03 · Scope :** Historical diagnosis; portable revision refusal.

**Historical observation.** B r7 was marked ready and a reminder was consumed, but the only receipt concerned r6. AnchorOps asked for the first r7 action and a recipient-side r7 receipt without taking action.

**Original example.** B prepares a room inventory card. r6 referred to M01; r7 corrects the room to M02. The ledger says “r7 ready” and then “reminder consumed.” The dashboard shows a signed “M01/r6” receipt. Neither “r7 delivered” nor “r7 definitely never started” follows: its start and effect are not established. Ask for the first r7 action identifier and then a receipt correlated to the correct room and revision. If the expected effect is visible on the recipient side, an authorized independent observation is still needed.

```mermaid
flowchart TD
    R["B r7 ready"] --> H["r7 reminder consumed"]
    H --> U["r7 start and effect not established"]
    O["M01 / r6 receipt"] --> X["Stale for M02 / r7"]
    X --> U
    U --> A["Look for first r7 action"]
    A --> E["Look for recipient r7 receipt and separate effect evidence"]
```

**Decisive evidence.** A task–revision–action–receipt correlation chain with the expected destination and effect. **Negative controls.** An r6 receipt, a receipt without a correlatable first action, a consumed reminder alone, or revocation after the reminder but before the first action. Do not upgrade the status without evidence or replay when the outcome is uncertain. `test_pending.py::test_recovers_consumed_ready_without_writes` covers inspection after consumption; `test_reprise.py::test_new_human_instruction_and_delayed_event` covers a stale event after withdrawal; `test_criteria.py::test_loss_or_revision_change` covers revision drift. None demonstrates a stopped conversation waking in a live client.

## What we take from AnchorOpt

[AnchorOpt preprint v1, Fig. 1 and §§3.1–3.2](https://arxiv.org/html/2612.25069v1) separates intervention points before generation, before execution, and after execution. For each case, ask: **what signal does this event make observable, what decision does it justify, and what proof is still missing?** A hook provides a call point; a control also includes a signal, decision rule, and feasible operation. Stop here is an end-of-turn event, not an after-every-tool control. AnchorOps is a read-only diagnostic inspired by that distinction, not a reimplementation of the research optimizer or an automatic restart mechanism.
