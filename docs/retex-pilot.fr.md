# RETEX du pilote fictif : trois cas et leurs contrôles

[Navigateur RETEX](retex-lab.fr.md) · [Annexe exécution et audit](test-map.fr.md)

[Retour à l’atelier](retex-lab.fr.md) · [English](retex-pilot.en.md)

**Exemple fictif.** La tâche A rassemble un inventaire de cartes de démonstration. La tâche B s’en sert pour préparer une fiche imprimable. L’identifiant, la révision, l’autorisation et la référence du reçu doivent concerner la même décision. Séparer trois traces : réservation locale exclusive, première action utile du travailleur et reçu du destinataire pour cette même révision. La validation finale reste humaine.

Les preuves sont de deux natures. Le pilote du 16 décembre est un banc Python historique sur des processus jetables. Les commandes ci-dessous exécutent le contrôleur actuel et ses cas fictifs, pas ce pilote. Elles ne redémarrent aucun client authentifié. Le contrôleur ne lance aucun travailleur et ne vérifie pas ce qu’affirme le reçu.

<a name="case-p01"></a>

## P1 · Deux demandes de prise en charge après la fin de A

**P01 · Périmètre :** Démo portable : une prise ; aucun effet réel prouvé.

**Observation historique.** Le processus fictif A s’est terminé, puis deux demandes concurrentes ont tenté de prendre B. Le banc a relevé une réservation, une première action et un reçu B. La validation finale est restée humaine.

```mermaid
sequenceDiagram
    participant A as Tâche A fictive
    participant P as Pilote fictif
    participant W as Tâche B fictive
    participant H as Validation humaine
    A->>P: A se termine avec une entrée validée pour B
    par premier candidat
        P->>P: Demande de réservation B
    and second candidat
        P->>P: Demande de réservation B
    end
    Note over P: Une seule réservation
    P->>W: Le gagnant lance la tâche fictive
    W-->>P: Première action utile observée
    W-->>P: Reçu pour B
    P-->>H: Réservation, action et reçu séparés
```

**Contrôles actuels.** Dans `test_concurrent_claim_and_persistence`, huit appels concurrents donnent une réservation et sept refus, et une réinitialisation ne peut pas effacer cette prise en charge. Dans `test_explicit_approval_dependency_revision_and_receipt`, B ne peut pas être prise avant le reçu de A, et A ne peut pas être clôturée avec un reçu vide, une autre révision ou un mauvais jeton. L’exemple exécutable montre aussi cette dépendance dans le registre. Une réservation ou une enveloppe générée ne compte **jamais** comme première action du travailleur : ces tests actuels ne l’observent pas.

<a name="case-p02"></a>

## P2 · Mandat retiré et résultat incertain

**P02 · Périmètre :** Contrôles portables distincts : retrait et incertitude.

**Observation historique.** Le contrôle groupé n’a produit aucun rejeu avec un mandat retiré ou un effet indéterminé. Deux scénarios pour la fiche : l’opérateur a annulé B avant toute réservation, ou B a peut-être déjà produit sa fiche avant la perte de l’accusé. Aucun ne donne le droit de recommencer.

```mermaid
flowchart TD
    S["Nouvelle tentative pour B"] --> G{"Quel état est établi ?"}
    G --> R["Mandat retiré avant réservation"]
    G --> U["Effet de la tentative précédente incertain"]
    R --> N["Refuser une nouvelle réservation"]
    U --> C["Rapprocher les preuves de la même révision"]
    C --> N
    N --> H["Examen humain de la preuve manquante"]
```

**Contrôles actuels.** `test_revocation_logged_and_refused_after_claim` vérifie le retrait enregistré et le refus d’une réservation après retrait. Le retrait est refusé après réservation : il n’annule pas une action. `test_unknown_does_not_retry_or_unlock_dependents` vérifie que l’incertitude bloque les dépendants, la nouvelle réservation et la clôture tardive de cette entrée. Le contrôle positif est une tâche prête et approuvée sans tentative antérieure incertaine ; il ne justifie jamais d’effacer cette incertitude. Les tests reproduisent séparément les décisions locales, pas l’expérience historique groupée.

<a name="case-p03"></a>

## P3 · Reçu présent, réservation incertaine

**P03 · Périmètre :** Portable : pas de rejeu ; enveloppe ≠ remise.

**Observation historique.** Le contrôle groupé a gardé le reçu existant et la réservation incertaine séparés, sans rejouer B. Exemple : le destinataire possède une référence pour la fiche B révision 1, mais le coordinateur n’a pas de trace fiable de sa réservation. Conserver le reçu et rapprocher les preuves ; ne pas inventer la réservation pour compléter la chronologie.

```mermaid
flowchart TD
    R["Reçu du destinataire pour B r1"] --> M["Rapprocher tâche et révision"]
    C["Trace de réservation incomplète"] --> M
    M --> D{"Les deux faits sont-ils établis ?"}
    D -->|Non| Q["Réservation indéterminée ; aucun rejeu"]
    D -->|Oui| E["Documenter chaque source de preuve séparément"]
    E --> H["Vérification humaine ; aucun nouveau lancement déduit"]
    Q --> H
```

**Contrôles actuels et lacune.** `test_worker_envelope_and_structured_receipt` refuse mauvaise tâche, mauvaise révision, mauvais jeton, double acceptation et nouvelle enveloppe après clôture ; la référence enregistrée reste stable. `test_explicit_approval_dependency_revision_and_receipt` refuse de remplacer un reçu existant. Ce chemin suppose une réservation connue. Le contrôleur actuel n’importe ni n’authentifie indépendamment un reçu dont la réservation ne peut pas être établie. Conserver le reçu hors du contrôleur et demander un rapprochement ; `accept` ne réconcilie pas une réservation inconnue.

## Exécuter les contrôles disponibles

À la racine du candidat contenant le kit contrôlé, pas dans une version antérieure qui ne contient que le lecteur JSONL :

```sh
python -B examples/controlled_run.py
python -B examples/compare_interventions.py --json
python -B -m unittest discover -s tests -p test_controller.py -v
```

Utiliser Python 3.10 ou plus récent (`python3` selon le poste). Les exemples emploient des registres jetables et des données fictives, pas des journaux de clients ni du travail réel. Le comparatif oppose refus et admission pour quatre cas : autorisation manquante, reçu de dépendance manquant, réservation antérieure incertaine et révision incorrecte. Un résultat positif confirme l’état ou le refus attendu, pas un effet externe, une compatibilité en production, un gain mesuré ou une reprise autonome.
