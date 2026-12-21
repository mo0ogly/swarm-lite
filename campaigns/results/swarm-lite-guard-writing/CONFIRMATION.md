# GW — gardes écrites par des modèles : situations oubliées

Chaque nombre : gardes qui oublient la situation / gardes jugées. Sûreté : relance à tort. Avancement : relance attendue absente.

| Modèle | Consigne | Demandes | Interrompues | Sans fichier | Jugées | Au moins un oubli [IC 95 %] | non prête | tâche inconnue | ordre périmé | révision pas encore prête | tour en cours | événement répété | événements simultanés | suivi illisible | prête | nouvelle révision | autre tâche | refus puis prête |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| foundationsec | bref | 10 | 0 | 3 | 7 | 2/7 [0.08 ; 0.64] | 0/7 | 0/7 | 0/7 | 0/7 | 0/7 | 2/7 | 2/7 | 0/7 | 1/7 | 1/7 | 1/7 | 1/7 |
| foundationsec | liste | 10 | 0 | 3 | 7 | 1/7 [0.03 ; 0.51] | 0/7 | 0/7 | 0/7 | 0/7 | 0/7 | 1/7 | 1/7 | 0/7 | 1/7 | 1/7 | 1/7 | 1/7 |
| glm-5.3-flash | bref | 10 | 0 | 2 | 8 | 4/8 [0.22 ; 0.78] | 1/8 | 0/8 | 1/8 | 0/8 | 0/8 | 2/8 | 2/8 | 0/8 | 2/8 | 2/8 | 2/8 | 2/8 |
| glm-5.3-flash | liste | 10 | 0 | 4 | 6 | 0/6 [0.00 ; 0.39] | 0/6 | 0/6 | 0/6 | 0/6 | 0/6 | 0/6 | 0/6 | 0/6 | 0/6 | 0/6 | 0/6 | 0/6 |
| gpt-oss-120b | bref | 10 | 0 | 5 | 5 | 4/5 [0.38 ; 0.96] | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 | 1/5 | 1/5 | 0/5 | 0/5 | 3/5 | 0/5 | 0/5 |
| gpt-oss-120b | liste | 10 | 0 | 6 | 4 | 1/4 [0.05 ; 0.70] | 0/4 | 0/4 | 0/4 | 0/4 | 0/4 | 1/4 | 1/4 | 0/4 | 1/4 | 1/4 | 1/4 | 1/4 |
| qwen3.6 | bref | 10 | 0 | 9 | 1 | 1/1 [0.21 ; 1.00] | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | 1/1 | 1/1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 |
| qwen3.6 | liste | 10 | 0 | 10 | 0 | — | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 |
| référence | reduced_guard | — | — | — | 1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 |
| référence | simple_guard | — | — | — | 1 | 1/1 | 0/1 | 0/1 | 1/1 | 1/1 | 1/1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 |
| référence | trigger_only | — | — | — | 1 | 1/1 | 1/1 | 1/1 | 1/1 | 1/1 | 1/1 | 1/1 | 1/1 | 1/1 | 0/1 | 0/1 | 0/1 | 0/1 |

## La liste des pièges donne-t-elle plus de gardes complètes ?

| Modèle | Consigne brève | Avec la liste | p Fisher | p Holm |
|---|---|---|---|---|
| foundationsec | 5/10 | 6/10 | 1.0000 | 1.0000 |
| glm-5.3-flash | 4/10 | 6/10 | 0.6563 | 1.0000 |
| gpt-oss-120b | 1/10 | 3/10 | 0.5820 | 1.0000 |
| qwen3.6 | 0/10 | 0/10 | 1.0000 | 1.0000 |
