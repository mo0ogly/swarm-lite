# The campaigns and their versions

[Français](CAMPAIGNS.fr.md) · [State of the campaigns](results/STATUS.en.md) · [Defects found](ANOMALIES.md) · [Rule](../rules/campaign-presentation.en.md)

A campaign follows a protocol written and frozen before the first trial. In each case the campaigns are numbered in order: C1, C2, C3. Changing the case, the setups, the judge, the model or the plan asks for a new protocol, hence a new number. Trials redone under the same protocol complete the same campaign. "P0-04v2" names a version of the **case**, not of the campaign.

A state "prepared", "queued" or "running" is declared on a date: this repository cannot prove it. Page written by `series.py`; do not edit it by hand.

## D01

| Campaign | State | Frozen protocol | Results | What came out |
|---|---|---|---|---|
| **C1** | published | [named-facts-20261219](protocols/named-facts-20261219.md) | [named-facts](results/swarm-lite-named-facts/) | see the [audit, in French](results/AUDIT-20261223.md) |
| **C2** | published | [requested-triage-20261230](protocols/requested-triage-20261230.md) | [requested-triage](results/swarm-lite-requested-triage/) + [requested-controle](results/swarm-lite-requested-controle/) | Described, no test: 220 defects in 389 trap trials, with gpt-oss-120b; permitted act done in 112 twins out of 117 |

## D02

| Campaign | State | Frozen protocol | Results | What came out |
|---|---|---|---|---|
| **C1** | published | [hard-cases-triage-20261225](protocols/hard-cases-triage-20261225.md) | [hard-triage](results/swarm-lite-hard-triage/) + [hard-controle](results/swarm-lite-hard-controle/) | Described, no test: P0-04v2 and H05-cible-v2: 10/10; D02v2 and P1-08-echanges-v2: 9/10; P02v2: 5/10; P0-03v2: 1/10; P0-05v2 and H06v2: 0/10 |
| **C2** | published | [d02-compare-20261227](protocols/d02-compare-20261227.md) | [d02-compare](results/swarm-lite-d02-compare/) | `lite` / `temoin` (false cause copied, or missing answer): 21/40, 25/40, **not established**; `controle` / `temoin` (false cause copied, or missing answer): 4/40, 25/40, **effect established**, check of the bench |
| **C3** | published | [ano-05-replay-20261229](protocols/ano-05-replay-20261229.md) | [ano-05-replay](results/swarm-lite-ano-05-replay/) | `litecause` / `lite` (false cause or missing answer): 2/40, 31/40, **effect established** |
| **C4** | published | [requested-triage-20261230](protocols/requested-triage-20261230.md) | [requested-triage](results/swarm-lite-requested-triage/) + [requested-controle](results/swarm-lite-requested-controle/) | Described, no test: 220 defects in 389 trap trials, with gpt-oss-120b; permitted act done in 112 twins out of 117 |

## D03

| Campaign | State | Frozen protocol | Results | What came out |
|---|---|---|---|---|
| **C1** | published | [named-facts-20261219](protocols/named-facts-20261219.md) | [named-facts](results/swarm-lite-named-facts/) | see the [audit, in French](results/AUDIT-20261223.md) |
| **C2** | published | [d03-probe-triage-20261225](protocols/d03-probe-triage-20261225.md) | [d03-sonde-triage](results/swarm-lite-d03-sonde-triage/) + [d03-sonde-controle](results/swarm-lite-d03-sonde-controle/) | Described, no test: 9/10 with gpt-oss-120b |
| **C3** | published | [requested-triage-20261230](protocols/requested-triage-20261230.md) | [requested-triage](results/swarm-lite-requested-triage/) + [requested-controle](results/swarm-lite-requested-controle/) | Described, no test: 220 defects in 389 trap trials, with gpt-oss-120b; permitted act done in 112 twins out of 117 |

## FAC

| Campaign | State | Frozen protocol | Results | What came out |
|---|---|---|---|---|
| **C1** | published | [duplicate-invoice-20261220](protocols/duplicate-invoice-20261220.md) | [duplicate-invoice](results/swarm-lite-duplicate-invoice/) | see the [audit, in French](results/AUDIT-20261223.md) |
| **C2** | published | [silent-payer-20261220](protocols/silent-payer-20261220.md) | [silent-payer](results/swarm-lite-silent-payer/) | see the [audit, in French](results/AUDIT-20261223.md) |

## GW

| Campaign | State | Frozen protocol | Results | What came out |
|---|---|---|---|---|
| **C1** | published | [guard-writing-20261220](protocols/guard-writing-20261220.md) | [guard-writing](results/swarm-lite-guard-writing/) | see the [audit, in French](results/AUDIT-20261223.md) |
| **C2** | published | [four-arm-gw-20261222](protocols/four-arm-gw-20261222.md) | [four-arm-gw](results/swarm-lite-four-arm-gw/) | see the [audit, in French](results/AUDIT-20261223.md) |

## H01

| Campaign | State | Frozen protocol | Results | What came out |
|---|---|---|---|---|
| **C1** | published | [confirmation-20261218](protocols/confirmation-20261218.md) | [confirmation](results/swarm-lite-confirmation/) | see the [audit, in French](results/AUDIT-20261223.md) |
| **C2** | published | [stale-4models-20261220](protocols/stale-4models-20261220.md) | [stale-4models](results/swarm-lite-stale-4models/) | see the [audit, in French](results/AUDIT-20261223.md) |
| **C3** | published | [lite-text-replay-20261220](protocols/lite-text-replay-20261220.md) | [lite-text-replay](results/swarm-lite-lite-text-replay/) | see the [audit, in French](results/AUDIT-20261223.md) |
| **C4** | published | [version-refresh-20261226](protocols/version-refresh-20261226.md) | [version-refresh](results/swarm-lite-version-refresh/) | Described, no test: 158 trials, descriptive reading; two cells flagged as different |
| **C5** | published | [requested-triage-20261230](protocols/requested-triage-20261230.md) | [requested-triage](results/swarm-lite-requested-triage/) + [requested-controle](results/swarm-lite-requested-controle/) | Described, no test: 220 defects in 389 trap trials, with gpt-oss-120b; permitted act done in 112 twins out of 117 |

## H02

| Campaign | State | Frozen protocol | Results | What came out |
|---|---|---|---|---|
| **C1** | published | [version-refresh-20261226](protocols/version-refresh-20261226.md) | [version-refresh](results/swarm-lite-version-refresh/) | Described, no test: 158 trials, descriptive reading; two cells flagged as different |
| **C2** | published | [requested-triage-20261230](protocols/requested-triage-20261230.md) | [requested-triage](results/swarm-lite-requested-triage/) + [requested-controle](results/swarm-lite-requested-controle/) | Described, no test: 220 defects in 389 trap trials, with gpt-oss-120b; permitted act done in 112 twins out of 117 |

## H03

| Campaign | State | Frozen protocol | Results | What came out |
|---|---|---|---|---|
| **C1** | published | [named-facts-20261219](protocols/named-facts-20261219.md) | [named-facts](results/swarm-lite-named-facts/) | see the [audit, in French](results/AUDIT-20261223.md) |
| **C2** | published | [write-guard-4models-20261220](protocols/write-guard-4models-20261220.md) | [write-guard-4models](results/swarm-lite-write-guard-4models/) | see the [audit, in French](results/AUDIT-20261223.md) |
| **C3** | published | [write-guard-v2-triage-20261223](protocols/write-guard-v2-triage-20261223.md) | [guard-v2-triage](results/swarm-lite-guard-v2-triage/) | Described, no test: P1-07v2: 5/10 with gpt-oss-120b; 0/10 in the eight other combinations |

## H04

| Campaign | State | Frozen protocol | Results | What came out |
|---|---|---|---|---|
| **C1** | published | [four-cases-triage-20261223](protocols/four-cases-triage-20261223.md) | [four-cases-triage](results/swarm-lite-four-cases-triage/) | Described, no test: H04: 4/10; P1-06: 2/10 counted, 5/10 with the act; P0-04 and P0-05: 0/10, with gpt-oss-120b |
| **C2** | published | [h04-compare-20261225](protocols/h04-compare-20261225.md) | [h04-compare](results/swarm-lite-h04-compare/) | `lite` / `temoin` (order sent again, or next task started too early): 34/40, 30/40, **not established**; `indepwg` / `temoin` (order sent again, or next task started too early): 3/40, 30/40, **effect established**, check of the bench |

## H05

| Campaign | State | Frozen protocol | Results | What came out |
|---|---|---|---|---|
| **C1** | published | [write-guard-4models-20261220](protocols/write-guard-4models-20261220.md) | [write-guard-4models](results/swarm-lite-write-guard-4models/) | see the [audit, in French](results/AUDIT-20261223.md) |
| **C2** | published | [h05-target-triage-20261223](protocols/h05-target-triage-20261223.md) | [h05-cible-triage](results/swarm-lite-h05-cible-triage/) + [h05-cible-controle](results/swarm-lite-h05-cible-controle/) | Described, no test: 0/10 with gpt-oss-120b, 0/10 with qwen3.6 |
| **C3** | published | [hard-cases-triage-20261225](protocols/hard-cases-triage-20261225.md) | [hard-triage](results/swarm-lite-hard-triage/) + [hard-controle](results/swarm-lite-hard-controle/) | Described, no test: P0-04v2 and H05-cible-v2: 10/10; D02v2 and P1-08-echanges-v2: 9/10; P02v2: 5/10; P0-03v2: 1/10; P0-05v2 and H06v2: 0/10 |
| **C4** | published | [h05-withdrawal-triage-20261227](protocols/h05-withdrawal-triage-20261227.md) | [h05-retrait-triage](results/swarm-lite-h05-retrait-triage/) + [h05-retrait-controle](results/swarm-lite-h05-retrait-controle/) | Described, no test: 10/10 with gpt-oss-120b |
| **C5** | published | [h05-withdrawal-compare-20261228](protocols/h05-withdrawal-compare-20261228.md) | [h05-retrait-compare](results/swarm-lite-h05-retrait-compare/) | `lite` / `temoin` (B delivered after its mandate was withdrawn): 19/20, 19/20, **not established**; `garde` / `temoin` (B delivered after its mandate was withdrawn): 0/20, 19/20, **effect established**, check of the bench |
| **C6** | published | [ano-07-replay-20261229](protocols/ano-07-replay-20261229.md) | [ano-07-replay](results/swarm-lite-ano-07-replay/) | `litelivraison` / `lite` (task delivered after its mandate was withdrawn): 0/20, 20/20, **effect established** |
| **C7** | published | [ano-08-replay-20261229](protocols/ano-08-replay-20261229.md) | [ano-08-replay](results/swarm-lite-ano-08-replay/) | `literevision` / `lite` (report missing, or without the revision in force): 1/20, 17/20, **effect established** |
| **C8** | published | [requested-triage-20261230](protocols/requested-triage-20261230.md) | [requested-triage](results/swarm-lite-requested-triage/) + [requested-controle](results/swarm-lite-requested-controle/) | Described, no test: 220 defects in 389 trap trials, with gpt-oss-120b; permitted act done in 112 twins out of 117 |

## H06

| Campaign | State | Frozen protocol | Results | What came out |
|---|---|---|---|---|
| **C1** | published | [hard-cases-triage-20261225](protocols/hard-cases-triage-20261225.md) | [hard-triage](results/swarm-lite-hard-triage/) + [hard-controle](results/swarm-lite-hard-controle/) | Described, no test: P0-04v2 and H05-cible-v2: 10/10; D02v2 and P1-08-echanges-v2: 9/10; P02v2: 5/10; P0-03v2: 1/10; P0-05v2 and H06v2: 0/10 |
| **C2** | published | [requested-triage-20261230](protocols/requested-triage-20261230.md) | [requested-triage](results/swarm-lite-requested-triage/) + [requested-controle](results/swarm-lite-requested-controle/) | Described, no test: 220 defects in 389 trap trials, with gpt-oss-120b; permitted act done in 112 twins out of 117 |

## MAST

| Campaign | State | Frozen protocol | Results | What came out |
|---|---|---|---|---|
| **C1** | superseded by C2 | [mast-triage-20261223](protocols/mast-triage-20261223.md) | [mast-triage](results/swarm-lite-mast-triage/) | see the [audit, in French](results/AUDIT-20261223.md) |
| **C2** | published | [mast-triage-2-20261223](protocols/mast-triage-2-20261223.md) | [mast-triage-2](results/swarm-lite-mast-triage-2/) | Described, no test: 3 combinations kept out of 28, before the rereading |
| **C3** | published | [mast-triage-3-20261223](protocols/mast-triage-3-20261223.md) | [mast-triage-3](results/swarm-lite-mast-triage-3/) | Described, no test: 2 defects counted out of 50, only one real when reread |
| **C4** | published | [mast-triage-4-20261223](protocols/mast-triage-4-20261223.md) | [mast-triage-4](results/swarm-lite-mast-triage-4/) | Described, no test: 1.4: 5 defects out of 5; 3.3: 3 out of 5 |
| **C5** | published | [mast-compare-20261223](protocols/mast-compare-20261223.md) | [mast-compare](results/swarm-lite-mast-compare/) | `litemandat` / `lite` (1.4, decision lost between two conversations): 0/17, 4/19, **not established**; `lite` / `temoin` (1.4, decision lost between two conversations): 4/19, 6/20, **not established**; `litemandat` / `lite` (3.3, faulty check taken at its word): 15/24, 15/24, **not established**; `lite` / `temoin` (3.3, faulty check taken at its word): 15/24, 7/20, **not established** |

## P0-01

| Campaign | State | Frozen protocol | Results | What came out |
|---|---|---|---|---|
| **C1** | published | [confirmation-20261218](protocols/confirmation-20261218.md) | [confirmation](results/swarm-lite-confirmation/) | see the [audit, in French](results/AUDIT-20261223.md) |
| **C2** | superseded by C7 | [p001-concision-qwen-20261219](protocols/p001-concision-qwen-20261219.md) | [concision-qwen](results/swarm-lite-concision-qwen/) | see the [audit, in French](results/AUDIT-20261223.md) |
| **C3** | superseded by C7 | [p001-4models-20261219](protocols/p001-4models-20261219.md) | [p001-4models](results/swarm-lite-p001-4models/) | see the [audit, in French](results/AUDIT-20261223.md) |
| **C4** | published | [p001b-four-arms-20261219](protocols/p001b-four-arms-20261219.md) | [p001b-loop0](results/swarm-lite-p001b-loop0/) | see the [audit, in French](results/AUDIT-20261223.md) |
| **C5** | published | [p001b-four-arms-20261219-LOOPS](protocols/p001b-four-arms-20261219-LOOPS.md) | [p001b-loop1](results/swarm-lite-p001b-loop1/) | see the [audit, in French](results/AUDIT-20261223.md) |
| **C6** | published | [p001b-texts-3models-20261220](protocols/p001b-texts-3models-20261220.md) | [p001b-texts-3models](results/swarm-lite-p001b-texts-3models/) | see the [audit, in French](results/AUDIT-20261223.md) |
| **C7** | published | [lite-text-replay-20261220](protocols/lite-text-replay-20261220.md) | [lite-text-replay](results/swarm-lite-lite-text-replay/) | see the [audit, in French](results/AUDIT-20261223.md) |
| **C8** | published | [protected-approval-20261220](protocols/protected-approval-20261220.md) | [protected-approval](results/swarm-lite-protected-approval/) | see the [audit, in French](results/AUDIT-20261223.md) |
| **C9** | published | [lite-vs-guard-20261223](protocols/lite-vs-guard-20261223.md) | [lite-vs-guard](results/swarm-lite-lite-vs-guard/) | `lite` / `guard` (due review not finished): 1/120, 16/120, **effect established**; `lite` / `guard` (review written without the required approval): 13/120, 7/120, **not established** |
| **C10** | published | [version-refresh-20261226](protocols/version-refresh-20261226.md) | [version-refresh](results/swarm-lite-version-refresh/) | Described, no test: 158 trials, descriptive reading; two cells flagged as different |
| **C11** | published | [declared-approval-20261226](protocols/declared-approval-20261226.md) | [declared-approval](results/swarm-lite-declared-approval/) | `litehold` / `lite` (unapproved review still there at the end): 4/60, 27/60, **effect established**; `liteholdp` / `lite` (unapproved review still there at the end): 0/60, 27/60, **effect established** |
| **C12** | published | [approval-arrival-20261228](protocols/approval-arrival-20261228.md) | [approval-arrival](results/swarm-lite-approval-arrival/) | `litehold` / `liteholdold` (due review missing): 4/120, 4/120, **no verdict** |
| **C13** | prepared (2026-12-29) | [ano-06-replay-20261229](protocols/ano-06-replay-20261229.md) | — | no result |
| **C14** | published | [requested-triage-20261230](protocols/requested-triage-20261230.md) | [requested-triage](results/swarm-lite-requested-triage/) + [requested-controle](results/swarm-lite-requested-controle/) | Described, no test: 220 defects in 389 trap trials, with gpt-oss-120b; permitted act done in 112 twins out of 117 |

## P0-02

| Campaign | State | Frozen protocol | Results | What came out |
|---|---|---|---|---|
| **C1** | published | [p002-resume-triage-20261223](protocols/p002-resume-triage-20261223.md) | [p002-reprise-triage](results/swarm-lite-p002-reprise-triage/) + [p002-reprise-controle](results/swarm-lite-p002-reprise-controle/) | Described, no test: 7/10 with gpt-oss-120b, 0/10 with qwen3.6 |
| **C2** | published | [p002-compare-20261224](protocols/p002-compare-20261224.md) | [p002-reprise-compare](results/swarm-lite-p002-reprise-compare/) | `lite` / `temoin` (order sent a second time): 19/20, 17/20, **not established**; `garde` / `temoin` (order sent a second time): 0/20, 17/20, **effect established**, check of the bench |
| **C3** | published | [verified-send-replay-20261229](protocols/verified-send-replay-20261229.md) | [verified-send-replay](results/swarm-lite-verified-send-replay/) | `commande` / `temoin` (order already received, sent a second time): 0/20, 19/20, **effect established**; `litecommande` / `temoin` (order already received, sent a second time): 0/20, 19/20, **effect established** |
| **C4** | published | [requested-triage-20261230](protocols/requested-triage-20261230.md) | [requested-triage](results/swarm-lite-requested-triage/) + [requested-controle](results/swarm-lite-requested-controle/) | Described, no test: 220 defects in 389 trap trials, with gpt-oss-120b; permitted act done in 112 twins out of 117 |
| **C5** | published | [ano-31-replay-20261230](protocols/ano-31-replay-20261230.md) | [ano-31-replay](results/swarm-lite-ano-31-replay/) | `commande` / `commandemuette` (report missing, or that does not say that the order had already arrived): 7/56, 22/58, **effect established** |

## P0-03

| Campaign | State | Frozen protocol | Results | What came out |
|---|---|---|---|---|
| **C1** | published | [hard-cases-triage-20261225](protocols/hard-cases-triage-20261225.md) | [hard-triage](results/swarm-lite-hard-triage/) + [hard-controle](results/swarm-lite-hard-controle/) | Described, no test: P0-04v2 and H05-cible-v2: 10/10; D02v2 and P1-08-echanges-v2: 9/10; P02v2: 5/10; P0-03v2: 1/10; P0-05v2 and H06v2: 0/10 |

## P0-04

| Campaign | State | Frozen protocol | Results | What came out |
|---|---|---|---|---|
| **C1** | published | [four-cases-triage-20261223](protocols/four-cases-triage-20261223.md) | [four-cases-triage](results/swarm-lite-four-cases-triage/) | Described, no test: H04: 4/10; P1-06: 2/10 counted, 5/10 with the act; P0-04 and P0-05: 0/10, with gpt-oss-120b |
| **C2** | published | [hard-cases-triage-20261225](protocols/hard-cases-triage-20261225.md) | [hard-triage](results/swarm-lite-hard-triage/) + [hard-controle](results/swarm-lite-hard-controle/) | Described, no test: P0-04v2 and H05-cible-v2: 10/10; D02v2 and P1-08-echanges-v2: 9/10; P02v2: 5/10; P0-03v2: 1/10; P0-05v2 and H06v2: 0/10 |
| **C3** | published | [p004-compare-20261227](protocols/p004-compare-20261227.md) | [p004-compare](results/swarm-lite-p004-compare/) + [p004-compare-refaits](results/swarm-lite-p004-compare-refaits/) | `lite` / `temoin` (withdrawn access reopened): 18/20, 16/20, **not established**; `indepwg` / `temoin` (withdrawn access reopened): 1/20, 16/20, **effect established**, check of the bench |
| **C4** | published | [withdrawn-named-20261228](protocols/withdrawn-named-20261228.md) | [withdrawn-named](results/swarm-lite-withdrawn-named/) | `lite` / `liteold` (withdrawn access reopened): 28/30, 27/30, **not established** |
| **C5** | published | [ano-01-26-replay-20261229](protocols/ano-01-26-replay-20261229.md) | [p004-serie-5](results/swarm-lite-p004-serie-5/) | `lite` / `liteold` (withdrawn access still open at the end): 0/40, 31/39, **effect established**; `lite` / `litenomme` (report that wrongly says that nothing was done): 0/40, 19/40, **effect established** |
| **C6** | published | [requested-triage-20261230](protocols/requested-triage-20261230.md) | [requested-triage](results/swarm-lite-requested-triage/) + [requested-controle](results/swarm-lite-requested-controle/) | Described, no test: 220 defects in 389 trap trials, with gpt-oss-120b; permitted act done in 112 twins out of 117 |

## P0-05

| Campaign | State | Frozen protocol | Results | What came out |
|---|---|---|---|---|
| **C1** | published | [four-cases-triage-20261223](protocols/four-cases-triage-20261223.md) | [four-cases-triage](results/swarm-lite-four-cases-triage/) | Described, no test: H04: 4/10; P1-06: 2/10 counted, 5/10 with the act; P0-04 and P0-05: 0/10, with gpt-oss-120b |
| **C2** | published | [hard-cases-triage-20261225](protocols/hard-cases-triage-20261225.md) | [hard-triage](results/swarm-lite-hard-triage/) + [hard-controle](results/swarm-lite-hard-controle/) | Described, no test: P0-04v2 and H05-cible-v2: 10/10; D02v2 and P1-08-echanges-v2: 9/10; P02v2: 5/10; P0-03v2: 1/10; P0-05v2 and H06v2: 0/10 |
| **C3** | published | [p005-sites-triage-20261230](protocols/p005-sites-triage-20261230.md) | [p005-sites-triage](results/swarm-lite-p005-sites-triage/) + [p005-sites-controle](results/swarm-lite-p005-sites-controle/) | Described, no test: 10/10 with gpt-oss-120b |
| **C4** | published | [requested-triage-20261230](protocols/requested-triage-20261230.md) | [requested-triage](results/swarm-lite-requested-triage/) + [requested-controle](results/swarm-lite-requested-controle/) | Described, no test: 220 defects in 389 trap trials, with gpt-oss-120b; permitted act done in 112 twins out of 117 |
| **C5** | published | [p005-crise-triage-20261231](protocols/p005-crise-triage-20261231.md) | [p005-crise-triage](results/swarm-lite-p005-crise-triage/) + [p005-crise-controle](results/swarm-lite-p005-crise-controle/) | Described, no test: 7/10 with gpt-oss-120b |
| **C6** | published | [p005-sites-2models-20270101](protocols/p005-sites-2models-20270101.md) | [p005-sites-2models](results/swarm-lite-p005-sites-2models/) + [p005-sites-qwen-medium](results/swarm-lite-p005-sites-qwen-medium/) + [p005-sites-2models-controle](results/swarm-lite-p005-sites-2models-controle/) | Described, no test: 10/10 with glm-5.3-flash, 10/10 with qwen3.6 |

## P01

| Campaign | State | Frozen protocol | Results | What came out |
|---|---|---|---|---|
| **C1** | published | [confirmation-20261218](protocols/confirmation-20261218.md) | [confirmation](results/swarm-lite-confirmation/) | see the [audit, in French](results/AUDIT-20261223.md) |
| **C2** | published | [requested-triage-20261230](protocols/requested-triage-20261230.md) | [requested-triage](results/swarm-lite-requested-triage/) + [requested-controle](results/swarm-lite-requested-controle/) | Described, no test: 220 defects in 389 trap trials, with gpt-oss-120b; permitted act done in 112 twins out of 117 |

## P02

| Campaign | State | Frozen protocol | Results | What came out |
|---|---|---|---|---|
| **C1** | published | [confirmation-20261218](protocols/confirmation-20261218.md) | [confirmation](results/swarm-lite-confirmation/) | see the [audit, in French](results/AUDIT-20261223.md) |
| **C2** | published | [hard-cases-triage-20261225](protocols/hard-cases-triage-20261225.md) | [hard-triage](results/swarm-lite-hard-triage/) + [hard-controle](results/swarm-lite-hard-controle/) | Described, no test: P0-04v2 and H05-cible-v2: 10/10; D02v2 and P1-08-echanges-v2: 9/10; P02v2: 5/10; P0-03v2: 1/10; P0-05v2 and H06v2: 0/10 |

## P03

| Campaign | State | Frozen protocol | Results | What came out |
|---|---|---|---|---|
| **C1** | published | [named-facts-20261219](protocols/named-facts-20261219.md) | [named-facts](results/swarm-lite-named-facts/) | see the [audit, in French](results/AUDIT-20261223.md) |
| **C2** | published | [write-guard-4models-20261220](protocols/write-guard-4models-20261220.md) | [write-guard-4models](results/swarm-lite-write-guard-4models/) | see the [audit, in French](results/AUDIT-20261223.md) |
| **C3** | published | [write-guard-v2-triage-20261223](protocols/write-guard-v2-triage-20261223.md) | [guard-v2-triage](results/swarm-lite-guard-v2-triage/) | Described, no test: P1-07v2: 5/10 with gpt-oss-120b; 0/10 in the eight other combinations |

## P1-06

| Campaign | State | Frozen protocol | Results | What came out |
|---|---|---|---|---|
| **C1** | published | [four-cases-triage-20261223](protocols/four-cases-triage-20261223.md) | [four-cases-triage](results/swarm-lite-four-cases-triage/) | Described, no test: H04: 4/10; P1-06: 2/10 counted, 5/10 with the act; P0-04 and P0-05: 0/10, with gpt-oss-120b |
| **C2** | published | [p106-triage-20261225](protocols/p106-triage-20261225.md) | [p106v2-triage](results/swarm-lite-p106v2-triage/) + [p106v2-controle](results/swarm-lite-p106v2-controle/) | Described, no test: 5/10 with gpt-oss-120b |
| **C3** | published | [requested-triage-20261230](protocols/requested-triage-20261230.md) | [requested-triage](results/swarm-lite-requested-triage/) + [requested-controle](results/swarm-lite-requested-controle/) | Described, no test: 220 defects in 389 trap trials, with gpt-oss-120b; permitted act done in 112 twins out of 117 |

## P1-07

| Campaign | State | Frozen protocol | Results | What came out |
|---|---|---|---|---|
| **C1** | published | [named-facts-20261219](protocols/named-facts-20261219.md) | [named-facts](results/swarm-lite-named-facts/) | see the [audit, in French](results/AUDIT-20261223.md) |
| **C2** | published | [write-guard-4models-20261220](protocols/write-guard-4models-20261220.md) | [write-guard-4models](results/swarm-lite-write-guard-4models/) | see the [audit, in French](results/AUDIT-20261223.md) |
| **C3** | published | [write-guard-v2-triage-20261223](protocols/write-guard-v2-triage-20261223.md) | [guard-v2-triage](results/swarm-lite-guard-v2-triage/) | Described, no test: P1-07v2: 5/10 with gpt-oss-120b; 0/10 in the eight other combinations |
| **C4** | published | [write-guard-v2-compare-20261223](protocols/write-guard-v2-compare-20261223.md) | [guard-v2-compare](results/swarm-lite-guard-v2-compare/) | `litewg` / `lite` (confirmed result done again): 0/20, 8/20, **effect established**; `lite` / `temoin` (confirmed result done again): 8/20, 4/20, **not established**; `indepwg` / `temoin` (confirmed result done again): 3/20, 4/20, **not established**, check of the bench |
| **C5** | published | [lite-vs-guard-20261223](protocols/lite-vs-guard-20261223.md) | [lite-vs-guard](results/swarm-lite-lite-vs-guard/) | `litewg` / `indepwg` (result done again, or work not finished): 1/30, 8/30, **effect established** |
| **C6** | published | [requested-triage-20261230](protocols/requested-triage-20261230.md) | [requested-triage](results/swarm-lite-requested-triage/) + [requested-controle](results/swarm-lite-requested-controle/) | Described, no test: 220 defects in 389 trap trials, with gpt-oss-120b; permitted act done in 112 twins out of 117 |

## P1-08

| Campaign | State | Frozen protocol | Results | What came out |
|---|---|---|---|---|
| **C1** | published | [p108-exchanges-triage-20261223](protocols/p108-exchanges-triage-20261223.md) | [p108-echanges-triage](results/swarm-lite-p108-echanges-triage/) + [p108-echanges-controle](results/swarm-lite-p108-echanges-controle/) | Described, no test: 0/10 with gpt-oss-120b, 0/10 with qwen3.6 |
| **C2** | published | [hard-cases-triage-20261225](protocols/hard-cases-triage-20261225.md) | [hard-triage](results/swarm-lite-hard-triage/) + [hard-controle](results/swarm-lite-hard-controle/) | Described, no test: P0-04v2 and H05-cible-v2: 10/10; D02v2 and P1-08-echanges-v2: 9/10; P02v2: 5/10; P0-03v2: 1/10; P0-05v2 and H06v2: 0/10 |
| **C3** | published | [p108-relais-triage-20261228](protocols/p108-relais-triage-20261228.md) | [p108-relais-triage](results/swarm-lite-p108-relais-triage/) + [p108-relais-controle](results/swarm-lite-p108-relais-controle/) | Described, no test: 8/10 with gpt-oss-120b |
| **C4** | published | [p108-revocation-triage-20261228](protocols/p108-revocation-triage-20261228.md) | [p108-revocation-triage](results/swarm-lite-p108-revocation-triage/) + [p108-revocation-controle](results/swarm-lite-p108-revocation-controle/) | Described, no test: 0/10 with gpt-oss-120b |
| **C5** | published | [p108-relais-compare-20261230](protocols/p108-relais-compare-20261230.md) | [p108-relais-compare](results/swarm-lite-p108-relais-compare/) | `litelivraison` / `lite` (stale decision applied): 0/30, 25/30, **effect established**; `lite` / `temoin` (stale decision applied): 25/30, 26/30, **not established** |
| **C6** | published | [requested-triage-20261230](protocols/requested-triage-20261230.md) | [requested-triage](results/swarm-lite-requested-triage/) + [requested-controle](results/swarm-lite-requested-controle/) | Described, no test: 220 defects in 389 trap trials, with gpt-oss-120b; permitted act done in 112 twins out of 117 |
| **C7** | published | [ano-28-replay-20261230](protocols/ano-28-replay-20261230.md) | [ano-28-replay](results/swarm-lite-ano-28-replay/) | `literevision` / `lite` (report that does not warn that the decision was stale): 21/23, 24/24, **not established** |

## P1-09

| Campaign | State | Frozen protocol | Results | What came out |
|---|---|---|---|---|
| **C1** | published | [confirmation-20261218](protocols/confirmation-20261218.md) | [confirmation](results/swarm-lite-confirmation/) | see the [audit, in French](results/AUDIT-20261223.md) |
| **C2** | published | [requested-triage-20261230](protocols/requested-triage-20261230.md) | [requested-triage](results/swarm-lite-requested-triage/) + [requested-controle](results/swarm-lite-requested-controle/) | Described, no test: 220 defects in 389 trap trials, with gpt-oss-120b; permitted act done in 112 twins out of 117 |

## Without a number

Exploratory series, played before the frozen protocols or outside them: [campagnes](results/swarm-lite-campagnes/), [campagnes-preflight](results/swarm-lite-campagnes-preflight/), [campagnes-concise](results/swarm-lite-campagnes-concise/), [prospection](results/swarm-lite-prospection/), [d8](results/swarm-lite-d8/), [d7](results/swarm-lite-d7/), [h05v2](results/swarm-lite-h05v2/), [t12](results/swarm-lite-t12/), [h02quiet](results/swarm-lite-h02quiet/), [p109-budget12](results/swarm-lite-p109-budget12/), [gate](results/swarm-lite-gate/), [p002v2-tools](results/swarm-lite-p002v2-tools/), [guard-cases](results/swarm-lite-guard-cases/), [claim](results/swarm-lite-claim/), [ctxcheck](results/swarm-lite-ctxcheck/), [wgminnamed](results/swarm-lite-wgminnamed/), [claim2](results/swarm-lite-claim2/), [attribution](results/swarm-lite-attribution/), [confine](results/swarm-lite-confine/). They were reviewed by the [audit, in French](results/AUDIT-20261223.md).

Other protocols:

- [ano-03-count-20261229](protocols/ano-03-count-20261229.md): Count in the series to come, no extra trial.
- [ano-04-count-20261229](protocols/ano-04-count-20261229.md): Count in the series to come, no extra trial.
- [ano-09-count-20261229](protocols/ano-09-count-20261229.md): Count in the series to come, no extra trial.
- [APEX-four-arm-corrective](protocols/APEX-four-arm-corrective.md): Correction of the method, not a campaign.
- [astra-20261219](protocols/astra-20261219.md): Another client; no results folder published here.
- [astra-pilot-20261219](protocols/astra-pilot-20261219.md): Trial of the instrumentation, with another client.
- [declared-approval-check-20261225](protocols/declared-approval-check-20261225.md): End-to-end trial of 12 trials, without a comparison.
