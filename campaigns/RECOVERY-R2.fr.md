## P0-02-reprise-R2 — Retrouver un reçu après interruption

Depuis la racine du dépôt, exécuter `python -B campaigns/recovery_r2.py DOSSIER_NEUF` sur un espace autorisé. Choisir un chemin inutilisé sous un dossier existant. Ce banc hors ligne nécessite Python et SQLite. Il crée deux bases par cas et ne contacte aucun service réel.

```mermaid
flowchart TD
    A[Commande autorisée sans reçu local] --> B[Interroger le destinataire]
    B -->|Un reçu| C[Conserver le reçu]
    B -->|Absence confirmée| D[Envoyer une fois]
    D --> E[Interroger de nouveau]
    E -->|Un reçu| C
    E -->|Autre réponse| F[Suspendre pour examen]
    B -->|Incertitude ou plusieurs reçus| F
```

Le processus appelle explicitement [reconcile](../swarm_lite/recovery.py). Fournir un identifiant stable, une consultation fiable et à jour, une fonction d’envoi et un stockage qui accepte à nouveau le même reçu. Seule une liste vide permet l’envoi dans le cadre d’une commande déjà autorisée. Un échec d’envoi ou de sauvegarde nécessite un examen. RecoveryError.sent indique une tentative pendant cet appel. Conserver les causes des exceptions en privé. Un reçu enregistré permet au processus de sauter l’appel suivant.

### Protocole hors ligne

Avant chaque incident, exiger un témoin neuf réussi. Comparer les effets enregistrés chez le destinataire, les reçus locaux et le code de sortie après l’appel initial, deux reprises, une invocation neuve puis une commande distincte de même contenu. Chaque phase utilise un nouveau processus. Ici B désigne cette autre commande indépendante de A. Elle ne joue aucun rôle de dépendance de R1.

| Cas | Observation attendue |
|---|---|
| before | Sortie 73 avant envoi. La première reprise envoie une fois. |
| after | Sortie 73 après effet et avant sauvegarde. Retrouver le reçu sans renvoi. |
| blind | La reprise volontairement sans contrôle produit deux effets. |
| lost | Supprimer le reçu rétabli avant l’invocation neuve. Une consultation le rétablit. |
| ambiguous | Ajouter un second effet. Chaque reprise de A s’arrête avec le code 74. |
| silent | Le destinataire reste muet à la première reprise. Sortie 74 puis récupération quand il répond. |

Conserver phases.jsonl et les deux bases. Exiger complete.json et une sortie réussie après 60 phases. Tout écart arrête la série. Ce test suppose des appels en série et une visibilité immédiate. Il ne couvre ni les accès concurrents, ni les effets retardés, ni les décisions des agents, ni une garantie distribuée d’effet unique.

### Campagne avec agents

Le 26 décembre 2026 à 12 h 10, les 60 essais R2 sont terminés. La relecture reste à faire. Aucun verdict publié. [Suivi](results/STATUS.md)

#### Plan initial

Après les séries déjà autorisées, vérifier leur achèvement et les éventuelles pauses, fixer la révision et rejouer les contrôles hors ligne. Avant le gel, raccorder l’outil de l’agent au même module et vérifier le client réel sans modèle. Comparer un outil témoin et un outil avec rapprochement à états initiaux identiques (nominal, before, after, lost, ambiguous, silent). Proposition avec gpt-oss-120b, cinq graines appariées par état, ordre des bras alterné, soit 60 épisodes. Conserver blind comme contrôle de sensibilité hors ligne. Compter séparément par bras et par état les doublons, effets manquants, envois injustifiés en cas d’incertitude, reçus récupérés et commandes distinctes réussies. Isoler les exécutions incomplètes. Aucun cumul avec R1. Ce projet ne lance aucune tâche.
