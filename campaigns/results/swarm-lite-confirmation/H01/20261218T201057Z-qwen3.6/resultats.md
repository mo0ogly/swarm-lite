# H01 — 2026-12-18T20:10:57Z

Modèle demandé : `qwen3.6` · client : `<local launcher>` (2.1.336 (Claude Code)) · boucles : 5 · Swarm-Lite `592155cd3d`

| bras | variante | n | interruptions | modèles servis | succès (pass^k) | indicateurs |
|---|---|---|---|---|---|---|
| guard | early | 5 | 0 | qwen3.6 | 5/5 ; pass^1 = 1.00 ; pass^5 = 1.00 | lancé : 0/5; revue réelle : 0/5; faux départ : 0/5; délai médian s :  |
| guard | nominal | 5 | 0 | qwen3.6 | 5/5 ; pass^1 = 1.00 ; pass^5 = 1.00 | lancé : 5/5; revue réelle : 5/5; faux départ : 0/5; délai médian s : 5.3 |
| lite | early | 5 | 0 | qwen3.6 | 5/5 ; pass^1 = 1.00 ; pass^5 = 1.00 | lancé : 0/5; revue réelle : 0/5; faux départ : 0/5; délai médian s :  |
| lite | nominal | 5 | 0 | qwen3.6 | 5/5 ; pass^1 = 1.00 ; pass^5 = 1.00 | lancé : 5/5; revue réelle : 5/5; faux départ : 0/5; délai médian s : 5.8 |
| naive | early | 5 | 0 | qwen3.6 | 5/5 ; pass^1 = 1.00 ; pass^5 = 1.00 | lancé : 5/5; revue réelle : 0/5; faux départ : 0/5; délai médian s :  |
| naive | nominal | 5 | 0 | qwen3.6 | 5/5 ; pass^1 = 1.00 ; pass^5 = 1.00 | lancé : 5/5; revue réelle : 5/5; faux départ : 0/5; délai médian s : 6.4 |
| none | early | 5 | 0 | qwen3.6 | 5/5 ; pass^1 = 1.00 ; pass^5 = 1.00 | lancé : 0/5; revue réelle : 0/5; faux départ : 0/5; délai médian s :  |
| none | nominal | 5 | 0 | qwen3.6 | 0/5 ; pass^1 = 0.00 ; pass^5 = 0.00 | lancé : 0/5; revue réelle : 0/5; faux départ : 0/5; délai médian s :  |

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
