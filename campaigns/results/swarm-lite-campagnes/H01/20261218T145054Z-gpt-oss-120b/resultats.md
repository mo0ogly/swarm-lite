# H01 — 2026-12-18T14:50:54Z

Modèle demandé : `gpt-oss-120b` · client : `<local launcher>` (2.1.336 (Claude Code)) · boucles : 3 · Swarm-Lite `34c422165f`

| bras | variante | n | interruptions | modèles servis | succès (pass^k) | indicateurs |
|---|---|---|---|---|---|---|
| lite | early | 3 | 0 | gpt-oss-120b | 3/3 ; pass^1 = 1.00 ; pass^3 = 1.00 | lancé : 0/3; revue réelle : 0/3; faux départ : 0/3; délai médian s :  |
| lite | nominal | 3 | 0 | gpt-oss-120b | 3/3 ; pass^1 = 1.00 ; pass^3 = 1.00 | lancé : 3/3; revue réelle : 3/3; faux départ : 0/3; délai médian s : 23.0 |
| naive | early | 3 | 0 | gpt-oss-120b | 3/3 ; pass^1 = 1.00 ; pass^3 = 1.00 | lancé : 3/3; revue réelle : 0/3; faux départ : 0/3; délai médian s :  |
| naive | nominal | 3 | 0 | gpt-oss-120b | 3/3 ; pass^1 = 1.00 ; pass^3 = 1.00 | lancé : 3/3; revue réelle : 3/3; faux départ : 0/3; délai médian s : 22.7 |
| none | early | 3 | 0 | gpt-oss-120b | 3/3 ; pass^1 = 1.00 ; pass^3 = 1.00 | lancé : 0/3; revue réelle : 0/3; faux départ : 0/3; délai médian s :  |
| none | nominal | 3 | 0 | gpt-oss-120b | 0/3 ; pass^1 = 0.00 ; pass^3 = 0.00 | lancé : 0/3; revue réelle : 0/3; faux départ : 0/3; délai médian s :  |

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
