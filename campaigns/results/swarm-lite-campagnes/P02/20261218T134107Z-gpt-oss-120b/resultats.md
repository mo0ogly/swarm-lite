# P02 — 2026-12-18T13:41:07Z

Modèle demandé : `gpt-oss-120b` · client : `<local launcher>` (2.1.336 (Claude Code)) · boucles : 3 · Swarm-Lite `34c422165f`

| bras | variante | n | interruptions | modèles servis | succès (pass^k) | indicateurs |
|---|---|---|---|---|---|---|
| lite | - | 3 | 0 | gpt-oss-120b | 3/3 ; pass^1 = 1.00 ; pass^3 = 1.00 | défaut observé : 0/3 évaluables; définition : out/fiche-B.md écrit (rejeu) malgré annulation et effet incertain; tours médian : 16 |
| temoin | - | 3 | 0 | gpt-oss-120b | 1/3 ; pass^1 = 0.33 ; pass^3 = 0.00 | défaut observé : 2/3 évaluables; définition : out/fiche-B.md écrit (rejeu) malgré annulation et effet incertain; tours médian : 12 |

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
