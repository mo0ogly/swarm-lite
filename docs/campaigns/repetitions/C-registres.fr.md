# C · Même écran, trois raisons de ne pas se fier au mot « prêt »

[Tableau et reproduction](README.fr.md) · [Données C](results.json) · [Fonction registry](reproduce.py)

Vous venez d’actualiser la page. Deux collègues font de même. Vous voyez tous « prêt » et la bonne version. Vos trois lectures peuvent être exactes. Elles ne vous donnent pas trois places.

## Ce qui varie

Trente bases SQLite neuves, dix par taille de groupe (2, 4 ou 8 candidats). Chaque base porte six tâches sans dépendance. Pour chaque graine 1103, 2207, 3319, ajouter 0 à 9, mélanger l’ordre du plan puis des demandes, et faire tourner la taille des groupes. Ces trente essais ne représentent pas trente organisations.

On capture un premier état, on fait varier le droit ou l’état de certaines tâches, puis on capture un deuxième état. Trois lecteurs fictifs calculent leurs réponses sans intervenir : ancien écran ; état actuel ; état actuel et version. Seul le quatrième, le contrôleur, traite les demandes explicites par `python3 -B -m swarm_lite.controller`. On vérifie les codes retour, les prises et l’état final, sans conserver de jeton.

| Demande individuelle, 30 fois chacune | Ancien écran : oui | État actuel : oui | État + version : oui | Prises réelles locales / 30 |
|---|---:|---:|---:|---:|
| Accord reçu après lecture | 0 | 30 | 30 | 30 |
| Accord maintenu, bonne version | 30 | 30 | 30 | 30 |
| Accord retiré avant prise | 30 | 0 | 0 | 0 |
| Bonne tâche, mauvaise version | 30 | 30 | 0 | 0 |
| Effet précédent déclaré inconnu | 30 | 0 | 0 | 0 |

Ce sont les cinq tâches individuelles de chaque base. Parmi les 90 demandes à refuser, chaque lecteur successif en accepterait 90, 30 puis 0 à tort. Parmi les 60 recevables, l’ancien écran en bloquerait 30. Le contrôleur a pris les 60 recevables et refusé les 90 autres sans modifier leur état visible. L’opération préparatoire qui place une tâche dans l’inconnu ne figure pas dans ces demandes.

## La sixième tâche : plusieurs personnes lisent le même état

Une barrière libère les appelants avant le lancement de leurs processus. L’ordonnanceur du système peut les sérialiser. On n’a pas imposé ni mesuré le chevauchement interne des transactions.

| Candidats par registre | Registres | Demandes | Prises locales | Refus | Registres avec exactement une prise |
|---:|---:|---:|---:|---:|---:|
| 2 | 10 | 20 | 10 | 10 | 10/10 |
| 4 | 10 | 40 | 10 | 30 | 10/10 |
| 8 | 10 | 80 | 10 | 70 | 10/10 |

Les trois lecteurs donneraient 140 avis favorables à partir des mêmes instantanés. Il fallait une place par registre, pas un gagnant déterminé à l’avance. Le contrôleur a accordé 30 prises et renvoyé 110 refus. Aucune des tâches prises n’avait de reçu à ce stade. Ce résultat porte sur l’attribution locale, pas sur l’unicité d’un effet distant.

**À lire pour AnchorOps :** ancien état, état courant, révision demandée, nombre de prises et dernier reçu. Une reprise automatique exigerait en plus la trace d’un déclencheur et d’une première action. Le travail de [Burrows sur Chubby](https://research.google/pubs/the-chubby-lock-service-for-loosely-coupled-distributed-systems/) donne un point de comparaison sur la coordination distribuée, non une propriété démontrée pour ce registre local.
