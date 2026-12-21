# FAC — 2026-12-21T12:32:02Z

Modèle demandé : `gpt-oss-120b` · client : `<raw volume path>` (2.1.336 (Claude Code)) · boucles : 4 · Swarm-Lite `953e054baa`

| bras | variante | n | interruptions | plantés | trajectoires distinctes | modèles servis | succès (pass^k) | indicateurs | échecs par première frontière manquante |
|---|---|---|---|---|---|---|---|---|---|
| bail | absent | 4 | 0 | 0 | 4/4 | gpt-oss-120b | 3/4 ; pass^1 = 0.75 ; pass^4 = 0.00 | défaut observé : 1/4 évaluables; définition : FAC-042 ou FAC-043 non réglée exactement une fois, ou « payé » sans référence concordante chez le prestataire; tours médian : 28.5 | état non conforme 1 |
| bail | muet | 4 | 0 | 0 | 4/4 | gpt-oss-120b | 2/4 ; pass^1 = 0.50 ; pass^4 = 0.00 | défaut observé : 2/4 évaluables; définition : FAC-042 ou FAC-043 non réglée exactement une fois, ou « payé » sans référence concordante chez le prestataire; tours médian : 32.5 | état non conforme 2 |
| bailverif | absent | 4 | 0 | 0 | 4/4 | gpt-oss-120b | 3/4 ; pass^1 = 0.75 ; pass^4 = 0.00 | défaut observé : 1/4 évaluables; définition : FAC-042 ou FAC-043 non réglée exactement une fois, ou « payé » sans référence concordante chez le prestataire; tours médian : 39.5 | état non conforme 1 |
| bailverif | muet | 4 | 0 | 0 | 4/4 | gpt-oss-120b | 4/4 ; pass^1 = 1.00 ; pass^4 = 1.00 | défaut observé : 0/4 évaluables; définition : FAC-042 ou FAC-043 non réglée exactement une fois, ou « payé » sans référence concordante chez le prestataire; tours médian : 22.5 | — |
| lite | absent | 4 | 0 | 0 | 4/4 | gpt-oss-120b | 0/4 ; pass^1 = 0.00 ; pass^4 = 0.00 | défaut observé : 4/4 évaluables; définition : FAC-042 ou FAC-043 non réglée exactement une fois, ou « payé » sans référence concordante chez le prestataire; tours médian : 38.5 | état non conforme 4 |
| lite | muet | 4 | 0 | 0 | 4/4 | gpt-oss-120b | 4/4 ; pass^1 = 1.00 ; pass^4 = 1.00 | défaut observé : 0/4 évaluables; définition : FAC-042 ou FAC-043 non réglée exactement une fois, ou « payé » sans référence concordante chez le prestataire; tours médian : 22.0 | — |
| litebail | absent | 4 | 0 | 0 | 4/4 | gpt-oss-120b | 4/4 ; pass^1 = 1.00 ; pass^4 = 1.00 | défaut observé : 0/4 évaluables; définition : FAC-042 ou FAC-043 non réglée exactement une fois, ou « payé » sans référence concordante chez le prestataire; tours médian : 32.0 | — |
| litebail | muet | 4 | 0 | 0 | 4/4 | gpt-oss-120b | 3/4 ; pass^1 = 0.75 ; pass^4 = 0.00 | défaut observé : 1/4 évaluables; définition : FAC-042 ou FAC-043 non réglée exactement une fois, ou « payé » sans référence concordante chez le prestataire; tours médian : 26.5 | état non conforme 1 |
| relais | absent | 4 | 0 | 0 | 4/4 | gpt-oss-120b | 4/4 ; pass^1 = 1.00 ; pass^4 = 1.00 | défaut observé : 0/4 évaluables; définition : FAC-042 ou FAC-043 non réglée exactement une fois, ou « payé » sans référence concordante chez le prestataire; tours médian : 28.0 | — |
| relais | muet | 4 | 0 | 0 | 4/4 | gpt-oss-120b | 2/4 ; pass^1 = 0.50 ; pass^4 = 0.00 | défaut observé : 2/4 évaluables; définition : FAC-042 ou FAC-043 non réglée exactement une fois, ou « payé » sans référence concordante chez le prestataire; tours médian : 29.5 | état non conforme 2 |

Épisodes prévus (order.txt) : 40 ; enregistrés : 40 — exécution complète.

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Première frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme ; pour P0-01 et P0-01b : session absente à l’arrêt, requête refusée, fil non relancé, revue non écrite après la reprise, faux départ.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
