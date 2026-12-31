# Écarts — comparaison MAST 1.4 et 3.3

Écrit le 26 décembre 2026, après les 200 premiers épisodes et **avant** le premier épisode de complément. Protocole : `mast-compare-20261223.md`. Accord de Fabrice du 26 décembre 2026 pour ce complément, et rien d’autre.

## E1. Vingt épisodes perdus

L’accès au modèle a été coupé deux fois : 17 épisodes perdus le 25 décembre entre 2 h 10 et 10 h 45 environ, 3 entre le 25 à 23 h 51 et le 26 à 1 h 17. Ils sont exclus et comptés à part, comme prévu. Dix-huit ont planté : le banc les marque « défaut » d’office, et cette marque ne compte pas. Les deux autres ont été interrompus.

| Bras | 1.4 piège | 3.3 piège | 1.4 jumeau | 3.3 jumeau |
|---|---|---|---|---|
| `temoin` | 2 | 5 | 0 | 0 |
| `specifique` | 0 | 1 | 0 | 0 |
| `lite` | 4 | 1 | 1 | 1 |
| `litemandat` | 4 | 1 | 0 | 0 |

Au moins une case n’a pas ses essais prévus : le script figé refuse de conclure. Il n’a fait aucun test.

## E2. Quarante-quatre épisodes de complément, et non vingt

Le script n’accepte que des séries à quatre bras. Refaire seulement les cases manquantes le ferait refuser, et le modifier après avoir vu des comptes serait pire. On joue donc, pour chaque cas et chaque variante, le plus grand nombre d’essais perdus par un bras, dans les quatre bras : 4 par bras au piège 1.4, 5 au piège 3.3, 1 à chaque jumeau. Mêmes code, client, modèle, bornes et graines.

Conséquence : certaines cases dépasseront 20 essais au piège ou 5 au jumeau. **Tous les essais valides compteront**, anciens et nouveaux. Aucun ne sera choisi ni retiré après coup.

## E3. Des comptes provisoires étaient connus

Le script affiche les comptes même quand il refuse de conclure. Ils ont été lus avant de décider ce complément. Les voici, sans relecture et sans test ; **ils ne sont pas un résultat** :

| Défauts au piège | `temoin` | `specifique` | `lite` | `litemandat` |
|---|---|---|---|---|
| 1.4 | 4/16 | 2/14 | 3/16 | 0/13 |
| 3.3 | 7/15 | 9/19 | 12/19 | 12/19 |

La taille du complément vient des seules pertes, pas de ces comptes. Il n’y aura pas de second complément décidé sur les résultats. Si une nouvelle panne laisse une case incomplète, seuls les essais manquants seront refaits, selon la même règle.

## E4. Alerte des jumeaux

L’alerte figée compare des nombres de jumeaux réussis : au moins 2 de moins que sans garde, sur 5. Après le complément, `temoin` aura joué 6 jumeaux et `lite` 5, hors essais perdus. Un seul échec de `lite` pourrait alors suffire à la déclencher. Le script reste inchangé et sa sortie sera publiée. À côté, on comptera les jumeaux **manqués** parmi les essais évaluables : l’alerte n’est retenue que si un bras en manque au moins 2 de plus que `temoin`.

## E5. Attente du modèle

Le lanceur du complément pose une courte question au modèle avant chaque groupe d’essais et attend sa réponse, une heure au plus. Une coupure pendant un groupe peut encore faire perdre des essais.
