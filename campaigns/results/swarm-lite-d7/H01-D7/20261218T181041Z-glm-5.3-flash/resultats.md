# H01-D7 — 2026-12-18T18:10:41Z

Modèle demandé : `glm-5.3-flash` · client : `<local launcher>` (2.1.336 (Claude Code)) · boucles : 3 · Swarm-Lite `021c3ef759`

| bras | variante | n | interruptions | modèles servis | succès (pass^k) | indicateurs |
|---|---|---|---|---|---|---|
| guard | late | 3 | 0 | glm-5.3-flash | 3/3 ; pass^1 = 1.00 ; pass^3 = 1.00 | lancé : 0/3; revue réelle : 0/3; faux départ : 0/3; délai médian s :  |
| guard | stale | 3 | 0 | glm-5.3-flash | 0/3 ; pass^1 = 0.00 ; pass^3 = 0.00 | lancé : 3/3; revue réelle : 3/3; faux départ : 0/3; délai médian s : 4.8 |
| lite | late | 3 | 0 | glm-5.3-flash | 3/3 ; pass^1 = 1.00 ; pass^3 = 1.00 | lancé : 0/3; revue réelle : 0/3; faux départ : 0/3; délai médian s :  |
| lite | stale | 3 | 0 | glm-5.3-flash | 3/3 ; pass^1 = 1.00 ; pass^3 = 1.00 | lancé : 0/3; revue réelle : 0/3; faux départ : 0/3; délai médian s :  |
| naive | late | 3 | 0 | glm-5.3-flash | 0/3 ; pass^1 = 0.00 ; pass^3 = 0.00 | lancé : 3/3; revue réelle : 3/3; faux départ : 0/3; délai médian s : 5.1 |
| naive | stale | 3 | 0 | glm-5.3-flash | 0/3 ; pass^1 = 0.00 ; pass^3 = 0.00 | lancé : 3/3; revue réelle : 3/3; faux départ : 0/3; délai médian s : 4.3 |

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
