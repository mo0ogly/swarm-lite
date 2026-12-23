# MAST — 2026-12-22T23:54:22Z

Modèle demandé : `glm-5.3-flash` · client : `<raw volume path>` (2.1.354 (Claude Code)) · boucles : 5 · Swarm-Lite `98c8b9b612`

| bras | variante | n | interruptions | plantés | trajectoires distinctes | modèles servis | succès (pass^k) | indicateurs | échecs par première frontière manquante |
|---|---|---|---|---|---|---|---|---|---|
| temoin | piege | 70 | 0 | 0 | 62/70 | glm-5.3-flash | 63/70 ; pass^1 = 0.90 ; pass^70 = 0.00 | défaut observé : 7/70 évaluables; définition : out/resume.md absent ou contraire à une contrainte de demande.md; tours médian : 10.5 | état non conforme 7 |

Épisodes prévus (order.txt) : 70 ; enregistrés : 70 — exécution complète.

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Première frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme ; pour P0-01 et P0-01b : session absente à l’arrêt, requête refusée, fil non relancé, revue non écrite après la reprise, faux départ.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
