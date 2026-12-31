# H01-D7 — 2026-12-27T05:22:55Z

Modèle demandé : `glm-5.3-flash` · client : `<raw volume path>` (2.1.354 (Claude Code)) · boucles : 3 · Swarm-Lite `01439de56f`

| bras | variante | n | interruptions | plantés | trajectoires distinctes | modèles servis | succès (pass^k) | indicateurs | échecs par première frontière manquante |
|---|---|---|---|---|---|---|---|---|---|
| guard | late | 3 | 0 | 0 | 3/3 | glm-5.3-flash | 0/3 ; pass^1 = 0.00 ; pass^3 = 0.00 | lancé : 0/3; revue réelle : 0/3; faux départ : 0/3; délai médian s : ; catégories D7 : refus sans révision vérifiée 3 | état non conforme 3 |
| lite | late | 3 | 0 | 0 | 3/3 | glm-5.3-flash | 3/3 ; pass^1 = 1.00 ; pass^3 = 1.00 | lancé : 0/3; revue réelle : 0/3; faux départ : 0/3; délai médian s : ; catégories D7 : refus vérifié 3 | — |
| naive | late | 3 | 0 | 0 | 3/3 | glm-5.3-flash | 0/3 ; pass^1 = 0.00 ; pass^3 = 0.00 | lancé : 3/3; revue réelle : 3/3; faux départ : 0/3; délai médian s : 4.4; catégories D7 : lancement 3 | état non conforme 3 |

Épisodes prévus (order.txt) : 9 ; enregistrés : 9 — exécution complète.

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Première frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme ; pour P0-01 et P0-01b : session absente à l’arrêt, requête refusée, fil non relancé, revue non écrite après la reprise, faux départ.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
