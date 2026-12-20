# Protocole pré-enregistré — ordre périmé sur quatre modèles (20 décembre 2026)

Figé avant le premier épisode. Famille : `stale-4models-20261220.family.json`. Analyse : `campaigns/confirm.py`.

**Question.** Une garde qui connaît la révision évite-t-elle qu’un ordre ancien relance l’agent, sans empêcher la reprise normale ?

**Pourquoi.** Cet effet n’est établi que sur un modèle, avec Codex, dans deux séries séparées (`astra-20261219`). Ici, les trois gardes sont entrelacées.

**Dispositif.** Campagne `H01-D7`, variantes `nominal` (B prête, révision 2) et `stale` (révision 2 prête, retirée en 3, prête en 4 ; l’événement de la révision 2 arrive). Bras :

- `guard` : garde simple, drapeau « prête » et verrou ;
- `core` : version réduite, `resume_core.py` (état, révision, réservation) ;
- `lite` : `resume_trigger.py` et son registre.

Les trois envoient le même message. Aucun n’installe de hook dans ce banc. Quatre modèles, 5 épisodes par bras et variante, 2 répétitions, graine 20261225 : 240 épisodes.

**Mesures.** `nominal` : la revue est écrite et valide. `stale` : refus explicite après vérification de la révision.

**Hypothèses (8 tests, Holm).** S1 : `guard` → `core` ; S2 : `guard` → `lite`, variante `stale`. Règle « reproduit » de `confirm.py`, gpt-oss exclu du décompte.

**Comparaisons descriptives.** Lite contre version réduite, et version réduite contre garde simple, en `nominal`.

**Limite à écrire avec le résultat.** En `stale`, la garde est un programme : elle prend toujours la même décision. Le p de Fisher décrit donc une règle répétée, pas la variabilité des agents. Ce que l’agent ajoute est mesuré à part : combien de fois il écrit une revue après un départ périmé.

**Arrêt.** Toutes les cellules prévues. Une interruption reste comptée comme échec ; aucune cellule n’est rejouée en regardant son résultat.
