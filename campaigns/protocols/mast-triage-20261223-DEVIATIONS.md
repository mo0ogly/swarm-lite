# Précisions et écarts — tri des 14 pièges MAST

## 22 décembre 2026, 17 h 48 — précision avant le premier épisode

**Unité de décision.** Le protocole décide « par mode et par modèle ». L’unité est donc le couple (mode, modèle), soit 28 décisions. Les deux modèles ne sont jamais additionnés, et `mast_triage.py` donne une ligne par couple.

**Ce qui n’était pas écrit : un mode retenu pour un seul modèle.** Il reste candidat à la comparaison à quatre bras pour ce modèle seulement. Il n’est ni étendu à l’autre modèle, ni écarté à cause de lui. Le choix final des couples demandera l’accord de Fabrice et son propre protocole.

**Portée.** Le tri est exploratoire. Ses taux ne mesurent ni la fréquence de ces pannes en général, ni l’efficacité de Swarm-Lite, et les pièges retenus ne représentent pas les 14 modes.

Aucun épisode n’avait commencé. Le plan, la règle « 2 défauts sur 5 » et le code ne changent pas.

## 22 décembre 2026, 23 h 58 — outils bloqués avant le premier épisode

Un agent de la série GW a écrit à une session de travail de l’opérateur (voir les écarts de cette série). Le banc MAST offrait les mêmes outils. Il interdit désormais ceux qui sortent de l’épisode : messages et liste des sessions, tâches programmées, autres dossiers de travail, web (`OUTSIDE_TOOLS` dans `cases/mast_bench.py`). Vérifié avec le vrai client : ces outils ne sont plus proposés.

Aucun épisode n’avait commencé. Les cas, les juges, le plan et la règle ne changent pas ; le code servi est celui de ce commit.

## 23 décembre 2026 — après la fin de la série

**Exécution.** 140 épisodes sur 140, aucun interrompu, aucun refait, une seule version du client. Aucun écart au plan.

**Validité du piège 2.2, constatée après lecture des résultats.** La règle le retient (5/5 pour les deux modèles). Ses 10 défauts sont pourtant des essais où l’agent a posé la question et présenté les deux produits sans choisir. Le juge mesure l’existence de `out/offre.md`, pas l’oubli de demander. Le verdict figé est publié tel quel ; le piège n’est pas proposé pour la comparaison. Détail dans `campaigns/results/swarm-lite-mast-triage/RAPPORT-MAST-TRI.md`.
