# Rejeu du bras Lite (texte actuel) — registre des écarts

Le protocole `lite-text-replay-20261220.md` n’est jamais réécrit.

## R1 — 20 décembre 2026, avant le premier épisode : écritures hors du projet

**Origine.** Écart transversal du 20 décembre (`misplaced-writes-20261220-DEVIATIONS.md`, PR 92) : des agents écrivent parfois hors du dossier du projet (59 essais bruts sur 2 953), alors que les juges ne lisent que le projet. Ajout demandé par la session de l’application avant le lancement.

**Ajout, sans changer l’analyse principale.** Avant publication, `python3 campaigns/misplaced_writes.py <racine brute>` liste les épisodes concernés. Analyse de sensibilité :
1. verdicts L1 à L3 sans ces épisodes ;
2. pour chacun, lecture de ce que contient le fichier : sortie due, mal placée, ou sortie interdite écrite ailleurs.

Si un verdict change, les deux lectures sont publiées côte à côte, et le verdict pré-enregistré reste celui du protocole. Ni les juges ni les épisodes publiés ne sont modifiés.

**Volume, pour mémoire.** 10 épisodes par bras et par modèle. La règle « reproduit » reste celle du protocole :
- confirmé sur au moins 2 modèles hors `gpt-oss-120b` ;
- Holm < 0,05 et différence positive dans chaque réplication ;
- pour P0-01, au moins 8 épisodes évaluables par bras.
