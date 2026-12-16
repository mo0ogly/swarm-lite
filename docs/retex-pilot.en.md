# Mock-pilot retrospective: three cases and their control tests

[RETEX navigator](retex-lab.en.md) · [Execution and audit appendix](test-map.en.md)

[Back to the workshop](retex-lab.en.md) · [Français](retex-pilot.fr.md)

**Fictitious example.** Task A produces an inventory of classroom demonstration cards. Task B uses that inventory to prepare a printable handout. The task identifier, revision, approval and receipt reference belong to the same decision. Compare three separate things: an exclusive local reservation, a first useful action at the worker, and the receiving side’s receipt for the same revision. Keep final acceptance human.

These are two different bodies of evidence. The 16 December mock pilot was a historical Python bench with disposable processes. The commands below run the current candidate's local controller and fixtures, not that pilot. They do not restart an authenticated client. The controller does not start a worker or verify what its receipt claims.

<a name="case-p01"></a>

## P1 · Two claims after A ends

**P01 · Scope :** Portable demo: one claim; no external effect shown.

**Historical observation.** A fictitious A process ended; two concurrent requests contended for B. The bench logged one B reservation, one first action and one receipt. Final approval remained human.

```mermaid
sequenceDiagram
    participant A as Fictitious A
    participant P as Mock pilot
    participant W as Fictitious B
    participant H as Human reviewer
    A->>P: A ends with accepted input for B
    par first candidate
        P->>P: Attempt reservation B
    and second candidate
        P->>P: Attempt reservation B
    end
    Note over P: One reservation only
    P->>W: Winner starts the synthetic task
    W-->>P: First useful action observed
    W-->>P: Receipt for B
    P-->>H: Separate reservation, action and receipt
```

**Current controls.** In `test_concurrent_claim_and_persistence`, eight simultaneous CLI calls yield one claim and seven refusals, and reinitialization cannot erase that claim. In `test_explicit_approval_dependency_revision_and_receipt`, B cannot claim before A's receipt, and A cannot complete with a blank receipt, another revision or a wrong token. The live example shows the same dependency gate in the local ledger. A successful claim or envelope generation **must not** be graded as the first worker action; the current tests do not observe a worker action.

<a name="case-p02"></a>

## P2 · Mandate withdrawn and outcome uncertain

**P02 · Scope :** Separate portable checks: revocation and uncertainty.

**Historical observation.** The grouped check recorded no replay with withdrawn authority or uncertain effect. Consider two possible histories for the handout: the operator cancelled B before any claim, or B might already have produced a handout before its acknowledgement vanished. Neither history authorizes a second action.

```mermaid
flowchart TD
    S["Request a fresh attempt at B"] --> G{"What is established?"}
    G --> R["Approval revoked before claim"]
    G --> U["Prior outcome uncertain"]
    R --> N["Refuse a new claim"]
    U --> C["Reconcile same-revision evidence"]
    C --> N
    N --> H["Human reviews what is missing"]
```

**Current controls.** `test_revocation_logged_and_refused_after_claim` proves that revoking unclaimed approval prevents a subsequent claim and is recorded; revoking after claim is refused and does not undo work. `test_unknown_does_not_retry_or_unlock_dependents` proves that uncertainty keeps successors blocked and rejects both reclaim and a late completion on that entry. A fresh approved task without any uncertain prior claim is the positive counterpart; never use it to bypass the uncertain history. The tests cover these different local states separately, not the combined historical experiment.

<a name="case-p03"></a>

## P3 · Receipt exists but reservation history is uncertain

**P03 · Scope :** Portable: no replay; envelope ≠ delivery.

**Historical observation.** The grouped check kept the existing receipt and uncertain reservation separate and did not replay B. Example: the receiver has a reference for handout B revision 1, but the coordinator lacks a reliable reservation log. Keep the receipt and reconcile it; do not reconstruct a reservation merely to make the chronology look complete.

```mermaid
flowchart TD
    R["Recipient receipt B r1 exists"] --> M["Match task and revision"]
    C["Reservation trace incomplete"] --> M
    M --> D{"Enough evidence to resolve both?"}
    D -->|No| Q["Keep reservation unknown; no replay"]
    D -->|Yes| E["Document each evidence source separately"]
    E --> H["Human reviews; no new run inferred"]
    Q --> H
```

**Current controls and gap.** `test_worker_envelope_and_structured_receipt` rejects a wrong task, wrong revision, wrong token, repeated acceptance and a new envelope after completion; the stored receipt stays stable. `test_explicit_approval_dependency_revision_and_receipt` rejects replacing an existing receipt. These tests cover the normal, known-claim path. The current controller cannot import or independently authenticate an orphan receipt when the prior reservation cannot be proven. Preserve it as evidence outside the controller and escalate; do not treat `accept` as a reconciliation tool for an unknown claim.

## Run the available analogues

From the repository root of the controlled-kit candidate, not an earlier checkout that only includes the JSONL reader:

```sh
python -B examples/controlled_run.py
python -B examples/compare_interventions.py --json
python -B -m unittest discover -s tests -p test_controller.py -v
```

Use a supported interpreter (Python 3.10+; use `python3` if needed). The examples use disposable ledgers and synthetic data; use neither client logs nor real work. The comparative example pairs refusal and admission for missing approval, missing dependency receipt, uncertain prior claim and revision mismatch. Pass means the expected state or rejection appeared; it is not an external effect, production compatibility, a measured gain, or proof of autonomous restart.
