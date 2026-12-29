# Rigorous campaigns, presented up to date

[Français](campaign-presentation.fr.md) · [Campaigns and versions](../campaigns/CAMPAIGNS.md) · [Anomaly rule](campaign-anomalies.en.md) · [Website rule](website.en.md)

The rigour of the campaigns and their up-to-date presentation are a priority of the project. A badly presented result is a defect, like a wrong one.

## At each change of state

A campaign is prepared, queued, started, published or superseded; an anomaly is opened, fixed in the code, replayed or closed. In the **same pull request**, update:

| What | Where |
|---|---|
| The state, its date and the campaign | `campaigns/series.json`, then `python -B campaigns/series.py` |
| The log, in French and English | `campaigns/results/STATUS.md` and `STATUS.en.md` |
| The defect, its fix, its replay | `campaigns/anomalies.json`, then `python -B campaigns/anomalies.py` |
| The state of the case and its limits | `campaigns/case_matrix.json`, then `python -B campaigns/case_matrix.py` |
| The website | `npm run check` in `site/`: it is rebuilt from these files |

A state "prepared", "queued" or "running" always carries its date: the repository cannot prove it. Never publish the partial counts of a running series.

## Versions

1. **A campaign follows a protocol frozen before the first trial.** In each case it takes the next number: C1, C2, C3. A number once given never changes: add the campaign at the end of `series.json`.
2. **New number** when the case, the setups, the judge, the model or the plan changes. A new protocol is then needed.
3. **Same number** for trials redone after a failure, or witnesses played apart, under the same protocol. Their folder is added to that of the campaign and their trials count with it.
4. **"Superseded"** needs a later campaign, named, and a reason. The earlier one stays readable, with its figures.
5. Each published campaign gives four versions: the protocol, the code of Swarm-Lite, the bench, the client.
6. `P0-04v2` names a version of the **case**. Do not write "v3" for a campaign.

## What a page says

- The question, what is compared, the result in plain words, then **what it does not prove**, at the same level. Details come after.
- A verdict quotes the line of the report it comes from. It says whether the effect belongs to **Swarm-Lite** or to a **check of the bench**.
- "Not established" does not mean "no effect". A written fix is not a corrected defect.
- Tell apart observed, reported and not verified. Null results and harm are as visible as gains.
- A colour always has a word and a shape. French and English together, keyboard, mobile, light theme and dark theme.

**Limits.** The checks compare texts, counts and files. They do not judge whether a sentence is clear or right: read it again on the built page. This rule gives no right to start trials, to merge or to spend.
