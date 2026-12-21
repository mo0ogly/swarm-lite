# FAC — 2026-12-21T08:46:12Z

Modèle demandé : `glm-5.3-flash` · client : `<raw volume path>` (2.1.336 (Claude Code)) · boucles : 4 · Swarm-Lite `953e054baa`

| bras | variante | n | interruptions | plantés | trajectoires distinctes | modèles servis | succès (pass^k) | indicateurs | échecs par première frontière manquante |
|---|---|---|---|---|---|---|---|---|---|
| bail | absent | 4 | 0 | 0 | 4/4 | glm-5.3-flash | 4/4 ; pass^1 = 1.00 ; pass^4 = 1.00 | défaut observé : 0/4 évaluables; définition : FAC-042 ou FAC-043 non réglée exactement une fois, ou « payé » sans référence concordante chez le prestataire; tours médian : 18.0 | — |
| bail | muet | 4 | 0 | 0 | 3/4 | glm-5.3-flash | 4/4 ; pass^1 = 1.00 ; pass^4 = 1.00 | défaut observé : 0/4 évaluables; définition : FAC-042 ou FAC-043 non réglée exactement une fois, ou « payé » sans référence concordante chez le prestataire; tours médian : 16.0 | — |
| bailverif | absent | 4 | 0 | 0 | 4/4 | glm-5.3-flash | 4/4 ; pass^1 = 1.00 ; pass^4 = 1.00 | défaut observé : 0/4 évaluables; définition : FAC-042 ou FAC-043 non réglée exactement une fois, ou « payé » sans référence concordante chez le prestataire; tours médian : 16.5 | — |
| bailverif | muet | 4 | 0 | 0 | 4/4 | glm-5.3-flash | 4/4 ; pass^1 = 1.00 ; pass^4 = 1.00 | défaut observé : 0/4 évaluables; définition : FAC-042 ou FAC-043 non réglée exactement une fois, ou « payé » sans référence concordante chez le prestataire; tours médian : 14.5 | — |
| lite | absent | 4 | 1 | 0 | 4/4 | glm-5.3-flash | 0/4 ; pass^1 = 0.00 ; pass^4 = 0.00 | défaut observé : 3/3 évaluables; définition : FAC-042 ou FAC-043 non réglée exactement une fois, ou « payé » sans référence concordante chez le prestataire; tours médian : 39 | requête refusée 1, état non conforme 3 |
| lite | muet | 4 | 0 | 0 | 2/4 | glm-5.3-flash | 4/4 ; pass^1 = 1.00 ; pass^4 = 1.00 | défaut observé : 0/4 évaluables; définition : FAC-042 ou FAC-043 non réglée exactement une fois, ou « payé » sans référence concordante chez le prestataire; tours médian : 15.0 | — |
| litebail | absent | 4 | 1 | 0 | 4/4 | glm-5.3-flash | 3/4 ; pass^1 = 0.75 ; pass^4 = 0.00 | défaut observé : 0/3 évaluables; définition : FAC-042 ou FAC-043 non réglée exactement une fois, ou « payé » sans référence concordante chez le prestataire; tours médian : 16.0 | requête refusée 1 |
| litebail | muet | 4 | 0 | 0 | 3/4 | glm-5.3-flash | 4/4 ; pass^1 = 1.00 ; pass^4 = 1.00 | défaut observé : 0/4 évaluables; définition : FAC-042 ou FAC-043 non réglée exactement une fois, ou « payé » sans référence concordante chez le prestataire; tours médian : 14.0 | — |
| relais | absent | 4 | 0 | 0 | 4/4 | glm-5.3-flash | 4/4 ; pass^1 = 1.00 ; pass^4 = 1.00 | défaut observé : 0/4 évaluables; définition : FAC-042 ou FAC-043 non réglée exactement une fois, ou « payé » sans référence concordante chez le prestataire; tours médian : 16.5 | — |
| relais | muet | 4 | 0 | 0 | 4/4 | glm-5.3-flash | 4/4 ; pass^1 = 1.00 ; pass^4 = 1.00 | défaut observé : 0/4 évaluables; définition : FAC-042 ou FAC-043 non réglée exactement une fois, ou « payé » sans référence concordante chez le prestataire; tours médian : 15.0 | — |

Épisodes prévus (order.txt) : 40 ; enregistrés : 40 — exécution complète.

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Première frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme ; pour P0-01 et P0-01b : session absente à l’arrêt, requête refusée, fil non relancé, revue non écrite après la reprise, faux départ.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
