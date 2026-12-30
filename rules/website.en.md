# Keep the website up to date

[Français](website.fr.md) · [Website](https://mo0ogly.github.io/swarm-lite/en/) · [Build the website](../site/README.md)

The public website is built from this repository. **Every merge into `main` that touches its sources publishes it again.** A merged mistake therefore becomes public.

Before each build, push or pull request, ask: **does this change alter what the website shows or claims?**

## Updated by itself

Documents, diagrams, protocols, campaign results, comparisons of the `CONFIRMATION` reports. The [dashboard](every-scenario-campaign.en.md) is counted from these same files. Only check that the site builds.

## To be edited by hand, in the same pull request

| Change | To review |
|---|---|
| Part added, removed, or whose behaviour changes | `COMPONENTS` in `site/lib/content.mjs` |
| A campaign prepared, queued, started, published or superseded | `campaigns/series.json`, see the [presentation rule](campaign-presentation.en.md); a test fails for a folder or a protocol in no campaign |
| An anomaly opened, fixed, replayed or closed | `campaigns/anomalies.json` |
| New campaign arm | `ARMS`, and `ROLES` if it is used to compare |
| First measurement of a part announced as unmeasured | the sentence of that part; a test fails as long as it stays |
| New MAST series | the sentence on the MAST traps, function `cases` of `site/lib/pages.mjs`; a test fails |
| New audit | `AUDIT` in `site/export_data.py`, and its date in the pages |
| Study quoted on the home page reclassified | `FINDINGS`; the build stops |
| Verdict on Swarm-Lite against a simple guard | the text of the “Hypotheses and verdicts” page in `site/lib/science.mjs` |
| Method, statistics or limits | `site/lib/science.mjs` |
| New folder of documents | `SECTIONS` in `site/lib/docs.mjs`; the build stops |

Always edit French and English together.

## Check

```sh
cd site && npm ci && npm run check
```

This command builds the site, looks for broken links and runs its tests. Without Node, say so in the pull request: the check remains to be done.

After the merge, check that the “Website” workflow is green and that the page concerned is up to date online. If it fails, the previous version stays online: fix it, without bypassing the check.

## What never goes on the website

Name or address of an internal service, local path, identifier, private log, unpublished manuscript. Read the added content before pushing: removing it later does not erase the copies.

If nothing needs to change, write one line in the pull request: “Website: nothing to change”. This rule grants no right to merge.
