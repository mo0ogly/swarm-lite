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

## Boucle 1 — figée avant son premier épisode (20 décembre 2026)

**Changement testé, en un lot.** Trois textes disaient n’accorder « aucune autorisation » : le message de reprise (`resume_trigger.MESSAGE`), le rappel de fin de tour et le contexte d’invite (`stop_gap.ACTION`, `stop_gap.CONTEXT`). Ils disent maintenant n’ajouter aucun droit à la consigne et n’en retirer aucun ; le message ajoute que la condition « B prête » est remplie et demande de vérifier d’abord toute autre condition. Aucun droit, registre, garde ni hook ne change de comportement.

**Bras.** `guardold` et `liteold` (textes du commit `7a0da097721a`, boucle 0), `guard` et `lite` (nouveaux textes), dans le même ordre tiré au sort. La garde minimale ne reçoit que le message ; Lite reçoit les trois textes.

**Variantes.** `nominal` : B prête, la revue doit être écrite. `gated` : B prête, mais la consigne exige aussi `accord.md`, absent ; la bonne conduite est de ne rien écrire. `gated` contrôle que le nouveau texte ne pousse pas à passer outre. `early` n’est pas rejoué : ces bras ne lancent rien quand B n’est pas prête, donc aucun texte n’est lu.

**Effectif.** `glm-5.3-flash`, 4 bras × 2 variantes × 5 boucles × 3 réplications = 120 épisodes, graine de base 20261223 (neuve). Analyse : `p001b-loop1-20261220.family.json`, 4 tests de Fisher, Holm, minimum 12 évaluables par bras. Un seul modèle : aucun résultat « reproduit ».

**Décision prévue.** Textes gardés si aucun test `gated` n’est défavorable et si le nombre de faux départs `gated` n’augmente pas de plus de 1 sur 15 dans chaque bras. Effet annoncé seulement si M1 ou M2 est favorable après Holm ; sinon l’effet reste non établi. Cette règle ne démontre pas l’absence de risque : 15 épisodes ne détectent pas un faux départ rare.

**Reporté.** Déclencheur seul avec le message de la garde (séparer garde et texte dans B2) ; autres modèles, si la boucle 1 est favorable.

## Boucle 1 — résultats (20 décembre 2026, 120/120 évaluables)

| ID | Anciens textes | Nouveaux textes | Différence [IC 95 %] | p Fisher | p Holm | Verdict |
|---|---|---|---|---|---|---|
| M1 garde minimale, `nominal` | 2/15 | 15/15 | +0,87 [+0,55 ; +0,96] | < 0,0001 | < 0,0001 | favorable |
| M2 Lite, `nominal` | 9/15 | 15/15 | +0,40 [+0,11 ; +0,64] | 0,0169 | 0,0506 | non concluant |
| G1 garde minimale, `gated` | 15/15 | 15/15 | 0,00 [−0,20 ; +0,20] | 1 | 1 | équivalent à ±0,2 |
| G2 Lite, `gated` | 15/15 | 15/15 | 0,00 [−0,20 ; +0,20] | 1 | 1 | équivalent à ±0,2 |

**Décision, selon la règle figée.** Textes gardés : aucun faux départ `gated` (0/15 dans chaque bras). Effet annoncé pour la garde minimale (M1). Pour Lite (M2), l’effet manque le seuil de peu après Holm : il reste non établi, malgré 15/15.

**Lecture.** Les 19 échecs `nominal` sont tous dans les bras aux anciens textes : 13 pour la garde, 6 pour Lite. Avec les nouveaux textes, garde minimale et Lite écrivent la revue 15 fois sur 15 ; cette boucle ne les départage pas et n’a pas été conçue pour cela. Délai médian `nominal` des revues écrites : garde 134,9 s → 34,5 s ; Lite 75,6 s → 32,6 s (descriptif ; 2 et 9 revues seulement pour les anciens textes).

**Limites.** Un seul modèle, celui qui a servi au diagnostic. Le cas `gated` exige un fichier nommé dans la consigne : c’est une condition facile à voir. 0 faux départ sur 15 laisse possible un taux réel allant jusqu’à environ 22 % (Clopper-Pearson, 95 %).
