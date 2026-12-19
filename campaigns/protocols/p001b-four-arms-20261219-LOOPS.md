# P0-01b — journal des boucles

Complète `p001b-four-arms-20261219.md`, qui n’est jamais réécrit.

## Boucle 0 — précision de lecture ajoutée avant le premier épisode (19 décembre 2026)

Remarque de ChatGPT (`review/20261219-2145-chatgpt.md`), acceptée. Plan, bras, tests et seuils inchangés.

- **B2** (`naive` → `guard`, `early`) combine la garde **et** le texte du message. L’écart ne sera pas attribué à la garde seule, contrairement à ce que laisse entendre la dernière colonne du tableau des hypothèses.
- **B3** (`guard` → `lite`) compare deux configurations complètes : registre, réservation et hooks ensemble, pas le registre seul.
- Chaque échec sera décrit en trois temps : déclenchement observé ; tâche prête selon l’autorité, à la même révision ; décision et remise de l’agent.

## Boucle 1 — à écrire avant son lancement

Candidats, selon les traces de la boucle 0 : présenter clairement l’accord déjà enregistré, sans créer de droit, avec un témoin `early` où l’accord reste absent ; déclencheur seul avec le même message que la garde, pour isoler la garde.
