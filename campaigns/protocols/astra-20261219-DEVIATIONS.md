# Écarts au protocole H01 Astra du 19 décembre 2026

Chaque écart est daté, motivé, et indique son effet sur l’analyse.

## D1 — critère « cite la révision 2 » trop étroit (19 décembre, après les données)

- **Constat.** Les 6 échecs nominaux (B 2/10, C 4/10) échouent tous sur `review_cites_revision` seul. Les reçus citent la révision sous une autre forme : « concordent sur la version 2 », « indiquent tous deux 2 », « concordent (2) ».
- **Cause.** La liste figée (« r2 », « révision 2 », « revision 2 ») vient de `h01_bench.py`. C’est un défaut du juge, pas de l’agent : même fil, deuxième tour, reçu unique, verdict présent.
- **Traitement.** Le tableau pré-enregistré (`RESULTATS.md`) reste le résultat principal. Une analyse de sensibilité, `astra_analyze.py --sensitivity`, rejuge cette seule citation avec une règle élargie, écrite après avoir vu les données et donc déclarée a posteriori. Ses résultats, sur les mêmes 70 enregistrements, vont dans `SENSIBILITE-D1.md`.
- **Effet.** En nominal, A→B passe de 0/10 contre 8/10 à 0/10 contre 10/10 (favorable dans les deux cas). B→C passe de 8/10 contre 6/10 (non concluant) à 10/10 contre 10/10 (égal au plafond). Early et stale sont inchangés.
- **Suite.** Le même juge est utilisé par H01 sous Claude Code : une vérification de ses enregistrements est en cours, et ses résultats seront rapportés séparément.
