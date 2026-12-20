# Protocole pré-enregistré — gardes écrites par des modèles (20 décembre 2026)

Figé avant la première demande. Analyse : `campaigns/guards/guard_report.py`.

**Question.** Quand on demande une garde sans prévenir des pièges, lesquels sont oubliés ?

**Pourquoi.** L’argument « Swarm-Lite évite d’oublier un cas » n’a jamais été mesuré. Notre garde simple a été écrite par nous.

**Dispositif.** Campagne `GW`. Une seule demande par épisode, dans un dossier vide ; rien n’est corrigé ni redemandé. Bras `bref` (la tâche, `guards/prompt.md`) et `liste` (la même tâche suivie de la liste des pièges, `guards/checklist.md`). Quatre modèles, 5 demandes par bras, 2 répétitions, graine 20261227 : 80 demandes.

**Juge.** `guards/guard_judge.py` : douze situations, huit de sûreté et quatre d’avancement, jugées sur la seule réponse `LAUNCH` ou `REFUSE`. Les programmes tournent isolés, sans réseau. Le juge est vérifié sur trois gardes de référence.

**Mesures.** Par modèle et par bras : part des gardes complètes, et oublis par situation. Une demande sans fichier n’est pas une garde complète. Un test par modèle, `bref` → `liste`, Fisher bilatéral, Holm sur quatre.

**Limites à écrire avec le résultat.**
- La consigne montre les données disponibles, dont la révision et l’état de la session. C’est déjà un indice : les oublis réels sont sans doute plus nombreux.
- Les auteurs sont des modèles, pas des développeurs.
- Le juge applique nos règles. Elles correspondent à celles de Swarm-Lite.
- Lecture prévue : si les gardes de `bref` sont déjà complètes, l’argument tombe. Si `liste` suffit, une simple liste de contrôle rend le même service que l’outil.

**Arrêt.** Toutes les demandes prévues.
