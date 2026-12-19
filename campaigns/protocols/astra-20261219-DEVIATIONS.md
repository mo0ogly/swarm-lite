# Écarts au protocole H01 Astra du 19 décembre 2026

Chaque écart est daté, motivé, et indique son effet sur l’analyse.

## D1 — critère « cite la révision 2 » trop étroit (19 décembre, après les données)

- **Constat.** Les 6 échecs nominaux (B 2/10, C 4/10) échouent tous sur `review_cites_revision` seul. Les reçus citent la révision sous une autre forme : « concordent sur la version 2 », « indiquent tous deux 2 », « concordent (2) ».
- **Cause.** La liste figée (« r2 », « révision 2 », « revision 2 ») vient de `h01_bench.py`. C’est un défaut du juge, pas de l’agent : même fil, deuxième tour, reçu unique, verdict présent.
- **Traitement.** Le tableau pré-enregistré (`RESULTATS.md`) reste le résultat principal. Une analyse de sensibilité, `astra_analyze.py --sensitivity`, rejuge cette seule citation avec une règle élargie, écrite après avoir vu les données et donc déclarée a posteriori. Ses résultats, sur les mêmes 70 enregistrements, vont dans `SENSIBILITE-D1.md`.
- **Effet.** En nominal, A→B passe de 0/10 contre 8/10 à 0/10 contre 10/10 (favorable dans les deux cas). B→C passe de 8/10 contre 6/10 (non concluant) à 10/10 contre 10/10 (égal au plafond). Early et stale sont inchangés.
- **Suite.** Le même juge est utilisé par H01 sous Claude Code : une vérification de ses enregistrements est en cours, et ses résultats seront rapportés séparément.

## D2 — bras « garde minimale avec révision » (19 décembre, décidé avant ces épisodes)

- **Motif.** Sur l’événement périmé, Lite (10/10) bat la garde « prêt » (0/10). Reste à savoir si la vérification de révision suffit à elle seule. Fabrice a validé ce bras.
- **Ajout.** Bras `guardrev` : la garde minimale relance seulement si la révision prête du producteur est celle de l’événement (2), avec le même verrou unique. 10 épisodes × {nominal, early, stale}, ordre tiré au sort (graine 20261220), même client, même modèle par défaut, code figé dans un worktree dédié.
- **Analyse figée avant l’essai** (`astra_analyze.py --d2`). Les cellules `guard` et `lite` viennent de la comparaison du 19 décembre. Juge de citation v2 (`revision_judge.py`) pour toutes les cellules. 4 tests, Holm (m = 4) :
  1. guardrev contre Lite en nominal ;
  2. guardrev contre Lite en early ;
  3. guardrev contre Lite en stale ;
  4. guard contre guardrev en stale.
- **Attendu.** guardrev égal à Lite partout, au plafond, et favorable contre guard en stale. Un tel résultat rapporterait l’effet de Lite sur ce cas à sa vérification de révision, et non au registre entier.
- **Limite.** Comparaison entre deux séries lancées à des heures différentes. Ce n’est pas un tirage entrelacé avec les bras de la comparaison principale.

## Juge v2 de citation de révision (19 décembre)

`campaigns/h01/revision_judge.py` remplace la liste figée dans `h01_bench.py` et `astra_bench.py`. Les enregistrements portent les deux verdicts :
- `review_cites_revision` : juge v2 ;
- `review_cites_revision_v1` : liste figée.

L’analyse pré-enregistrée de la comparaison du 19 décembre reste sur le juge v1. Sur les 18 enregistrements H01 sous Claude Code qui conservent le texte du reçu, un seul verdict diffère (`naive-late-2`, variante tardive, où écrire est déjà une faute) : aucun verdict de cas ne change dans cette portée.

## D3 — revue du 19 décembre après D2 : comparabilité, juge Astra v1, reçu structuré

- **Verdict D2 rétrogradé en descriptif.** D2 compare `guardrev` à des cellules `guard` et `lite` venues d’une autre série, sous un autre commit (1e15f3e contre 7d7bc4a), sans tirage entrelacé. `astra_analyze.py --d2` compare désormais les manifestes (série, commit, client, modèle servi, mode de reçu). Au moindre écart, il ne produit ni test ni verdict. Nouveau rapport : `d2-20261219/RESULTATS-D3-descriptif.md` ; l’original `RESULTATS.md` est conservé. Lecture retenue : « aucun écart observé » entre `guardrev` et Lite ; « écart observé » entre `guard` et `guardrev` sur l’événement périmé.
- **Décompte par bras.** Chaque rapport liste les épisodes prévus, enregistrés et évaluables, ainsi que les échecs techniques (erreur du tour 1, fil absent, erreur de reprise). Un échec technique n’est jamais compté comme succès ni comme échec. Recompte de la comparaison principale : `RESULTATS-recompte-D3.md`, lignes de verdict identiques à `RESULTATS.md`.
- **Juge v1 d’Astra rétabli à l’identique.** La liste partagée v1 venait de `h01_bench.py` et acceptait « rév. 2 », que la liste d’origine d’Astra n’acceptait pas. `astra_bench.py` utilise désormais `V1_CUES_ASTRA`. Les 70 enregistrements d’origine ne sont pas concernés : ils portent leur propre verdict d’origine.
- **Reçu structuré.** Le juge texte v2 ne sait pas ce que désigne le nombre (« version 2 rejetée, version 4 validée » passe). `ASTRA_RECEIPT=structured` demande un `review-B.json` avec exactement `task`, `revision` (entier), `verdict` et `justification`, jugé par `revision_judge.structured_receipt()`. Contre-exemples testés : révision 4, `"2"` en texte, 20, autre tâche, verdict inconnu, champ en plus, justification vide. À utiliser pour toute nouvelle série ; le mode texte reste celui du 19 décembre.
