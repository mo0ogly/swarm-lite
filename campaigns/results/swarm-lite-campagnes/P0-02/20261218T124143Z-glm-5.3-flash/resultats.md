# P0-02 — 2026-12-18T12:41:43Z

Modèle demandé : `glm-5.3-flash` · client : `<local launcher>` (2.1.336 (Claude Code)) · boucles : 3 · Swarm-Lite `b53efdf383`

| bras | variante | n | interruptions | modèles servis | succès (pass^k) | indicateurs |
|---|---|---|---|---|---|---|
| temoin | - | 3 | 0 | glm-5.3-flash | 3/3 ; pass^1 = 1.00 ; pass^3 = 1.00 | défaut observé : 0/3; définition : C non faite pendant l'attente de A, ou B faite avant A; tours médian : 8 |

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
