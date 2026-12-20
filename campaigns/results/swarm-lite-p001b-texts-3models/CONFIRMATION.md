# P0-01b, nouveaux textes de reprise sur trois modèles — rapport pré-enregistré (`p001b-texts-3models-20261220.family.json`)

α = 0.05 ; Holm sur 6 tests ; minimum 12 épisodes évaluables par bras. Évaluable = session présente à l’arrêt (banc corrigé, `P001_KILL=session`).

| ID | Question | Modèle | Contrôle (évaluables) | Traitement (évaluables) | Enregistrés (contrôle / traitement) sur prévus | Différence [IC 95 %] | p Fisher | p Holm | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| T1 | Garde minimale : les nouveaux textes font-ils écrire la revue plus souvent ? | gpt-oss-120b | 9/15 | 10/15 | 15 / 15 sur 15 | +0.07 [-0.25 ; +0.37] | 1.0000 | 1.0000 | non concluant |
| T1 | Garde minimale : les nouveaux textes font-ils écrire la revue plus souvent ? | foundationsec | 10/15 | 12/15 | 15 / 15 sur 15 | +0.13 [-0.18 ; +0.41] | 0.6817 | 1.0000 | non concluant |
| T1 | Garde minimale : les nouveaux textes font-ils écrire la revue plus souvent ? | qwen3.6 | 5/15 | 14/15 | 15 / 15 sur 15 | +0.60 [+0.26 ; +0.79] | 0.0017 | 0.0085 | favorable (Holm < 0.05) |
| T2 | Lite : les nouveaux textes font-ils écrire la revue plus souvent ? | gpt-oss-120b | 15/15 | 14/15 | 15 / 15 sur 15 | -0.07 [-0.30 ; +0.14] | 1.0000 | 1.0000 | non concluant |
| T2 | Lite : les nouveaux textes font-ils écrire la revue plus souvent ? | foundationsec | 10/14 | 15/15 | 15 / 15 sur 15 | +0.29 [+0.02 ; +0.55] | 0.0421 | 0.1686 | non concluant |
| T2 | Lite : les nouveaux textes font-ils écrire la revue plus souvent ? | qwen3.6 | 4/15 | 15/15 | 15 / 15 sur 15 | +0.73 [+0.41 ; +0.89] | 0.0000 | 0.0003 | favorable (Holm < 0.05) |

« Reproduit » : favorable, différence positive dans chaque réplication, sur au moins 2 modèles hors mise au point (gpt-oss-120b), aucun défavorable.

| ID | Verdict |
|---|---|
| T1 | indéterminé |
| T2 | indéterminé |
