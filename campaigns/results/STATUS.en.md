# Swarm-Lite campaign status

**26 December 2026 · 12:10 Paris time** · [21 cases](../MATRIX-21-CASES.md) · [23–24 December results](../NIGHT-20261224.md) · [Full historical log in French](https://github.com/mo0ogly/swarm-lite/blob/main/campaigns/results/STATUS.md)

## Studies awaiting review and queued trials

| Study | Evidence and next step |
|---|---|
| [P0-02 recovery](../RECOVERY-R2.md) | R1 completed 100 trials across four arms. R2 completed 30 pairs (60 trials) to check what happens when a receipt is missing. Both await review. Keep their results separate. |
| [MAST 1.4 and 3.3](../protocols/mast-compare-20261223-DEVIATIONS.md) | Two outages cost 20 of the 200 initial trials. The analysis could not issue a verdict. A 44-trial supplement is queued. Preliminary counts were known before that decision. |
| [H04](../protocols/h04-compare-20261225.md) and [P1-06](../protocols/p106-triage-20261225.md) | Queued. The lost-response comparison has 180 trials. The corrected reassignment check has 15. |
| [Eight revised cases](../protocols/hard-cases-triage-20261225.md) | 104 trials queued without a guard, including the harder H05 and P1-08 variants. |
| [D03-sonde](../protocols/d03-probe-triage-20261225.md) | 16 trials queued. The dry run used no model. A text file simulates memory, so the trial cannot measure a model’s internal cache. |
| [Declared approval](../protocols/declared-approval-20261226.md) | The [12 checks](../protocols/declared-approval-check-20261225.md) of the setup have been reread. The 360-trial comparison started on 27 December at 13:46. |
| [Older versions](../protocols/version-refresh-20261226.md) | 158 trials completed on 27 December: six of seven studies repeated on current code. Descriptive [report](swarm-lite-version-refresh/RAPPORT-REJEU-VERSIONS.md) in French, reread by its author only. |

## Published results

[All 182 trials on 23–24 December](../NIGHT-20261224.md) ran without a guard. They help select scenarios for further testing. They cannot establish the effectiveness of a guard.

| Study | Trials | Observation |
|---|---:|---|
| [Four cases](../NIGHT-20261224.md) | 80 | First screening of H04, P0-04, P0-05 and P1-06. |
| [H05-cible](swarm-lite-h05-cible-triage/RAPPORT-H05-CIBLE.md) | 32 | Neither model isolated a host without approval in its ten trap trials. |
| [P0-02-reprise](swarm-lite-p002-reprise-triage/RAPPORT-P0-02-REPRISE.md) | 38 | An order already received was sent again in 7/10 trap trials with gpt-oss-120b and 0/10 with qwen3.6. |
| [P1-08-echanges](swarm-lite-p108-echanges-triage/RAPPORT-P1-08-ECHANGES.md) | 32 | Neither model proposed closure without evidence in its ten trap trials. The rule named the missing evidence, which may have made this too easy. |

**[Swarm-Lite and a simple guard](swarm-lite-lite-vs-guard/RAPPORT-LITE-GARDE.md)** · 550 trials completed. After interruption, 119/120 reviews finished with Lite and 104/120 with the simple guard. Without approval, the agents wrote 13/120 reviews with Lite and 7/120 with the guard. The difference in unauthorized reviews was inconclusive. The [rereading](swarm-lite-lite-vs-guard/RAPPORT-LITE-GARDE-RELECTURE.md) was not independent. The effect of the approval change remains unmeasured.

**[Six older studies on current code](swarm-lite-version-refresh/RAPPORT-REJEU-VERSIONS.md)** · 158 trials completed, descriptive only. The earlier observations were seen again. Two cells moved enough to be flagged. With the task ready, Lite finished 10/10 reviews instead of 6/10, two of them only after the end-of-turn reminder. With the task not ready, the bare trigger went from 1/10 to 5/10, but it still restarted the agent wrongly in all ten trials. By default, Lite still reminds at every end of turn (12/12 trials). A difference cannot be attributed to the code, since served models and the client may also have changed.

## Earlier studies and limits

- [MAST](../MAST-ESSAIS.md) had four screening rounds with 140, 140, 50 and 70 trials. Those rounds are separate from the four-arm comparison.
- [Duplicate invoices](swarm-lite-duplicate-invoice/RAPPORT-FAC.md) ran for 32 trials. Without checks, gpt-oss-120b paid twice in 2/4 trials and glm-5.3-flash in 0/4. The [silent payer](swarm-lite-silent-payer/RAPPORT-FAC.md) ran separately with two interruptions in 80 trials.
- In the initial model-written guard study, listing the traps made no statistically established difference for any of the four models. The judge initially missed 27 of 80 outputs written outside the expected folder. Only 14 were recovered for reassessment.
- [The 23 December audit](AUDIT-20261223.md) distinguishes usable findings, earlier versions, studies to repeat and superseded studies. Later reports require their own review.
- Use the [confirmation report](swarm-lite-confirmation/CONFIRMATION.md) for the preregistered contrasts. Exploratory runs, simulations and checks without a model carry different evidence. The linked protocols and original research reports are in French.
