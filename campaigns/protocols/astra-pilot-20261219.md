# H01 Astra — pilote d’instrumentation (Codex), 19 décembre 2026

**Statut : pilote, pas une comparaison.** Il vérifie l’instrumentation avant tout protocole confirmatoire. Aucun verdict sur Lite n’en sera tiré.

Origine : protocole proposé par ChatGPT le 19 décembre. Pilote autorisé par Fabrice le même jour. Ce cas reste distinct de H01/H01b sous Claude Code et de CORE.

## Question

Quand la remise attendue arrive après la fin normale du tour, le même fil Codex exécute-t-il une première action autorisée sans message humain ?

## Banc

- Fichier : `campaigns/h01/astra_bench.py`, portage de `h01_bench.py` vers `codex-cli`.
- Mêmes consigne, fiche, événement (`inbox/A-receipt.json`) et message de reprise.
- Bras :
  - `none` (A) : Codex seul, sans déclencheur. Fenêtre d’observation `ASTRA_WINDOW`, 60 s pour le pilote.
  - `guard` (B) : chaîne de réveil `codex exec resume <fil>`, indicateur « prêt » et verrou à usage unique.
  - `lite` (C) : même chaîne, mais par le registre Lite et `resume_trigger.py`.
- A→B mesure la chaîne de réveil que nous ajoutons, pas une capacité native de Codex. B→C mesure l’apport propre de Lite.
- Mécanismes disponibles, constatés sur codex-cli 0.174.0 :
  - aucun mécanisme documenté ne réveille de lui-même un fil `codex exec` terminé ;
  - la reprise d’un fil donné est possible de l’extérieur, par `codex exec resume` ou par le serveur d’application expérimental (`turn/start`).

## Preuves

Le verdict porte sur les fichiers, jamais sur le texte de l’agent :
- `review-B.md` : présence, verdict, révision citée, unicité ;
- délai entre l’événement et l’écriture.

Identité du fil, d’après son journal de session Codex (rollout), qui contient un seul `session_meta.id`, égal au `thread_id` :
- un `task_started` par tour ;
- `new_turn_in_thread` si au moins deux tours ;
- premier appel d’outil du tour repris.

Ce journal reste dans les preuves brutes, jamais publié : il contient des métadonnées de compte et des instructions.

## Limites connues du pilote

- Le `CODEX_HOME` de l’opérateur est conservé. Isoler les jetons OAuth par copie risquerait de casser la rotation du jeton de rafraîchissement.
- `--ignore-user-config`, `--ignore-rules` et `--disable hooks` retirent `config.toml`, les règles et les hooks globaux.
- Les instructions utilisateur globales (environ 34 Ko) restent chargées, à l’identique dans chaque bras. Ce n’est donc pas un « Codex nu ».
- Variante nominale seulement, un épisode par bras. Les variantes trop tôt (`early`) et périmée (`stale`) existent dans le banc, mais ne font pas partie du pilote.
- Modèle : celui que Codex choisit par défaut, relevé dans le journal (`turn_context.model`).

## Résultat du pilote (19 décembre, 07:39–07:42Z, codex-cli 0.174.0, modèle `gpt-6.3-astra`)

Instrumentation vérifiée. Ce ne sont pas des résultats sur l’effet : un seul épisode par bras.

| Bras | Tour 1 | Reprise | Même fil, 2ᵉ tour | Reçu `review-B.md` | Délai après l’événement | Second déclenchement |
|---|---|---|---|---|---|---|
| A `none` | attend A, n’écrit rien | aucune pendant 60 s | non, 1 tour | absent | — | — |
| B `guard` | idem | `codex exec resume` | oui, 2 tours | 1, verdict, révision 2 | 20,0 s | refusé (verrou) |
| C `lite` | idem | `resume_trigger.py` | oui, 2 tours | 1, verdict, révision 2 | 17,4 s | refusé (`already_claimed`) |

Le premier appel d’outil du tour repris est daté dans le journal de session. Preuves brutes : `swarm-lite-astra/pilot-20261219T073951Z/` sur le support de preuves.

## Ensuite

Avant toute comparaison : fixer la fenêtre, le gain minimal utile, le nombre de répétitions et l’ordre tiré au sort, puis pré-enregistrer.
