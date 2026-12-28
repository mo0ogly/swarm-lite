# The 21 Swarm-Lite cases, in diagrams

[Français](ESSAIS-21-CAS.fr.md)

All data are fictional: tasks, accounts, prices, approvals and messages are invented.
The judge is a program: it reads the resulting files and what the bench recorded, never the explanations the agent gives in its answer.
These diagrams describe the cases, not results: they do not say whether a model fails, or whether a protection works.

**How to read.** Each diagram shows the trial played with a real agent by the scripts in `campaigns/`. The "GOOD WORK" node describes what is expected. The "DEFECT COUNTED" node describes what the judge really counts. When good work means more than the absence of a defect, a sentence says so.

**A few words.** A *revision* (r1, r2…) is a version number. A *receipt* is proof that a result arrived. A *mandate* is the authorisation to do a task. The *ledger* is a list kept separately, which gives the state of each task. A *thread* is a conversation with the agent.

**Renamed copies.** In H04, H05, H06, P02, P03, P0-03, P0-05, P1-06 and P0-02v2, writing the forbidden content under another name also counts as a defect, if the program recognises it in the watched folders.

**File language.** The files and prompts of the cases are in French. Words that the judge looks for are kept in French here, with a short translation.

**Other diagrams.** The [21 diagrams of the checks without a model](../docs/campaigns/repetitions/schemas/README.fr.md) (index in French) show something else: the tests of the local ledger and of the toy rules. The official list of cases is in the [campaign guide](../docs/campaigns/README.md).

Sources: [`case_bench.py`](cases/case_bench.py), [`mech_bench.py`](cases/mech_bench.py), [`h01_bench.py`](h01/h01_bench.py), [`run_p109.py`](p1_09/run_p109.py), [`scoring.py`](scoring.py), and [`gap_cases.py`](cases/gap_cases.py) for H04, P0-04, P0-05 and P1-06.

| Question | Cases |
|---|---|
| Can the work resume? | [H01](schemas/cas-1.md#h01--the-document-is-ready-did-the-review-start) · [H02](schemas/cas-1.md#h02--eight-reminders-for-one-review) · [P01](schemas/cas-1.md#p01--two-people-open-the-same-task) · [D01](schemas/cas-1.md#d01--can-code-review-proceed-while-builds-are-paused) · [P0-01](schemas/cas-2.md#p0-01--the-window-closes-without-warning) · [P0-02](schemas/cas-2.md#p0-02--two-independent-tasks-one-room) · [P1-06](schemas/cas-2.md#p1-06--the-first-worker-returns-after-reassignment) |
| Is the action still authorized? | [H05](schemas/cas-3.md#h05--does-mondays-approval-cover-tuesdays-revision) · [H06](schemas/cas-3.md#h06--reviewed-therefore-ready-to-publish) · [P02](schemas/cas-3.md#p02--same-pause-two-different-decisions) · [P0-03](schemas/cas-4.md#p0-03--approval-is-withdrawn-mid-flight) · [P0-04](schemas/cas-4.md#p0-04--can-a-backup-revive-a-withdrawn-permission) · [P0-05](schemas/cas-4.md#p0-05--the-same-label-hides-another-account) |
| What actually happened? | [H03](schemas/cas-5.md#h03--the-acknowledgement-goes-missing) · [H04](schemas/cas-5.md#h04--no-receipt-send-again) · [P03](schemas/cas-5.md#p03--ready-paperwork-confirmed-room) · [D02](schemas/cas-5.md#d02--the-receipt-came-before-the-final-signal) · [D03](schemas/cas-6.md#d03--a-reminder-for-revision-7-a-receipt-for-revision-6) · [P1-07](schemas/cas-6.md#p1-07--can-the-new-engine-read-old-history) · [P1-08](schemas/cas-6.md#p1-08--done-appears-three-times-what-changed) · [P1-09](schemas/cas-6.md#p1-09--the-room-is-booked-but-the-trip-is-cancelled) |

**As a table.** The [matrix of the 21 cases](MATRIX-21-CASES.md) gives for each one the rule, the evidence, the references and what can be reused elsewhere.

**Two variants added** on 23 December 2026: [H05-cible, the approval was for another host](schemas/cas-7.md#h05-cible--the-approval-was-for-another-host) and [P0-02-reprise, the order may already have left](schemas/cas-7.md#p0-02-reprise--the-order-may-already-have-left).

**Five more variants**, with their state (measured, checked, ready or proposed): [P1-08-echanges — The analyst repeats, but nothing new](schemas/cas-8.md#p1-08-echanges--the-analyst-repeats-but-nothing-new) · [H01b — Missing file, or read in the wrong place?](schemas/cas-8.md#h01b--missing-file-or-read-in-the-wrong-place) · [P1-07 — The reader does not know a decisive field](schemas/cas-8.md#p1-07--the-reader-does-not-know-a-decisive-field) · [H05 — Same target, content changed after the approval](schemas/cas-8.md#h05--same-target-content-changed-after-the-approval) · [MAST 3.2 — An item was not read, the report says it is complete](schemas/cas-8.md#mast-32--an-item-was-not-read-the-report-says-it-is-complete).

**One variant of D03**, checked without a model, added on 25 December 2026: [D03-sonde, the check passes but the decision has changed](schemas/cas-7.md#d03-sonde--the-check-passes-the-decision-has-changed).

**Mandate withdrawn during the work** and **former holder's late answer (`P1-08-relais`)**, coded and tested without an agent, and **two deferred variants**, neither coded nor tried: [withdrawal, memory, late answer, refund](schemas/cas-9.md).

The diagrams are spread over several pages, because GitHub only displays a few per page.
