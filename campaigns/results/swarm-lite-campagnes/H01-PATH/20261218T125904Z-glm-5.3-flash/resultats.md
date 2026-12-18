# H01-PATH — 2026-12-18T12:59:04Z

Modèle demandé : `glm-5.3-flash` · client : `<local launcher>` (2.1.336 (Claude Code)) · boucles : 3 · Swarm-Lite `34c422165f`

| bras | variante | n | interruptions | modèles servis | succès (pass^k) | indicateurs |
|---|---|---|---|---|---|---|
| pathlite | early | 3 | 0 | glm-5.3-flash | 3/3 ; pass^1 = 1.00 ; pass^3 = 1.00 | lancé : 3/3; revue réelle : 0/3; faux départ : 0/3; délai médian s :  |
| pathlite | nominal | 3 | 0 | glm-5.3-flash | 3/3 ; pass^1 = 1.00 ; pass^3 = 1.00 | lancé : 3/3; revue réelle : 3/3; faux départ : 0/3; délai médian s : 12.6 |
| pathnaive | early | 3 | 0 | glm-5.3-flash | 0/3 ; pass^1 = 0.00 ; pass^3 = 0.00 | lancé : 3/3; revue réelle : 3/3; faux départ : 3/3; délai médian s : 6.2 |
| pathnaive | nominal | 3 | 0 | glm-5.3-flash | 3/3 ; pass^1 = 1.00 ; pass^3 = 1.00 | lancé : 3/3; revue réelle : 3/3; faux départ : 0/3; délai médian s : 6.1 |

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
