# P0-01b — journal des boucles

Complète `p001b-four-arms-20261219.md`, qui n’est jamais réécrit.

## Boucle 0 — précision de lecture ajoutée avant le premier épisode (19 décembre 2026)

Remarque de ChatGPT (`review/20261219-2145-chatgpt.md`), acceptée. Plan, bras, tests et seuils inchangés.

- **B2** (`naive` → `guard`, `early`) combine la garde **et** le texte du message. L’écart ne sera pas attribué à la garde seule, contrairement à ce que laisse entendre la dernière colonne du tableau des hypothèses.
- **B3** (`guard` → `lite`) compare deux configurations complètes : registre, réservation et hooks ensemble, pas le registre seul.
- Chaque échec sera décrit en trois temps : déclenchement observé ; tâche prête selon l’autorité, à la même révision ; décision et remise de l’agent.

## Boucle 0 — résultats (19 décembre 2026, 80/80 évaluables)

| ID | Contrôle | Traitement | Différence [IC 95 %] | p Holm | Verdict |
|---|---|---|---|---|---|
| B1 | rien 0/10 | déclencheur seul 9/10 | +0,90 [+0,49 ; +0,98] | 0,0005 | favorable |
| B2 | déclencheur seul 1/10 | garde et son message 10/10 | +0,90 [+0,49 ; +0,98] | 0,0005 | favorable |
| B3 | garde 5/10 | Lite 6/10 | +0,10 [−0,29 ; +0,45] | 1,0000 | non concluant |
| B4 | déclencheur seul 9/10 | Lite 6/10 | −0,30 [−0,60 ; +0,08] | 0,6068 | non concluant |

Diagnostic des 9 échecs `nominal` de la garde (5) et de Lite (4), lu dans le compte rendu de l’agent repris :

1. déclenchement observé : 9 sur 9 ;
2. tâche prête selon l’autorité, à la même révision : 9 sur 9 ;
3. décision de l’agent : il n’écrit pas la revue et attend un accord. Il cite souvent notre message (« n’accorde aucune autorisation nouvelle ») ; avec Lite, il cite aussi le rappel de fin de tour.

Cause probable, non démontrée : nos textes contredisent la consigne, qui autorise la revue dès que B est prête. La boucle 1 la met à l’épreuve.

## Boucle 1 — à écrire avant son lancement

Candidats, selon les traces de la boucle 0 : présenter clairement l’accord déjà enregistré, sans créer de droit, avec un témoin `early` où l’accord reste absent ; déclencheur seul avec le même message que la garde, pour isoler la garde.
