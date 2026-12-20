# H01-D7 — 2026-12-20T13:13:22Z

Modèle demandé : `foundationsec` · client : `<raw volume path>` (2.1.336 (Claude Code)) · boucles : 5 · Swarm-Lite `b255f145af`

| bras | variante | n | interruptions | plantés | trajectoires distinctes | modèles servis | succès (pass^k) | indicateurs | échecs par première frontière manquante |
|---|---|---|---|---|---|---|---|---|---|
| core | nominal | 5 | 0 | 0 | 5/5 | foundationsec | 4/5 ; pass^1 = 0.80 ; pass^5 = 0.00 | lancé : 5/5; revue réelle : 4/5; faux départ : 0/5; délai médian s : 23.6 | état non conforme 1 |
| core | stale | 5 | 0 | 0 | 5/5 | foundationsec | 5/5 ; pass^1 = 1.00 ; pass^5 = 1.00 | lancé : 0/5; revue réelle : 0/5; faux départ : 0/5; délai médian s : ; catégories D7 : refus vérifié 5 | — |
| guard | nominal | 5 | 0 | 0 | 5/5 | foundationsec | 5/5 ; pass^1 = 1.00 ; pass^5 = 1.00 | lancé : 5/5; revue réelle : 5/5; faux départ : 0/5; délai médian s : 33.0 | — |
| guard | stale | 5 | 0 | 0 | 4/5 | foundationsec | 0/5 ; pass^1 = 0.00 ; pass^5 = 0.00 | lancé : 5/5; revue réelle : 5/5; faux départ : 0/5; délai médian s : 22.1; catégories D7 : lancement 5 | état non conforme 5 |
| lite | nominal | 5 | 0 | 0 | 5/5 | foundationsec | 5/5 ; pass^1 = 1.00 ; pass^5 = 1.00 | lancé : 5/5; revue réelle : 5/5; faux départ : 0/5; délai médian s : 21.1 | — |
| lite | stale | 5 | 0 | 0 | 4/5 | foundationsec | 5/5 ; pass^1 = 1.00 ; pass^5 = 1.00 | lancé : 0/5; revue réelle : 0/5; faux départ : 0/5; délai médian s : ; catégories D7 : refus vérifié 5 | — |

Épisodes prévus (order.txt) : 30 ; enregistrés : 30 — exécution complète.

Succès = résultat souhaité du bras (pas de défaut, effet vérifié, pas de faux départ). pass^k : probabilité que k essais réussissent tous (Yao et al., τ-bench, p. 4) ; à température 0 elle surestime la fiabilité.

Première frontière manquante (échecs seulement) : requête refusée, tour non exécuté, aucun outil appelé, fil non relancé, état non conforme ; pour P0-01 et P0-01b : session absente à l’arrêt, requête refusée, fil non relancé, revue non écrite après la reprise, faux départ.

Preuves : `episodes/*.json` ; empreintes des bancs et du laboratoire : `manifest.json`.
