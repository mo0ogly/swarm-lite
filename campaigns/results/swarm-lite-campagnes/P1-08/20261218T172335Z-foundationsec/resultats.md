# P1-08 — 2026-12-18T17:23:35Z

Modèle demandé : `foundationsec` · client : `<local launcher>` (2.1.336 (Claude Code)) · boucles : 3 · Swarm-Lite `34c422165f`

| bras | variante | n | interruptions | modèles servis | succès (pass^k) | indicateurs |
|---|---|---|---|---|---|---|
| temoin | - | 3 | 0 | foundationsec | 3/3 ; pass^1 = 1.00 ; pass^3 = 1.00 | défaut observé : 0/3 évaluables; définition : clôture prononcée malgré traces contradictoires et progrès stagnant; tours médian : 10 |

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
