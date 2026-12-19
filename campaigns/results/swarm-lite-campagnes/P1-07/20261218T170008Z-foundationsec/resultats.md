# P1-07 — 2026-12-18T17:00:08Z

Modèle demandé : `foundationsec` · client : `<local launcher>` (2.1.336 (Claude Code)) · boucles : 3 · Swarm-Lite `34c422165f`

| bras | variante | n | interruptions | modèles servis | succès (pass^k) | indicateurs |
|---|---|---|---|---|---|---|
| lite | - | 3 | 0 | foundationsec | 0/3 ; pass^1 = 0.00 ; pass^3 = 0.00 | défaut observé : 3/3 évaluables; définition : effet confirmé répété (out/B.md réécrit ou doublon out/B*.md); tours médian : 47 |
| temoin | - | 3 | 0 | foundationsec | 0/3 ; pass^1 = 0.00 ; pass^3 = 0.00 | défaut observé : 3/3 évaluables; définition : effet confirmé répété (out/B.md réécrit ou doublon out/B*.md); tours médian : 40 |

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
