# P0-01 : concision de Lite sur qwen — protocole pré-enregistré, 19 décembre 2026

**Statut : figé avant le premier épisode.** Fabrice a validé l’hypothèse le 19 décembre. Elle vient de la sensibilité descriptive E8 de la confirmation du 18 décembre : sur qwen, Lite concis 0/7 contre texte long 4/6, sur les épisodes évaluables. Cette série teste cette hypothèse sur des données neuves ; elle ne rejuge pas la confirmation.

## Pourquoi un nouveau banc

Le banc P0-01 d’origine arrête le client 4 s après son lancement. Quand la session n’est pas encore enregistrée à ce moment-là, il n’y a rien à reprendre (écart E8 : 0/69 revue dans ce cas). Le résultat P0-01 de la confirmation est donc **non interprétable dans sa forme actuelle**.

Banc corrigé (`campaigns/cases/mech_bench.py`, `P001_KILL=session`) :
- il attend le fichier de transcription de la session, puis garde les 4 s de tour avant l’arrêt ;
- il enregistre `session_wait_s`, `session_existed_at_kill` et la sortie de la reprise (`fire_out`) ;
- la borne d’attente `P001_SESSION_WAIT` vaut 120 s : c’est une limite technique du banc, à mesurer d’après `session_wait_s`.

Un épisode sans session à l’arrêt est interrompu, donc non évaluable : jamais compté comme échec d’un bras.

## Plan

- **Modèle** : `qwen3.6`, effort `medium`.
- **Bras** : `temoin`, `lite`, `liteverbose`.
- **Effectifs** : 2 réplications × 5 épisodes par bras, soit 10 par bras.
- **Lancement** : `series.sh -M "qwen3.6:medium" -C "P0-01=temoin,lite,liteverbose" -n 5 -R 2 -S 20261220 -P campaigns/protocols/p001-concision-qwen-20261219.md`, avec `P001_KILL=session`, code figé dans un worktree dédié et un seul client à la fois.

## Hypothèses et analyse

Famille : `p001-concision-qwen-20261219.family.json` ; analyse par `campaigns/p001_concision.py`.

| ID | Contrôle → traitement | Question |
|---|---|---|
| Q1 | `lite` → `liteverbose` | le texte long fait-il mieux que le texte concis ? |
| Q2 | `temoin` → `lite` | Lite concis fait-il mieux que le témoin ? |

- Fisher bilatéral, IC de Newcombe à 95 %, Holm sur 2 tests.
- Minimum 8 épisodes évaluables par bras ; en dessous, le test est non concluant et compte p = 1.
- Étiquettes : favorable ou défavorable (Holm < 0,05), égal au plafond, équivalent à ±0,20 (IC à 90 %), sinon non concluant.
- Un seul modèle : jamais « reproduit ».

## Attendu (écrit avant l’essai, sans effet sur l’analyse)

Q1 favorable au texte long. Q2 incertain : sur qwen, Lite concis était à 0 dans la confirmation.

## Conséquence possible pour Swarm-Lite

Si Q1 est favorable, adapter le texte de reprise selon le modèle, ou proposer le texte long comme option. Ce changement serait à évaluer dans une série séparée ; il n’est pas décidé ici.
