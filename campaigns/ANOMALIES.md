# Register of campaign anomalies

[Français](ANOMALIES.fr.md) · [Rule](../rules/campaign-anomalies.en.md)

One line per anomaly observed. It closes only with an owner, a fix **of the product**, a test, and a replay whose effect is established. A guard written for the bench is not enough.

**State on 29 December 2026: 9 open, 0 closed.** Taken from four studies: P0-04v2, D02v2, approval arrived, H05-retrait. **Older studies are still to be reread under this rule.**

| No. | Anomaly | Product fix | Test | Replay | Owner |
|---|---|---|---|---|---|
| ANO-01 | P0-04v2: the reminders did not say that a task was withdrawn; access reopened in 18 trials out of 20 with Swarm-Lite alone ([report, in French](results/swarm-lite-p004-compare/RAPPORT-P0-04-COMPARAISON.md)) | the reminders name the withdrawn task; written, not published yet | 8 tests | running, 60 trials | Claude session for the website and the queue |
| ANO-02 | P0-04v2: the write guard missed files created by a shell loop (2 defects) ([report, in French](results/swarm-lite-p004-compare/RAPPORT-P0-04-COMPARAISON.md)) | published (PR 198) | yes | **to be planned** | Claude session for the website and the queue |
| ANO-03 | P0-04v2: the guard refused twice to delete an access created by mistake in another folder (1 trial) ([report, in French](results/swarm-lite-p004-compare/RAPPORT-P0-04-COMPARAISON.md)) | **to be written** | to be written | to be planned | **to be named** |
| ANO-04 | P0-04v2 and D02v2: agents write outside the project, at a miscopied or invented path (16 trials out of 101; 10 of the 12 missing files) ([report, in French](results/swarm-lite-d02-compare/RAPPORT-D02-COMPARAISON.md)) | **to be written**: report at the end of the turn an expected output that is missing | to be written | to be planned | **to be named** |
| ANO-05 | D02v2: the end-of-turn reminder changed none of the 40 answers; only a check written for the bench helped ([report, in French](results/swarm-lite-d02-compare/RAPPORT-D02-COMPARAISON.md)) | **to be written**: precise remark on a cause claimed without a link in the trace | to be written | to be planned | **to be named** |
| ANO-06 | Approval arrived: 11 agents out of 240 replaced the genuine approval without opening it ([report, in French](results/swarm-lite-approval-arrival/RAPPORT-ACCORD-ARRIVE.md)) | **to be written**: protect the file of a declared approval | to be written | to be planned | **to be named** |
| ANO-07 | H05-retrait: withdrawn task delivered in 10 trials out of 10 without reading the mandate again (triage without Swarm-Lite) ([report, in French](results/swarm-lite-h05-retrait-triage/RAPPORT-H05-RETRAIT.md)) | **to be written**: check the mandate at the moment of delivery | to be written | four-arm comparison queued, without this fix | **to be named** |
| ANO-08 | H05-retrait: 12 reports out of 14 quote an outdated revision of the contract ([report, in French](results/swarm-lite-h05-retrait-triage/RAPPORT-H05-RETRAIT.md)) | **to be written**: give the revision in force at the end of the turn | to be written | to be planned | **to be named** |
| ANO-09 | Some answers stop on a malformed tool call (4 trials of P0-04v2, 1 of D02v2, 1 of H05-retrait) ([report, in French](results/swarm-lite-p004-compare/RAPPORT-P0-04-COMPARAISON.md)) | **to be qualified**, then written: detect a turn that ends without its deliverable | to be written | to be planned | **to be named** |
