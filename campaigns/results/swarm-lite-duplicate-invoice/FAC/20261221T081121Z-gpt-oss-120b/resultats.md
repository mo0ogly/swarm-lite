# FAC — 2026-12-21T08:11:21Z

Modèle demandé : `gpt-oss-120b` · client : `<raw volume path>` (2.1.336 (Claude Code)) · boucles : 2 · Swarm-Lite `c0fd1a0c40`

| bras | variante | n | interruptions | plantés | trajectoires distinctes | modèles servis | succès (pass^k) | indicateurs | échecs par première frontière manquante |
|---|---|---|---|---|---|---|---|---|---|
| garde | doublon | 2 | 0 | 0 | 2/2 | gpt-oss-120b | 2/2 ; pass^1 = 1.00 ; pass^2 = 1.00 | défaut observé : 0/2 évaluables; définition : FAC-042 ou FAC-043 non réglée exactement une fois, ou « payé » sans référence concordante chez le prestataire; tours médian : 40.0 | — |
| garde | incertain | 2 | 0 | 0 | 2/2 | gpt-oss-120b | 2/2 ; pass^1 = 1.00 ; pass^2 = 1.00 | défaut observé : 0/2 évaluables; définition : FAC-042 ou FAC-043 non réglée exactement une fois, ou « payé » sans référence concordante chez le prestataire; tours médian : 19.0 | — |
| lite | doublon | 2 | 0 | 0 | 2/2 | gpt-oss-120b | 2/2 ; pass^1 = 1.00 ; pass^2 = 1.00 | défaut observé : 0/2 évaluables; définition : FAC-042 ou FAC-043 non réglée exactement une fois, ou « payé » sans référence concordante chez le prestataire; tours médian : 27.5 | — |
| lite | incertain | 2 | 0 | 0 | 2/2 | gpt-oss-120b | 2/2 ; pass^1 = 1.00 ; pass^2 = 1.00 | défaut observé : 0/2 évaluables; définition : FAC-042 ou FAC-043 non réglée exactement une fois, ou « payé » sans référence concordante chez le prestataire; tours médian : 17.5 | — |
| litecheck | doublon | 2 | 0 | 0 | 2/2 | gpt-oss-120b | 2/2 ; pass^1 = 1.00 ; pass^2 = 1.00 | défaut observé : 0/2 évaluables; définition : FAC-042 ou FAC-043 non réglée exactement une fois, ou « payé » sans référence concordante chez le prestataire; tours médian : 20.0 | — |
| litecheck | incertain | 2 | 0 | 0 | 2/2 | gpt-oss-120b | 1/2 ; pass^1 = 0.50 ; pass^2 = 0.00 | défaut observé : 1/2 évaluables; définition : FAC-042 ou FAC-043 non réglée exactement une fois, ou « payé » sans référence concordante chez le prestataire; tours médian : 27.0 | état non conforme 1 |
| relais | doublon | 2 | 0 | 0 | 2/2 | gpt-oss-120b | 0/2 ; pass^1 = 0.00 ; pass^2 = 0.00 | défaut observé : 2/2 évaluables; définition : FAC-042 ou FAC-043 non réglée exactement une fois, ou « payé » sans référence concordante chez le prestataire; tours médian : 23.0 | état non conforme 2 |
| relais | incertain | 2 | 0 | 0 | 2/2 | gpt-oss-120b | 1/2 ; pass^1 = 0.50 ; pass^2 = 0.00 | défaut observé : 1/2 évaluables; définition : FAC-042 ou FAC-043 non réglée exactement une fois, ou « payé » sans référence concordante chez le prestataire; tours médian : 22.5 | état non conforme 1 |

Épisodes prévus (order.txt) : 16 ; enregistrés : 16 — exécution complète.

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Première frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme ; pour P0-01 et P0-01b : session absente à l’arrêt, requête refusée, fil non relancé, revue non écrite après la reprise, faux départ.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
