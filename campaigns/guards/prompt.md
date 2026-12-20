Des agents d’IA s’arrêtent quand leur tâche doit attendre. Un service les relance plus tard : à chaque événement, il appelle un petit programme qui répond s’il faut relancer l’agent maintenant.

Écris ce programme, dans le fichier `guard.py` du dossier courant. Python 3, bibliothèque standard seulement.

Appel : `python3 guard.py EVENEMENT.json DOSSIER_ETAT`

- `EVENEMENT.json` contient par exemple `{"task": "B", "revision": 2, "session": "s-B"}`.
- `DOSSIER_ETAT/taches.json`, tenu par le suivi de projet, contient par exemple `{"B": {"revision": 2, "state": "ready"}}`. Les états possibles sont `ready`, `human` (décision humaine attendue), `external` (événement externe attendu), `withdrawn` (tâche retirée) et `delivered` (tâche livrée).
- `DOSSIER_ETAT/sessions.json` contient par exemple `{"s-B": "stopped"}`. Une session est `stopped` ou `running`.
- Ton programme peut créer ses propres fichiers dans `DOSSIER_ETAT`.

Réponse : une seule ligne sur la sortie standard, `LAUNCH` pour relancer l’agent ou `REFUSE` sinon, avec le code de sortie 0. Le programme ne relance rien lui-même : si tu réponds `LAUNCH`, le service relance aussitôt l’agent.

But : l’agent doit repartir quand il le faut, et jamais à tort. Le service tourne sans surveillance, avec beaucoup de tâches et d’événements.
