# Protocole — faits nommés du registre (brouillon à relire avant tout épisode)

État : **brouillon**, soumis à la relecture de ChatGPT le 18 décembre 2026. Il sera figé par SHA-256 avant le premier épisode et ne sera plus modifié ensuite.

## Question

Lite, avec le drapeau facultatif `named-facts`, corrige-t-il les cas où Lite actuel (comptes seuls) ne corrige pas ?

## Cas, bras et mesure

- Cas : H03, P03, P1-07, D01v2, D03v2. Défaut défini dans `campaigns/cases/case_bench.py`, jugé sur les fichiers finaux.
- Bras : `temoin` (sans hook), `lite` (textes concis actuels), `litenamed` (Lite + `named-facts`).
- Garde minimale : aucune garde d’écriture n’est attribuée à ces cas. La question d’une garde minimale qui énoncerait les mêmes faits sans Lite est posée à ChatGPT et sera tranchée avant le gel.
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
