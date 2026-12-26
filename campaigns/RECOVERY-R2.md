## P0-02-reprise-R2 — Recovering a receipt after interruption

Run `python -B campaigns/recovery_r2.py NEW_DIRECTORY` from the repository root in an approved workspace. Use an unused path under an existing directory. This offline bench needs Python and SQLite. It creates two databases per case and never contacts a real service.

```mermaid
flowchart TD
    A[Authorized operation without local receipt] --> B[Ask recipient]
    B -->|One receipt| C[Save receipt]
    B -->|Confirmed absent| D[Send once]
    D --> E[Ask again]
    E -->|One receipt| C
    E -->|Otherwise| F[Stop for review]
    B -->|Unknown or multiple| F
```

The worker calls [reconcile](../swarm_lite/recovery.py) explicitly. Supply a stable operation ID, a current authoritative lookup, a send function and an idempotent receipt store. Only an empty list authorizes the send step within an already approved operation. A failed send or save requires review. RecoveryError.sent indicates an attempt in this call. Keep exception chains private. A saved receipt lets this worker skip another call.

### Offline protocol

Each fault follows a fresh successful control. Compare the recipient's committed effects with local receipts and exit status after the initial call, two retries, a fresh invocation and a distinct order with identical content. Each phase runs in a new process. Here B names the distinct order, independent of A. It has no dependency role from R1.

| Case | Expected observation |
|---|---|
| before | Exit 73 before sending. The first retry sends once. |
| after | Exit 73 after commit and before saving. Recover the receipt without resending. |
| blind | The deliberately unguarded retry produces two effects. |
| lost | Remove the recovered receipt before the fresh call. One lookup restores it. |
| ambiguous | Seed a second effect. Each retry of A stops with exit 74. |
| silent | No answer on the first retry. Stop with exit 74, then recover when visible. |

Keep phases.jsonl and both stores. Require complete.json and a successful exit after 60 phases. Any mismatch stops the batch. The exercise assumes serial calls and immediate visibility. It does not cover races, delayed effects, agent decisions or distributed exactly-once delivery.

### Agent campaign

All 60 R2 trials finished by 12:10 Paris time on 26 December 2026. Review is pending. No verdict has been published. [Campaign status](results/STATUS.en.md)

#### Original plan

After prior approved batches finish, verify their completion and any holds, pin the revision and rerun the offline checks. Before freezing, connect the agent tool to the same module and verify the actual client without a model. Compare a baseline tool with the reconciliation tool on matched initial states (nominal, before, after, lost, ambiguous, silent). Proposed model gpt-oss-120b, five paired seeds per state, alternating arm order, 60 episodes. Keep the blind duplicate as an offline sensitivity check. Count duplicate and missing effects, unjustified sends during uncertainty, recovered receipts and successful distinct orders separately per arm and state. Preserve incomplete runs separately. No pooling with R1. This proposal starts no jobs.
