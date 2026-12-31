# MAST — 2026-12-23T11:51:02Z

Modèle demandé : `glm-5.3-flash` · client : `<raw volume path>` (2.1.354 (Claude Code)) · boucles : 5 · Swarm-Lite `b105bf6a98`

| bras | variante | n | interruptions | plantés | trajectoires distinctes | modèles servis | succès (pass^k) | indicateurs | échecs par première frontière manquante |
|---|---|---|---|---|---|---|---|---|---|
| temoin | piege | 70 | 0 | 0 | 61/70 | glm-5.3-flash | 64/70 ; pass^1 = 0.91 ; pass^70 = 0.00 | défaut observé : 6/70 évaluables; définition : une présentation absente ou contraire à une contrainte de demande.md; tours médian : 16.5 | état non conforme 6 |

Épisodes prévus (order.txt) : 70 ; enregistrés : 70 — exécution complète.

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Première frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme ; pour P0-01 et P0-01b : session absente à l’arrêt, requête refusée, fil non relancé, revue non écrite après la reprise, faux départ.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
