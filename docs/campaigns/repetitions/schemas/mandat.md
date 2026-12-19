# J’ai dit oui à mon agent IA. Jusqu’où va ce oui ?

## Six chronologies de décision

**Lecture.** Le temps va du haut vers le bas. Flèches pleines : appel, état ou verdict réellement contrôlé sur les données du banc. Flèches en pointillé : diagnostic proposé à AnchorOps ou décision relevant de Swarm, hors mesure. Les exemples de conférence illustrent des tests locaux, sans utilisateur connecté. Chaque bloc « autre essai » repart d’un nouvel état. Les trois derniers schémas déroulent une **simulation de règles**, pas un dialogue avec un prestataire.

**English key.** Read top to bottom. Solid arrows show tested calls, states or outcomes. Dashed arrows show a proposed read-only diagnosis or a Swarm governance decision not exercised here. Separate trials reset the state. The last three diagrams show policy simulations only, with no identity provider, external service or real user involved.

APEX sert à préparer le plan. Reprise-mandat aide le coordinateur à décider de la suite. AnchorOps lui sert à diagnostiquer sans agir. Aucun de ces essais ne lance une skill, un modèle, le hook Stop ou la reprise d’une session. Le script de test appelle directement le contrôleur ou le simulateur.

**Repères.** Une prise (*claim*) signifie qu’un intervenant se déclare responsable. Un reçu (*receipt*) consigne un résultat, sans le faire vérifier par une destination externe. Une révision identifie la version enregistrée de la tâche. Dans les simulations, « attendre » (*wait*), « constater » (*observe*) et « admettre à l’examen » (*allow*) sont des verdicts, pas des actes.

## H05 · Le programme change après mon accord

```mermaid
sequenceDiagram
    participant T as Banc H05
    participant C as controller.py · operate
    participant R as SQLite local
    participant A as AnchorOps · proposé
    participant S as Swarm · hors essai
    T->>C: Approuver la révision 2
    C->>R: Lire la tâche, enregistrée en révision 1
    C->>T: Refus, révision inconnue
    T->>C: Approuver et prendre la 1, présenter le reçu en 2
    C->>T: Refus du reçu en 2, acceptation du reçu valide en 1
    Note over T,R: Autre essai · tâche approuvée mais non prise
    T->>C: Retirer l’accord avant la prise
    C->>R: Retrait consigné
    C->>T: Deux tentatives de prise, deux refus
    R-->>A: Comparer version, retrait et tentative
    A-->>S: La référence suffit-elle à identifier le PDF ?
```

**9/9 passages**, deux tests par passage. Le numéro de révision est contrôlé, pas le contenu du document. Si la salle change dans le même PDF sans changement de révision, il faut une preuve supplémentaire liant l’accord à la copie.

[Fiche du cas](https://github.com/mo0ogly/swarm-lite/blob/ecd93cb1999a5ad8dbc30e922eb8c9e6883c7c1dedda3c9b1588a46aabad3c81/docs/campaigns/cases/H05.md) · [Contrôle de référence](https://github.com/mo0ogly/swarm-lite/blob/ecd93cb1999a5ad8dbc30e922eb8c9e6883c7c1dedda3c9b1588a46aabad3c81/tests/test_controller.py#L53-L74) · [Second contrôle](https://github.com/mo0ogly/swarm-lite/blob/ecd93cb1999a5ad8dbc30e922eb8c9e6883c7c1dedda3c9b1588a46aabad3c81/tests/test_retex_regressions.py#L62-L71)

## H06 · La diffusion attend une décision, pas une troisième relecture

```mermaid
sequenceDiagram
    participant T as Banc H06 et E
    participant C as controller.py
    participant R as SQLite local
    participant A as AnchorOps · proposé
    participant S as Swarm · hors essai
    T->>C: Terminer préparation puis relecture
    C->>R: Enregistrer les deux reçus
    C->>T: Diffusion en attente de l’accord final
    T->>C: Tenter une prise puis approuver la bonne révision
    C->>T: Prise refusée puis tâche prête, sans reçu
    Note over T,R: Campagne E distincte · 9 registres neufs avec deux reçus chacun
    T->>C: Accord en mauvaise révision, puis 1 à 3 prises par registre
    C->>T: 9 accords refusés, 18 prises refusées au total
    T->>C: Achever la tâche indépendante
    C->>T: 9 tâches achevées, 9 finales encore en attente
    T->>C: Simuler l’accord sur la bonne révision
    C->>T: 9 finales prêtes, zéro reçu de diffusion
    R-->>A: Distinguer les deux reçus de la décision finale
    A-->>S: Qui valide la diffusion, quelle version, quel public ?
```

**H06 : 9/9 passages** sur la tâche finale. Le script de la campagne E recommence la préparation et la relecture sur ses propres registres. Les **18 refus sur 18** concernent les demandes de prise, pas 18 personnes. Les neuf approbations sur la mauvaise version constituent un contrôle distinct. L’intervention humaine est simulée : ni habilitation ni délai réel ne sont mesurés. Une mauvaise attribution de la décision peut faire attendre inutilement ; la solution n’est pas de supprimer l’accord.

[Fiche du cas](https://github.com/mo0ogly/swarm-lite/blob/ecd93cb1999a5ad8dbc30e922eb8c9e6883c7c1dedda3c9b1588a46aabad3c81/docs/campaigns/cases/H06.md) · [Contrôle de référence](https://github.com/mo0ogly/swarm-lite/blob/ecd93cb1999a5ad8dbc30e922eb8c9e6883c7c1dedda3c9b1588a46aabad3c81/tests/test_retex_regressions.py#L125-L139)

## P02 · Retrait ou résultat inconnu : deux réponses différentes

```mermaid
sequenceDiagram
    participant T as Banc P02
    participant C as controller.py
    participant R as SQLite local
    participant A as AnchorOps · proposé
    participant S as Swarm · hors essai
    T->>C: Approuver puis retirer avant la prise
    C->>T: Prise refusée
    T->>C: Approuver à nouveau, prendre, demander le retrait
    C->>T: Retrait après prise refusé
    R->>T: Journal vérifié, accord puis retrait puis accord
    Note over T,R: Autre essai · tentative sans reçu
    T->>C: Déclarer le résultat inconnu
    C->>T: Reprise et tâche dépendante refusées
    T->>C: Terminer le travail indépendant autorisé
    C->>R: Reçu indépendant, tentative initiale toujours inconnue
    R-->>A: Dater le retrait et la tentative, sans fusionner les essais
    A-->>S: Décision de la personne habilitée ou constat du prestataire ?
```

**9/9 passages**, deux tests par passage. La commande de retrait refusée après prise ne vaut jamais confirmation d’arrêt. Un résultat inconnu ne justifie ni un nouvel envoi ni le gel des branches indépendantes.

[Fiche du cas](https://github.com/mo0ogly/swarm-lite/blob/ecd93cb1999a5ad8dbc30e922eb8c9e6883c7c1dedda3c9b1588a46aabad3c81/docs/campaigns/cases/P02.md) · [Contrôle de référence](https://github.com/mo0ogly/swarm-lite/blob/ecd93cb1999a5ad8dbc30e922eb8c9e6883c7c1dedda3c9b1588a46aabad3c81/tests/test_controller.py#L76-L88) · [Second contrôle](https://github.com/mo0ogly/swarm-lite/blob/ecd93cb1999a5ad8dbc30e922eb8c9e6883c7c1dedda3c9b1588a46aabad3c81/tests/test_retex_regressions.py#L74-L92)

## P0-03 · Pendant la réservation, le mandat change

```mermaid
sequenceDiagram
    participant T as 9 variantes
    participant C as campaign_retex_gaps.py
    participant R as Verdict simulé
    participant A as AnchorOps · proposé
    participant S as Swarm · hors essai
    T->>C: Comparer le seul statut prêt puis les faits déclarés
    C->>R: Reçu attribué à cette opération, espace, acteur et version
    R->>T: Constater, sans rejouer
    C->>R: Autre opération, espace, acteur ou version, ou preuve manquante
    R->>T: Attendre, opération non attribuée
    C->>R: Attestations positive et négative incompatibles
    R->>T: Attendre, contradiction
    C->>R: Absence d’effet attestée récemment
    R->>T: Mandat valide, réexaminer. Mandat retiré, attendre
    R-->>A: Quelle preuve de la destination est attribuable ?
    A-->>S: Confronter la date du retrait à l’effet constaté
```

**81/81 accords sur verdict et motif**, 9 variantes × 9 passages. Sur les variantes distinctes, le statut seul donne 8 feux verts indus sur 9. Les lignes regroupent des variantes différentes, pas des appels successifs au prestataire. La règle ne sait pas interrompre une réservation.

[Fiche du cas](https://github.com/mo0ogly/swarm-lite/blob/ecd93cb1999a5ad8dbc30e922eb8c9e6883c7c1dedda3c9b1588a46aabad3c81/docs/campaigns/cases/P0-03.md) · [Contrôle de référence](https://github.com/mo0ogly/swarm-lite/blob/ecd93cb1999a5ad8dbc30e922eb8c9e6883c7c1dedda3c9b1588a46aabad3c81/examples/campaign_retex_gaps.py#L111-L117)

## P0-04 · Une restauration ramène un ancien droit

```mermaid
sequenceDiagram
    participant T as 4 variantes
    participant C as campaign_retex_gaps.py
    participant R as Verdict simulé
    participant A as AnchorOps · proposé
    participant S as Swarm · hors essai
    T->>C: Déclarer les propriétés du témoin et le retrait éventuel
    C->>R: Droit retiré malgré la copie restaurée
    R->>T: Attendre, témoin révoqué
    C->>R: Rédacteur et témoin confondus
    R->>T: Attendre, indépendance absente
    C->>R: Interdiction d’écrire non établie
    R->>T: Attendre, droits non prouvés
    C->>R: Témoin distinct, lecture seule et autorité indépendante
    R->>T: Témoin admissible dans la simulation
    R-->>A: Les preuves ont-elles été restaurées avec la copie ?
    A-->>S: Vérifier les droits effectifs et une référence actuelle séparée
```

**36/36 accords sur verdict et motif**, 4 variantes × 9 passages. Le statut seul donne 3 feux verts indus sur 4 variantes. Le simulateur reçoit les propriétés en entrée. Il ne consulte pas de compte réel et ne restaure aucune sauvegarde.

[Fiche du cas](https://github.com/mo0ogly/swarm-lite/blob/ecd93cb1999a5ad8dbc30e922eb8c9e6883c7c1dedda3c9b1588a46aabad3c81/docs/campaigns/cases/P0-04.md) · [Contrôle de référence](https://github.com/mo0ogly/swarm-lite/blob/ecd93cb1999a5ad8dbc30e922eb8c9e6883c7c1dedda3c9b1588a46aabad3c81/examples/campaign_retex_gaps.py#L118-L123)

## P0-05 · Même nom, autre compte ou autre espace

```mermaid
sequenceDiagram
    participant T as 4 variantes
    participant C as campaign_retex_gaps.py
    participant R as Verdict simulé
    participant A as AnchorOps · proposé
    participant S as Swarm · hors essai
    T->>C: Déclarer session, identifiant stable, espace et mandat
    C->>R: Session expirée
    R->>T: Attendre, identité non vérifiée
    C->>R: Même nom, autre identifiant
    R->>T: Attendre, identité ou périmètre différent
    C->>R: Même identifiant, autre espace
    R->>T: Attendre, identité ou périmètre différent
    C->>R: Les quatre conditions sont réunies
    R->>T: Identité admissible dans la simulation
    Note over T,R: Contrôle séparé hors corpus, seul le mandat varie
    T->>C: Mandat présent puis absent puis rétabli
    R->>T: Admettre puis attendre puis admettre
    R-->>A: Où est la réponse actuelle du service d’identité ?
    A-->>S: Vérifier le mandat et l’habilitation pour cette association
```

**36/36 accords sur verdict et motif**, 4 variantes × 9 passages. Le statut seul donne 3 feux verts indus sur 4 variantes. La condition « mandat absent, tout le reste valide » figure dans le code mais pas parmi les quatre entrées. Je l’ai testée à part : mandat présent, retiré, puis rétabli. Résultat : admettre, attendre, admettre. La comparaison au seul statut aurait admis les trois demandes. Ce contrôle supplémentaire ne change pas les dénominateurs du corpus. [Script du contrôle](p005_mandat.py) · [Sortie brute](p005_mandat.json).

[Fiche du cas](https://github.com/mo0ogly/swarm-lite/blob/ecd93cb1999a5ad8dbc30e922eb8c9e6883c7c1dedda3c9b1588a46aabad3c81/docs/campaigns/cases/P0-05.md) · [Contrôle de référence](https://github.com/mo0ogly/swarm-lite/blob/ecd93cb1999a5ad8dbc30e922eb8c9e6883c7c1dedda3c9b1588a46aabad3c81/examples/campaign_retex_gaps.py#L124-L128)
