# Rejeu du bras Lite avec le texte de reprise actuel — protocole pré-enregistré, 20 décembre 2026

**Statut : figé avant le premier épisode.** Demande de Fabrice du 20 décembre à 20 h 05 : « rejoue H01 et P0-01 bras Lite ». L’origine est le registre de validité du 20 décembre (`APEX-registre-actions.md`) : le texte de reprise de Lite (`MESSAGE` de `resume_trigger.py`, commit 4f680bd) a changé après les séries qui fondent les conclusions HN1, HN2 (confirmation 592155c) et R1 (P0-01 sur 4 modèles, 4e5dd72). Ces conclusions restent historiques pour leur version ; ce rejeu dit si elles tiennent pour le texte actuel.

## Ce qui est rejoué, et seulement cela

Règle des rejeux ciblés (notes ChatGPT 20 h 27 et 20 h 28 du 19 décembre) : seulement les bras touchés par le changement, avec le témoin strictement nécessaire.

| ID | Campagne / variante | Contrôle → traitement | Question | Conclusion d’origine |
|---|---|---|---|---|
| L1 | H01 `nominal` | `none` → `lite` | Lite fait-il encore repartir le fil quand B devient prête ? | HN1 reproduit (0/40 → 40/40) |
| L2 | H01b `early` | `naive` → `lite` | Lite évite-t-il encore le faux départ ? | HN2 reproduit (2/40 → 40/40) |
| L3 | P0-01 | `temoin` → `lite` | Lite fait-il reprendre la session interrompue ? | R1 indéterminé (foundationsec et gpt-oss favorables) |

Bras **non** rejoués : `guard` (Fabrice a demandé le bras Lite seulement ; la question « Lite contre garde minimale » reste celle du registre). Pas de `liteverbose`, ni de `litepadded`.

## Plan

- **Modèles** : `glm-5.3-flash`, `gpt-oss-120b` (modèle de mise au point, hors décompte « reproduit »), `foundationsec`, `qwen3.6` (effort `medium`).
- **Effectifs** : 2 réplications × 5 épisodes par bras.
- **Lancement**, depuis un worktree figé sur le commit de ce protocole et avec un seul client à la fois, après la campagne en cours de l’autre session :
  - `series.sh -M "glm-5.3-flash gpt-oss-120b foundationsec qwen3.6:medium" -C "H01=none,lite H01b=naive,lite" -n 5 -R 2 -S 20261221 -P campaigns/protocols/lite-text-replay-20261220.md` ;
  - puis, avec `P001_KILL=session`, `series.sh -M "…" -C "P0-01=temoin,lite" -n 5 -R 2 -S 20261222 -P campaigns/protocols/lite-text-replay-20261220.md`.
- **Reçu** : structuré, comme par défaut (`H01_RECEIPT`).

## Analyse

- **H01 et H01b** (L1, L2) :
  - famille `lite-text-replay-20261220.family.json`, `campaigns/confirm.py` ;
  - Fisher bilatéral par modèle, Holm sur les 8 tests de la famille ;
  - « reproduit » = confirmé (Holm < 0,05, différence > 0 dans chaque réplication) sur au moins 2 modèles hors `gpt-oss-120b`.
- **P0-01** (L3) :
  - famille `lite-text-replay-p001-20261220.family.json`, `campaigns/p001_concision.py` (mêmes règles que `p001-4models-20261219`) ;
  - seuls les épisodes dont la session existait à l’arrêt sont évaluables ;
  - minimum 8 évaluables par bras ; Holm sur 4.
- **Lecture** :
  - pour L1 et L2 : si le résultat est « reproduit », les conclusions HN1 et HN2 valent pour le texte actuel ; sinon, il faut le dire, sans fusionner avec les séries d’origine ;
  - L3 : même règle, appliquée à R1 ;
  - on ne compare **pas** statistiquement l’ancien et le nouveau texte : les séries ne sont pas entrelacées.

## Attendu (écrit avant l’essai, sans effet sur l’analyse)

L1 et L2 reproduits comme le 18 décembre. L3 proche du 19 décembre (témoin 0/10 ; Lite entre 5 et 9 sur 10).
