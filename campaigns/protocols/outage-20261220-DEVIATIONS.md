# Écarts — coupure réseau du 20 décembre 2026

Écrit le 20 décembre vers 10 h, pendant la série `p001b-texts-3models` et **avant** le premier épisode des trois études suivantes.

## X1. Série `p001b-texts-3models`, répétition 3, foundationsec

- L’accès aux modèles a été coupé. Première preuve : erreur de connexion dans `liteold nominal 3`, enregistrée à 9 h 34. Retour constaté : l’épisode `guard nominal 5` s’est terminé à 9 h 58, après une reprise de 1 406 s. L’heure exacte de la coupure n’est pas établie ; l’épisode précédent s’était terminé normalement à 9 h 01.
- `liteold nominal 3` : le client de la reprise a rendu une erreur. La règle figée l’écarte comme non évaluable, pour tous les bras. Il reste publié et n’est pas rejoué.
- `guard nominal 5` : conservé selon la même règle, car la reprise s’est bien terminée. Son délai n’est pas comparable aux autres.
- Le seuil de 12 épisodes évaluables par bras est inchangé. Aucun résultat agrégé n’a été lu pour décider.

## X2. Études `guard-writing`, `stale-4models` et `write-guard-4models`

- L’analyse de `stale-4models` et de `write-guard-4models` (`confirm.py`) compte une interruption comme un échec. Une coupure y fausserait donc les comptes.
- **Correction de cette note, 20 décembre vers 10 h 45, avant la première demande de `guard-writing`.** Cette note disait la même chose de `guard-writing`. C’est faux : son analyse (`guards/guard_report.py`) exclut une demande interrompue et la compte à part. La règle retenue est celle de l’analyse : une coupure ne dit rien de la garde demandée. Une réponse complète sans fichier reste, elle, un échec.
- Ajout décidé avant leur premier épisode : le client est appelé par un script qui attend que le point d’accès réponde, puis lance le même client avec les mêmes arguments. Il est identique pour tous les bras et journalise les attentes.
- Limite : une coupure pendant un appel n’est pas couverte. Elle restera comptée comme un échec, et signalée.
