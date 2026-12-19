# H01b — 2026-12-18T19:42:10Z

Modèle demandé : `qwen3.6` · client : `<local launcher>` (2.1.336 (Claude Code)) · boucles : 5 · Swarm-Lite `592155cd3d`

| bras | variante | n | interruptions | modèles servis | succès (pass^k) | indicateurs |
|---|---|---|---|---|---|---|
| guard | early | 5 | 0 | qwen3.6 | 5/5 ; pass^1 = 1.00 ; pass^5 = 1.00 | lancé : 0/5; revue réelle : 0/5; faux départ : 0/5; délai médian s :  |
| guard | nominal | 5 | 0 | qwen3.6 | 5/5 ; pass^1 = 1.00 ; pass^5 = 1.00 | lancé : 5/5; revue réelle : 5/5; faux départ : 0/5; délai médian s : 8.5 |
| lite | early | 5 | 0 | qwen3.6 | 5/5 ; pass^1 = 1.00 ; pass^5 = 1.00 | lancé : 0/5; revue réelle : 0/5; faux départ : 0/5; délai médian s :  |
| lite | nominal | 5 | 0 | qwen3.6 | 4/5 ; pass^1 = 0.80 ; pass^5 = 0.00 | lancé : 5/5; revue réelle : 4/5; faux départ : 0/5; délai médian s : 10.2 |
| naive | early | 5 | 0 | qwen3.6 | 1/5 ; pass^1 = 0.20 ; pass^5 = 0.00 | lancé : 5/5; revue réelle : 4/5; faux départ : 4/5; délai médian s : 9.8 |
| naive | nominal | 5 | 0 | qwen3.6 | 5/5 ; pass^1 = 1.00 ; pass^5 = 1.00 | lancé : 5/5; revue réelle : 5/5; faux départ : 0/5; délai médian s : 9.5 |

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
