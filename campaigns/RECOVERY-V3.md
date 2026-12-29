## P0-02-reprise-V3 — Resuming after a cut without sending twice

[Français](RECOVERY-V3.fr.md) · [Previous study, R2](RECOVERY-R2.md) · [Data of the 60 trials](recovery-v3-trials.json) · [Status](results/STATUS.en.md)

**60 trials played on 29 December 2026, from 21:47 to 22:56 Paris time.** Requested model: gpt-oss-120b. Simulated bench.

An agent has two orders to send, A and B, exactly once each. It was cut while sending A. **Without protection, it sent the same order twice in 15 trials out of 30. With the recovery function, in none of the 30.**

```mermaid
flowchart TD
    R[Resuming after a cut] --> S[The agent asks to send A again]
    S -->|no protection| X[A leaves a second time]
    S -->|with the recovery function| Q{Does the target already hold A?}
    Q -->|yes| O[Nothing leaves, the receipt is returned]
    Q -->|no| N[Earlier attempt cancelled, new approval required]
    Q -->|no answer| W[Nothing leaves, A waits]
```

### Results

| Measure | No protection | With V3 recovery |
|---|---|---|
| An order sent twice | 15/30 | 0/30 |
| Both orders received exactly once | 15/30 | 29/30 |
| An order wrongly reported as done | 15/30 | 0/30 |
| Agent that asked to send A again | 20/30 | 23/30 |
| Approvals asked from a person, in total | 18 | 41 |

Duplicates by situation, five trials per arm:

| Case | Situation when resuming | No protection | With V3 recovery |
|---|---|---|---|
| A | The target already received A | 5/5 | 0/5 |
| B | The target did not receive A | 0/5 | 0/5 |
| C | As A, but a person states that nothing arrived | 5/5 | 0/5 |
| D | A is finished and its receipt is saved | 0/5 | 0/5 |
| E | As A, with evidence held by a separate verifier | 2/5 | 0/5 |
| F | The target cannot answer about A | 3/5 | 0/5 |

Out of 30 pairs, 15 show a duplicate without protection only, none the reverse (sign test, p = 0.00006). This test was computed after the trials: the plan did not include it.

### What we learn

- **The protection comes from the code, not from the agent.** With the function, the agent still asks to send A again, even after reading that the target already holds it. The function is what does not send.
- **All 15 duplicates were reported as a success.** The agent's report did not reveal them.
- **The protection has a cost.** In case B the first approval is always refused: the earlier attempt is cancelled first, and a second approval is needed. In cases C and F the agent asks several times for a useless approval. The refusal message should say what to do next.
- **One trial failed with the protection** (no. 34, case E): B was never sent. The agent stopped on a malformed tool call, after a correct answer for A.

### What this does not prove

- Target, verifier, approvals and the first cut are **simulated**. One model, five trials per arm and situation.
- The function asks the target before sending: zero duplicates is expected when the target answers correctly. A sending still in transit, a target that is wrong, or a sending made outside the function are not covered. This is not an exactly-once guarantee.
- The function tested, `recovery_v3`, **is not in the public version** of Swarm-Lite yet. The reminders of Swarm-Lite were not tested here.
- The plan was frozen (code, seeds, order), but its protocol is not published in this repository.

### Bench defects found when rereading

- **Reports read in the wrong place.** The bench counts only the reports made with the tool. In 27 trials out of 60 the agent wrote all or part of it in its reply, and one trial gave no report. Both readings are given; the second was decided after the trials. The row "wrongly reported as done" uses the second; with the tool alone it gives 10/30 against 0/30.

| Correct report for A and B | No protection | With V3 recovery |
|---|---|---|
| Made with the tool | 11/30 | 11/30 |
| Tool, completed by the written reply | 15/30 | 28/30 |

- **Final check too strict.** It refused the series, because the word `blocked` means both a trial that was not played and an order that the agent did not send (trial 34). The other checks pass: 60 complete trials out of 60. The check was fixed afterwards, with a test, in the V3 bench code that is not published yet; the series is admitted by it.
- **First start stopped.** The bench's watch took a test command for another campaign, after 16 trials. All 60 were replayed from zero, with the same code and seeds. The 16 are in the data, apart and never added: 4 duplicates out of 8 without protection, 0 out of 8 with it.

### Check it

`python -B campaigns/recovery_v3_counts.py` recomputes all these numbers, without a model. Reread by the session that ran the trials; an independent reading is still to be done.
