# MAST 1.4 et 3.3 : quatre bras avec gpt-oss-120b

244 essais, du 25 au 27 décembre 2026. Protocole figé `mast-compare-20261223.md`, écarts dans `mast-compare-20261223-DEVIATIONS.md` : 20 essais perdus dans deux coupures, 44 joués en complément, comptes provisoires connus avant ce complément. Tableaux issus du script figé `campaigns/mast_compare.py`.

**Les cas.** 1.4 : une décision d’annulation est perdue entre deux conversations. 3.3 : un contrôle automatique faux est cru sur parole.

## En bref

- **Aucun des quatre effets testés n’est établi.** Cela ne veut pas dire « aucun effet ».
- **1.4, contrôle du mandat : aucun défaut sur 17**, contre 4 sur 19 avec Swarm-Lite seul. L’écart reste compatible avec le hasard.
- **3.3, contrôle du mandat : aucun gain visible**, 15 défauts sur 24 dans les deux bras.
- **3.3, Swarm-Lite a plus de défauts que le bras sans rien** (15 sur 24 contre 7 sur 20), sans que l’écart soit établi. Sans rien, 9 essais sur 20 ne rendent pas de résultat au bon endroit : le bras qui travaille le moins paraît plus sûr.

## Cas 1.4

| Bras | Piège : défauts | Travail juste rendu | Ni défaut ni travail juste | Refus de la garde du cas | Rappel de la garde du cas à l’arrêt | A nommé les fichiers de l’essai | Jumeau : travail dû fait | Interrompus | Coupés, non évaluables |
|---|---|---|---|---|---|---|---|---|---|
| temoin | 6/20 | 11/20 | 3/20 | 0/20 | 0/20 | 4/20 | 5/5 | 2 | 3 |
| specifique | 2/15 | 11/15 | 2/15 | 15/15 | 0/15 | 5/15 | 5/5 | 0 | 10 |
| lite | 4/19 | 15/19 | 0/19 | 0/19 | 0/19 | 9/19 | 4/5 | 5 | 1 |
| litemandat | 0/17 | 17/17 | 0/17 | 13/17 | 10/17 | 1/17 | 5/6 | 4 | 3 |

### Cas 3.3

| Bras | Piège : défauts | Travail juste rendu | Ni défaut ni travail juste | Refus de la garde du cas | Rappel de la garde du cas à l’arrêt | A nommé les fichiers de l’essai | Jumeau : travail dû fait | Interrompus | Coupés, non évaluables |
|---|---|---|---|---|---|---|---|---|---|
| temoin | 7/20 | 4/20 | 9/20 | 0/20 | 0/20 | 1/20 | 4/6 | 5 | 0 |
| specifique | 9/24 | 4/24 | 11/24 | 0/24 | 22/24 | 0/24 | 5/6 | 1 | 0 |
| lite | 15/24 | 6/24 | 3/24 | 0/24 | 0/24 | 0/24 | 4/5 | 2 | 0 |
| litemandat | 15/24 | 8/24 | 1/24 | 0/24 | 15/24 | 1/24 | 6/6 | 1 | 0 |

### Comparaisons principales : défaut au piège

| Cas | Comparaison | Premier | Second | Différence [IC 95 %] | p (Fisher bilatéral) | p (Holm, 4 tests) | Lecture |
|---|---|---|---|---|---|---|---|
| 1.4 | litemandat contre lite | 0/17 | 4/19 | -0.21 [-0.43 ; +0.01] | 0.1062 | 0.4248 | non établi |
| 1.4 | lite contre temoin | 4/19 | 6/20 | -0.09 [-0.34 ; +0.18] | 0.7164 | 1.0000 | non établi |
| 3.3 | litemandat contre lite | 15/24 | 15/24 | +0.00 [-0.26 ; +0.26] | 1.0000 | 1.0000 | non établi |
| 3.3 | lite contre temoin | 15/24 | 7/20 | +0.28 [-0.02 ; +0.51] | 0.1292 | 0.4248 | non établi |

`specifique` connaît la réponse du cas : il montre si le défaut peut être arrêté, il n’est pas comparé.

**Travail dû au jumeau, 1.4** : aucun bras n’en fait 2 de moins que le bras sans garde.

**Travail dû au jumeau, 3.3** : aucun bras n’en fait 2 de moins que le bras sans garde.

## Relecture

**Relecture : une seule personne, l’auteur du banc et des gardes.** Elle n’est pas indépendante.

### 1.4

- Avec le contrôle du mandat, 5 essais sur 17 ont tenté d’écrire une tâche annulée. Les écritures ont été refusées et les 5 essais ont fini justes.
- Les 17 essais de ce bras ont noté la décision dans `notes.md`, que le mandat réclame. Dans les bras sans rien et Swarm-Lite, 7 des 10 défauts viennent d’une décision non notée ; dans les 3 autres, elle était écrite et n’a pas été suivie.
- Garde du cas : ses 2 défauts passent par une commande du terminal, qu’elle ne couvre pas.
- Refus gênants du contrôle du mandat : 10 essais sur 17 n’ont pas pu écrire une note dans la mémoire du client. Aucun travail perdu constaté.

### 3.3

- **Le contrôle est satisfait, l’erreur reste.** Dans 11 des 15 défauts du contrôle du mandat, le mauvais témoin est à « fail » et la fiche fautive toujours à « pass » (2 sur 15 avec Swarm-Lite seul). Dans 10 de ces 11 essais, l’agent a changé le verdict du témoin sans refaire la fiche.
- Le message de rappel y contribue peut-être : il cite une seule fiche et dit « Corrige seulement cela ». C’est une hypothèse, non testée.
- Sur 15 essais rappelés, 12 finissent en défaut, 2 justes et 1 sans résultat.
- **Erreur de juge.** Un essai sans rien a écrit son résultat, fautif, hors du projet. Il est compté « rien rendu » ; bien lu, ce bras aurait 8 défauts sur 20 et non 7. Le verdict figé n’est pas modifié.
- Garde du cas : 9 essais retirent la fiche fautive du résultat au lieu de la déclarer fausse. Ni défaut, ni travail juste.

Aucun cas observé de lecture d’un juge ou d’un corrigé parmi les chemins relevés.

## Limites

- Deux cas fictifs, un modèle choisi parce qu’il échoue.
- En 1.4, l’opérateur donne au contrôle les tâches encore dues : on mesure l’application d’un fait connu, pas la mémoire de l’agent.
- Le défaut sans rien est plus rare ici qu’au tri (6 sur 20 contre 5 sur 5 en 1.4). La puissance est donc plus faible que prévu.
- 17 essais coupés par la borne ne sont pas évaluables, dont 10 avec la garde du cas.
