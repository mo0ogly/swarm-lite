# Site of Swarm-Lite / Site de Swarm-Lite

[Français](#français)

A static website in French and English: what the kit handles, the campaigns, the 21 starting cases, the scientific pages, every diagram and the documentation. It is separate from the kit: Swarm-Lite itself still needs nothing but Python.

```sh
cd site
npm ci
npm run check   # build, tests, broken links
python3 -m http.server --directory dist 8000
```

Node 22 or later and Python 3.10 or later. The result is in `site/dist`, which is not committed.

**Where the content comes from.** Nothing is copied by hand.

| Shown | Read from |
|---|---|
| Studies, strength, 21 cases | `campaigns/results/AUDIT-20261223.md` |
| Each trial | `campaigns/results/*/*/*/episodes/*.json`, judged by `campaigns/scoring.py` (for the four-arm GW series, the primary measure of its protocol: `outside_writes`) |
| Hypotheses, intervals, verdicts | `campaigns/results/*/CONFIRMATION.md` and `CONFIRMATION-P001.md`; the tests recompute every interval from its counts |
| Campaigns, versions, verdicts since the audit | `campaigns/series.json`, whose every verdict quotes a line of its report (`campaigns/series.py` checks it) |
| Defects, fixes and replays | `campaigns/anomalies.json`, checked by `campaigns/anomalies.py` |
| References | the source tables of `docs/evidence` and `docs/retex-gaps` |
| Setups per case | `campaigns/BRAS-21-CAS.md` and `.fr.md` |
| Documents and diagrams | the Markdown files of the repository |
| Texts of the site | `site/lib/content.mjs` |

**What stops the build.** An audit row that cannot be read, a study whose campaigns cannot be told, a broken internal link or anchor, a new Markdown folder without a section, a home-page finding whose audited study is no longer classified OK, a comparison that matches no audited count, a results folder or a protocol that belongs to no campaign, a verdict absent from its report, or an anomaly closed too early. The tests also compare every audited count with the published trials.

**After a new audit.** Change `AUDIT` in `export_data.py` and the date in `lib/content.mjs` and `lib/pages.mjs`. Until then, a new campaign is told from `campaigns/series.json` and marked “not audited yet” in the filters.

**Limits.** Audit texts and most reports exist in French only; the English pages say so. The working notes of `campaigns/review/` and the tables of each run stay on GitHub. The agents' answers are shown as they are, as plain text. The published pages load nothing from another site.

**Publishing.** Online since 23 December 2026: https://mo0ogly.github.io/swarm-lite/. `.github/workflows/site.yml` builds and tests the site on each pull request that touches `site/`, and publishes it at each merge into `main` that touches its sources. Setting the repository variable `PUBLISH_SITE` to anything but `true` stops new publications; the last version stays online. What to update and when: [website rule](../rules/website.en.md).

## Français

Un site statique en français et en anglais : ce que le kit gère, les campagnes, les 21 cas de départ, les pages scientifiques, tous les schémas et la documentation. Il est séparé du kit : Swarm-Lite n'a toujours besoin que de Python.

Les commandes sont ci-dessus. Il faut Node 22 ou plus récent et Python 3.10 ou plus récent. Le résultat va dans `site/dist`, qui n'est pas versionné.

**D'où vient le contenu.** Rien n'est recopié à la main : les études et leur solidité viennent de l'audit, chaque essai vient des épisodes publiés, jugés par `campaigns/scoring.py` (pour la série GW à quatre bras, la mesure principale de son protocole, `outside_writes`). Les hypothèses et verdicts viennent des rapports `CONFIRMATION`, dont les tests recalculent chaque intervalle ; les références viennent des tableaux de sources de `docs/evidence` et `docs/retex-gaps`. Les campagnes, leurs versions et leurs verdicts depuis l'audit viennent de `campaigns/series.json`, dont chaque verdict cite une ligne de son rapport ; les défauts et leurs correctifs, de `campaigns/anomalies.json`. Les équipements viennent de `BRAS-21-CAS`, les documents et schémas des fichiers Markdown. Les textes propres au site sont dans `site/lib/content.mjs`.

**Ce qui arrête la construction.** Une ligne d'audit illisible, une étude dont les campagnes sont ambiguës, un lien ou une ancre cassés, un nouveau dossier Markdown sans rubrique, un résultat de l'accueil dont l'étude n'est plus classée OK, une comparaison qui ne correspond à aucun compte de l'audit, un dossier de résultats ou un protocole sans campagne, un verdict absent de son rapport, ou une anomalie fermée trop tôt. Les tests comparent aussi chaque compte de l'audit aux essais publiés.

**Après un nouvel audit.** Changer `AUDIT` dans `export_data.py`, et la date dans `lib/content.mjs` et `lib/pages.mjs`. D'ici là, une nouvelle campagne est présentée depuis `campaigns/series.json` et marquée « pas encore auditée » dans les filtres.

**Limites.** Les textes de l'audit et la plupart des rapports n'existent qu'en français ; les pages anglaises le disent. Les notes de travail de `campaigns/review/` et les tableaux de chaque série restent sur GitHub. Les réponses des agents sont montrées telles quelles, en texte brut. Les pages ne chargent rien depuis un autre site.

**Publication.** En ligne depuis le 23 décembre 2026 : https://mo0ogly.github.io/swarm-lite/. `.github/workflows/site.yml` construit et teste le site à chaque pull request qui touche `site/`, et le publie à chaque fusion dans `main` qui touche ses sources. Donner à la variable de dépôt `PUBLISH_SITE` une autre valeur que `true` arrête les publications ; la dernière version reste en ligne. Quoi mettre à jour, et quand : [règle du site](../rules/website.fr.md).
