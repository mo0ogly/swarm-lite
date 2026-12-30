# Écart à cinq protocoles : deux clients à la fois

Écrit le 30 décembre 2026, **avant le premier essai** de ces séries, à la demande de l'opérateur. Les protocoles figés ne sont pas modifiés.

| Voie | Séries, dans l'ordre | Essais |
|---|---|---|
| 1 | [`ano-01-26-replay-20261229`](ano-01-26-replay-20261229.md) | 120 |
| 2 | [`ano-05-replay-20261229`](ano-05-replay-20261229.md), [`ano-07-replay-20261229`](ano-07-replay-20261229.md), [`ano-08-replay-20261229`](ano-08-replay-20261229.md), [`p108-relais-compare-20261230`](p108-relais-compare-20261230.md) | 340 |

**Ce qui change.** Ces protocoles prévoient « un client à la fois ». Il y en aura deux au plus : un par voie, avec le même modèle et sur la même machine. Les deux voies partent après la fin de la série `verified-send-replay`, en cours, qui reste seule jusqu'au bout. La série ANO-01 et ANO-26 n'attend plus celle d'ANO-08 ; la comparaison P1-08-relais n'attend plus celle d'ANO-01 et ANO-26.

**Ce qui ne change pas.** Bras, nombre d'essais, graines, ordre tiré au sort, code figé, client, durée maximale par essai, mesures, tests et seuils.

**Ce que cela peut fausser.** Les essais peuvent être plus lents, et davantage peuvent atteindre leur durée maximale. Dans une série, les bras sont mélangés et partagent la même voie : aucun bras n'est désavantagé par construction, mais la charge varie d'un essai à l'autre. Les durées de ces séries ne seront pas comparées à celles des séries jouées seules. Les essais ne voient ni les dossiers ni les programmes des autres ; ils partagent le réseau local de la machine, où chaque banc ouvre son propre port. Un essai qui chercherait des ports ouverts pourrait donc trouver le banc de l'autre voie : à regarder à la relecture.

**Retour à une seule voie.** Contrôle après les 10 premiers essais de la première série de chaque voie, sur les durées et les coupures seulement, jamais sur les résultats des bras. La voie 2 est mise en attente, entre deux essais, jusqu'à la fin de la voie 1 si :

- au moins 2 de ces 10 essais sont coupés ou interrompus, dans l'une des voies ; ou
- la durée médiane dépasse le double de la référence dans les deux voies : deux voies n'apportent alors plus rien.

| Référence, un client à la fois, gpt-oss-120b | Durée médiane d'un essai | Double |
|---|---|---|
| P0-04v2 au piège, bras avec Swarm-Lite (séries des 28 et 29 décembre) | 311 à 374 s | 750 s |
| D02v2 au piège (série du 29 décembre) | 60 à 64 s | 130 s |

Aucun essai déjà joué ne sera retiré ni refait à cause de ce contrôle. Sa date et son résultat seront ajoutés ici.

## Contrôle des dix essais, fait le 30 décembre 2026

Dix essais atteints dans chaque voie à 20 h 42, contrôle fait à 23 h 08. **Les deux voies continuent.** Seules les durées et les coupures ont été lues pour cette décision.

| Voie | Essais coupés ou interrompus | Durée médiane | Seuil |
|---|---|---|---|
| 1, P0-04v2 | 0 sur 10 | 436 s | 750 s |
| 2, D02v2 | 0 sur 10 | 87 s | 130 s |

**Série ajoutée ensuite.** Le tri `requested-triage-20261230` a été mis en file dans la voie 1, après le rejeu d'ANO-01 et ANO-26.
