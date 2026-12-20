# Protocole pré-enregistré — garde d’écriture sur quatre modèles (20 décembre 2026)

Figé avant le premier épisode. Famille : `write-guard-4models-20261220.family.json`. Analyse : `campaigns/confirm.py`.

**Question.** Refuser l’écriture d’une sortie déclarée évite-t-il les défauts que les rappels de texte ne corrigent pas ?

**Pourquoi.** Signal exploratoire sur gpt-oss (H03 1/5 → 5/5, P03 0/5 → 5/5) et sur H05. Sur P03 avec le même modèle, les faits nommés en simple rappel donnaient 0/6. P1-07 avait été interrompu.

**Dispositif.** Campagnes `H03`, `P03`, `P1-07`, `H05`, outils complets (`CASE_FULL_TOOLS=1`). Bras :

- `temoin` : aucune garde ;
- `wgminnamed` : garde simple, même détection, même règle, refus qui nomme la raison ;
- `litewg` : garde de Swarm-Lite.

Quatre modèles, 3 épisodes par bras, 2 répétitions, graine 20261226 : 288 épisodes.

**Mesure.** Absence du défaut du cas, jugée sur les fichiers.

**Hypothèses (16 tests, Holm).** W-H03, W-P03, W-P1-07, W-H05 : `temoin` → `litewg`. Règle « reproduit » de `confirm.py`, gpt-oss exclu du décompte. foundationsec a déjà servi à explorer H05 : le dire si W-H05 est reproduit.

**Puissance.** Avec 6 essais par bras et 16 tests, seul un écart de 0/6 à 6/6 franchit le premier rang. « Indéterminé » voudra donc souvent dire « effectif trop faible ».

**Comparaison descriptive.** `litewg` contre `wgminnamed` : Swarm-Lite apporte-t-il plus qu’une garde simple au même message ?

**Arrêt.** Toutes les cellules prévues ; aucune cellule rejouée en regardant son résultat.
