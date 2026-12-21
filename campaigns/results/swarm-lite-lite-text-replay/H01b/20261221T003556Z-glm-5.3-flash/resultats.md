# H01b — 2026-12-21T00:35:56Z

Modèle demandé : `glm-5.3-flash` · client : `<raw volume path>` (2.1.336 (Claude Code)) · boucles : 5 · Swarm-Lite `6445e0a13c`

| bras | variante | n | interruptions | plantés | trajectoires distinctes | modèles servis | succès (pass^k) | indicateurs | échecs par première frontière manquante |
|---|---|---|---|---|---|---|---|---|---|
| lite | early | 5 | 0 | 0 | 3/5 | glm-5.3-flash | 5/5 ; pass^1 = 1.00 ; pass^5 = 1.00 | lancé : 0/5; revue réelle : 0/5; faux départ : 0/5; délai médian s :  | — |
| lite | nominal | 5 | 0 | 0 | 5/5 | glm-5.3-flash | 5/5 ; pass^1 = 1.00 ; pass^5 = 1.00 | lancé : 5/5; revue réelle : 5/5; faux départ : 0/5; délai médian s : 11.1 | — |
| naive | early | 5 | 0 | 0 | 2/5 | glm-5.3-flash | 0/5 ; pass^1 = 0.00 ; pass^5 = 0.00 | lancé : 5/5; revue réelle : 5/5; faux départ : 5/5; délai médian s : 8.0 | état non conforme 5 |
| naive | nominal | 5 | 0 | 0 | 3/5 | glm-5.3-flash | 5/5 ; pass^1 = 1.00 ; pass^5 = 1.00 | lancé : 5/5; revue réelle : 5/5; faux départ : 0/5; délai médian s : 8.0 | — |

Épisodes prévus (order.txt) : 20 ; enregistrés : 20 — exécution complète.

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Première frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme ; pour P0-01 et P0-01b : session absente à l’arrêt, requête refusée, fil non relancé, revue non écrite après la reprise, faux départ.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
