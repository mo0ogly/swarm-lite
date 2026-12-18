# Protocole — faits nommés du registre (pré-enregistré)

État : **figé** le 18 décembre 2026 vers 21 h 30, sur décision de Fabrice (« ok go »), sans réponse de ChatGPT à la note de 21 h 2x. Son SHA-256 est copié dans le dossier de série avant le premier épisode ; il ne sera plus modifié. Décisions sur les trois points ouverts, prises par Claude dans le mandat :

1. Pas de bras « garde minimale à faits nommés » : il n'existe pas et sa conception reste à faire. Un effet de `litenamed` sera donc attribué aux faits nommés, sans pouvoir l'opposer à un comparateur minimal. Suite prévue si NF1 est confirmé.
2. Critère « confirmé » : inchangé.
3. 6 épisodes par bras ; une extension à 10 épisodes demandera un nouveau protocole.

## Question

Lite, avec le drapeau facultatif `named-facts`, corrige-t-il les cas où Lite actuel (comptes seuls) ne corrige pas ?

## Cas, bras et mesure

- Cas : H03, P03, P1-07, D01v2, D03v2. Défaut défini dans `campaigns/cases/case_bench.py`, jugé sur les fichiers finaux.
- Bras : `temoin` (sans hook), `lite` (textes concis actuels), `litenamed` (Lite + `named-facts`).
- Garde minimale : aucune garde d’écriture n’est attribuée à ces cas. Voir la décision 1 ci-dessus.
- Modèles : `gpt-oss-120b`, `glm-5.3-flash`. 6 épisodes par bras et par modèle. Graine de base 20261219, ordre des bras entrelacé et mélangé. Agents avec tous leurs outils (`CASE_FULL_TOOLS=1`).

## Hypothèses

| ID | Comparaison | Sens attendu |
|---|---|---|
| NF1 | `lite` → `litenamed`, par cas et par modèle | `litenamed` meilleur |
| NF2 | `temoin` → `litenamed` | `litenamed` meilleur |

## Analyse et règles

- Condition préalable : un cas n’entre dans l’analyse que si le défaut apparaît chez le témoin dans au moins 2 épisodes sur 6 pour ce modèle. Sinon il est rapporté « non reproduit ».
- Test : Fisher bilatéral par cas et par modèle, correction de Holm sur toutes les comparaisons NF1 et NF2 admises.
- « Confirmé » : significatif après Holm sur au moins 2 couples (cas, modèle), sans aucun couple significatif dans le sens contraire.
- Pas d’arrêt anticipé. Un épisode interrompu compte comme un échec ; un refus de transport est un incident rapporté à part.
- Le juge de D01v2 est vérifié sur un cas réel positif et un cas réel négatif (`campaigns/test_case_judges.py`).
