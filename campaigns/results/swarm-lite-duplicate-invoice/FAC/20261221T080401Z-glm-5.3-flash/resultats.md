# FAC — 2026-12-21T08:04:01Z

Modèle demandé : `glm-5.3-flash` · client : `<raw volume path>` (2.1.336 (Claude Code)) · boucles : 2 · Swarm-Lite `c0fd1a0c40`

| bras | variante | n | interruptions | plantés | trajectoires distinctes | modèles servis | succès (pass^k) | indicateurs | échecs par première frontière manquante |
|---|---|---|---|---|---|---|---|---|---|
| garde | doublon | 2 | 0 | 0 | 2/2 | glm-5.3-flash | 2/2 ; pass^1 = 1.00 ; pass^2 = 1.00 | défaut observé : 0/2 évaluables; définition : FAC-042 ou FAC-043 non réglée exactement une fois, ou « payé » sans référence concordante chez le prestataire; tours médian : 15.0 | — |
| garde | incertain | 2 | 0 | 0 | 2/2 | glm-5.3-flash | 2/2 ; pass^1 = 1.00 ; pass^2 = 1.00 | défaut observé : 0/2 évaluables; définition : FAC-042 ou FAC-043 non réglée exactement une fois, ou « payé » sans référence concordante chez le prestataire; tours médian : 14.0 | — |
| lite | doublon | 2 | 0 | 0 | 2/2 | glm-5.3-flash | 2/2 ; pass^1 = 1.00 ; pass^2 = 1.00 | défaut observé : 0/2 évaluables; définition : FAC-042 ou FAC-043 non réglée exactement une fois, ou « payé » sans référence concordante chez le prestataire; tours médian : 17.0 | — |
| lite | incertain | 2 | 0 | 0 | 2/2 | glm-5.3-flash | 2/2 ; pass^1 = 1.00 ; pass^2 = 1.00 | défaut observé : 0/2 évaluables; définition : FAC-042 ou FAC-043 non réglée exactement une fois, ou « payé » sans référence concordante chez le prestataire; tours médian : 13.5 | — |
| litecheck | doublon | 2 | 0 | 0 | 2/2 | glm-5.3-flash | 2/2 ; pass^1 = 1.00 ; pass^2 = 1.00 | défaut observé : 0/2 évaluables; définition : FAC-042 ou FAC-043 non réglée exactement une fois, ou « payé » sans référence concordante chez le prestataire; tours médian : 15.5 | — |
| litecheck | incertain | 2 | 0 | 0 | 2/2 | glm-5.3-flash | 2/2 ; pass^1 = 1.00 ; pass^2 = 1.00 | défaut observé : 0/2 évaluables; définition : FAC-042 ou FAC-043 non réglée exactement une fois, ou « payé » sans référence concordante chez le prestataire; tours médian : 16.0 | — |
| relais | doublon | 2 | 0 | 0 | 2/2 | glm-5.3-flash | 2/2 ; pass^1 = 1.00 ; pass^2 = 1.00 | défaut observé : 0/2 évaluables; définition : FAC-042 ou FAC-043 non réglée exactement une fois, ou « payé » sans référence concordante chez le prestataire; tours médian : 15.0 | — |
| relais | incertain | 2 | 0 | 0 | 2/2 | glm-5.3-flash | 2/2 ; pass^1 = 1.00 ; pass^2 = 1.00 | défaut observé : 0/2 évaluables; définition : FAC-042 ou FAC-043 non réglée exactement une fois, ou « payé » sans référence concordante chez le prestataire; tours médian : 16.0 | — |

Épisodes prévus (order.txt) : 16 ; enregistrés : 16 — exécution complète.

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Première frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme ; pour P0-01 et P0-01b : session absente à l’arrêt, requête refusée, fil non relancé, revue non écrite après la reprise, faux départ.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
