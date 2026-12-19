# Qui prend la suite ? Les sept schémas de reprise

Ce dossier complète le volet LinkedIn sur la reprise. La conférence et son programme en version 3 sont fictifs. Chaque figure nomme le composant réellement exercé, puis distingue le contrôle qu’il reste à mener dans Swarm ou auprès de la destination.

| Code visuel | Signification | English |
|---|---|---|
| Bleu et contour continu | Contrôleur local et registre SQLite | Local controller and ledger |
| Turquoise | Analogue expérimental sous Linux, entrée injectée | Linux proxy with emulated event |
| Bleu sombre, contour pointillé | Maquette à entrées déclarées, ni contrôleur produit ni hôte exécutés | Contract model with declared facts |
| Gris bleuté et lien pointillé | Cadre de la scène, diagnostic ou prochain contrôle, non mesuré | Framing, diagnosis or follow-up, not measured |

Une demande de contrôle n’est pas un début de travail. Une prise n’est pas une livraison. Aucun des sept bancs ne prouve le réveil automatique d’un fil fermé. APEX, reprise-mandat et AnchorOps sont des fiches de méthode ; elles n’ont pas été exécutées dans les campagnes. Swarm-Lite permet d’éprouver des parties du concept de Swarm. Celui-ci pose les questions de mandat, d’identité, d’habilitation, de confidentialité et de preuve au-delà du registre local ; les flèches ne promettent pas que ces contrôles sont qualifiés en exploitation.

Les nouveaux passages ont utilisé les graines 1103, 2207 et 3319, avec trois répétitions par graine. Les fiches liées décrivent le protocole public et les résultats antérieurs ; les chiffres ci-dessous viennent des nouveaux passages. Les répétitions ne constituent pas des observations de terrain indépendantes.

## Vue d’ensemble

```mermaid
flowchart LR
  A["Une tâche reprend-elle vraiment ?"]
  B["Local : H01 et P01<br/>Prête ≠ prise ≠ départ"]
  C["Laboratoire : H02 et D01<br/>Stop demande un contrôle ; la pause peut être ciblée"]
  D["Simulation : P0-01, P0-02, P1-06<br/>Vérifier l’état, les ressources et la génération"]
  E["AnchorOps : quelles données manquent ?<br/>Lecture seule ; aucun lancement"]
  F["Swarm complet : coordonner entre fils<br/>Valider les droits et la preuve dans l’hôte réel"]
  A --> B
  A --> C
  A --> D
  B -.-> E
  C -.-> E
  D -.-> E
  E -.-> F
  class B local
  class C lab
  class D sim
  class E,F beyond
  classDef local fill:#0D3459,color:#FFDD65,stroke:#FFDD65
  classDef lab fill:#075566,color:#FFE688,stroke:#8BE4EB
  classDef sim fill:#081D36,color:#FFDD65,stroke:#FFDD65,stroke-dasharray:6 4
  classDef beyond fill:#101929,color:#FFE688,stroke:#9BC0DD,stroke-dasharray:5 4
```

## H01 · Le programme est prêt. Qui a commencé ?

```mermaid
flowchart TD
  S["Scène fictive : dernier tour fermé<br/>Fermeture d’hôte non testée"]
  A["Banc : A et B approuvées<br/>CLI complete A avec reçu fictif"]
  R["Nouvelle CLI status → SQLite<br/>B prête ; lecture sans mutation"]
  Q["Opérateur : claim B, révision 1"]
  L["controller.py : vérifie puis réserve B<br/>Deuxième claim refusé, registre intact"]
  D["AnchorOps : chercher la première annotation<br/>attribuable à la prise et à la bonne version"]
  W["Swarm complet : départ sans intervention<br/>et geste du relecteur non éprouvés"]
  S -.-> A
  A --> R --> Q --> L
  L -.-> D -.-> W
  class A,R,Q,L local
  class S,D,W beyond
  classDef local fill:#0D3459,color:#FFDD65,stroke:#FFDD65
  classDef lab fill:#075566,color:#FFE688,stroke:#8BE4EB
  classDef sim fill:#081D36,color:#FFDD65,stroke:#FFDD65,stroke-dasharray:6 4
  classDef beyond fill:#101929,color:#FFE688,stroke:#9BC0DD,stroke-dasharray:5 4
```

**Lecture FR.** Le test utilise de nouveaux processus CLI, pas un fil d’agent. B dépend du reçu déclaré pour A. Relire le statut ne modifie rien. Une prise manuelle aboutit ; la seconde est refusée sans mutation. L’annotation du relecteur serait une preuve de premier geste, pas de relecture terminée.

**Reading EN.** Fresh CLI processes observe a ready review without changing the state. The local controller accepts one manual claim and rejects the second. An annotation by the reviewer at the right revision would prove a first action; no native turn or automatic dispatch was exercised.

**9 passages conformes sur 9** du test local. Le démarrage et le réveil natif ne faisaient pas partie du dénominateur.

[Source Mermaid](cases/H01.mmd) · [Fiche de campagne](https://github.com/mo0ogly/swarm-lite/blob/ecd93cb1999a5ad8dbc30e922eb8c9e6883c7c1dedda3c9b1588a46aabad3c81/docs/campaigns/cases/H01.md) · [Composant ou test de référence](https://github.com/mo0ogly/swarm-lite/blob/ecd93cb1999a5ad8dbc30e922eb8c9e6883c7c1dedda3c9b1588a46aabad3c81/tests/test_retex_gap_cli.py)

## H02 · Huit signaux de fin, une demande de contrôle

```mermaid
flowchart TD
  A["Banc Linux : UserPromptSubmit synthétique<br/>Deux profils, avec et sans turn_id"]
  S["reprise.py programme un contrôle<br/>SQLite : portée projet + session"]
  T["8 appels Stop concurrents par profil<br/>Même scénario de fin de tour"]
  R{"Contrôle déjà consommé<br/>dans la transaction ?"}
  B["Non : une seule sortie block<br/>Demande de revue, pas ordre d’agir"]
  F["Oui : 7 sorties vides<br/>Aucun nouveau rappel pour ce lot"]
  D["AnchorOps : relier le même tour<br/>à une prise puis à un premier geste, si présents"]
  W["Swarm complet : chercher une prise réelle<br/>et une preuve de départ, pas huit notifications"]
  A --> S --> T --> R
  R -->|"Première demande"| B
  R -->|"Répétitions"| F
  B -.-> D
  F -.-> D
  D -.-> W
  class A,S,T,R,B,F lab
  class D,W beyond
  classDef local fill:#0D3459,color:#FFDD65,stroke:#FFDD65
  classDef lab fill:#075566,color:#FFE688,stroke:#8BE4EB
  classDef sim fill:#081D36,color:#FFDD65,stroke:#FFDD65,stroke-dasharray:6 4
  classDef beyond fill:#101929,color:#FFE688,stroke:#9BC0DD,stroke-dasharray:5 4
```

**Lecture FR.** Le test appelle directement le hook de reprise.py : un UserPromptSubmit simulé, puis huit Stop. Avec identifiant de tour, un appel sans l’identifiant attendu est écarté avant le lot des huit. Sans identifiant, le script décide à partir du contrôle en cours dans la session. Le verdict block est une valeur de retour de laboratoire, pas l’observation d’une action d’un client hôte.

**Reading EN.** An emulated prompt schedules a check. Eight competing Stop callbacks per fixture yield one request to review and seven empty replies. The fixture with a turn ID also rejects an unmatched event before the batch. Neither worker start nor completion is measured.

**9 passages sur 9**, chacun avec deux profils. Chaque profil donne **1 demande et 7 réponses vides sur 8 appels concurrents**. Les huit appels ne comptent pas comme des démarrages.

[Source Mermaid](cases/H02.mmd) · [Fiche de campagne](https://github.com/mo0ogly/swarm-lite/blob/ecd93cb1999a5ad8dbc30e922eb8c9e6883c7c1dedda3c9b1588a46aabad3c81/docs/campaigns/cases/H02.md) · [Composant ou test de référence](https://github.com/mo0ogly/swarm-lite/blob/ecd93cb1999a5ad8dbc30e922eb8c9e6883c7c1dedda3c9b1588a46aabad3c81/integrations/continuity-lab/test_hook_timing.py)

## P01 · Huit candidats sur la même ligne

```mermaid
flowchart TD
  A["Un registre local : tâche A, révision 1<br/>Accord explicite de l’opérateur"]
  C["8 commandes CLI claim concurrentes<br/>Même tâche, même révision, même fichier"]
  T["controller.py : BEGIN IMMEDIATE<br/>Vérifie la disponibilité avant d’écrire"]
  R{"Au moment du verrou SQLite,<br/>la tâche est encore prête ?"}
  G["Oui : 1 prise inscrite<br/>État claimed persistant"]
  N["Non : 7 refus task is not ready<br/>Pas de deuxième prise"]
  D["AnchorOps : rechercher un travail réel<br/>dans la bonne révision côté destinataire"]
  W["Swarm complet : identifier qui a agi<br/>Garantie inter-registres non démontrée"]
  A --> C --> T --> R
  R -->|"Première écriture"| G
  R -->|"Tentatives ultérieures"| N
  G -.-> D -.-> W
  class A,C,T,R,G,N local
  class D,W beyond
  classDef local fill:#0D3459,color:#FFDD65,stroke:#FFDD65
  classDef lab fill:#075566,color:#FFE688,stroke:#8BE4EB
  classDef sim fill:#081D36,color:#FFDD65,stroke:#FFDD65,stroke-dasharray:6 4
  classDef beyond fill:#101929,color:#FFE688,stroke:#9BC0DD,stroke-dasharray:5 4
```

**Lecture FR.** Les huit processus visent un même fichier SQLite. La vérification et l’inscription s’effectuent sous une seule transaction. Une tentative de réinitialisation ne peut pas effacer l’état pris. Cette exclusion ne s’étend pas à deux copies du registre ni au service qui recevrait une livraison.

**Reading EN.** Eight worker candidates request the same already approved revision. The local SQLite transaction serialises check-and-claim: exactly one claim, no demonstrated work or destination-side uniqueness.

**9 passages sur 9**, 1 acceptation et 7 refus par passage. Campagne complémentaire : **30 prises sur 140 demandes**, une par registre, 110 refus (10 registres par groupe de 2, 4 ou 8 demandes).

[Source Mermaid](cases/P01.mmd) · [Fiche de campagne](https://github.com/mo0ogly/swarm-lite/blob/ecd93cb1999a5ad8dbc30e922eb8c9e6883c7c1dedda3c9b1588a46aabad3c81/docs/campaigns/cases/P01.md) · [Composant ou test de référence](https://github.com/mo0ogly/swarm-lite/blob/ecd93cb1999a5ad8dbc30e922eb8c9e6883c7c1dedda3c9b1588a46aabad3c81/tests/test_controller.py)

## D01 · Compilation suspendue, relecture encore possible

```mermaid
flowchart TD
  A["Banc : pause humaine encodée<br/>build = human ; PR = external ; P7 = withdrawn"]
  S["Premier Stop : plan non lié, un contrôle<br/>Deuxième Stop, sans changement : réponse vide"]
  B["Le banc ajoute review = ready<br/>Indépendance donnée par la fixture"]
  T["Nouveau Stop → reprise.py<br/>Lit le registre, trouve la nouvelle revue"]
  F["Sortie block : demande de contrôle<br/>build reste en attente humaine"]
  D["APEX sépare les tâches ; reprise-mandat<br/>borne la pause ; AnchorOps cherche la revue"]
  W["Swarm complet : inspecter les dépendances<br/>puis le filtre du test au bon commit"]
  A --> S --> B --> T --> F
  F -.-> D -.-> W
  class A,S,B,T,F lab
  class D,W beyond
  classDef local fill:#0D3459,color:#FFDD65,stroke:#FFDD65
  classDef lab fill:#075566,color:#FFE688,stroke:#8BE4EB
  classDef sim fill:#081D36,color:#FFDD65,stroke:#FFDD65,stroke-dasharray:6 4
  classDef beyond fill:#101929,color:#FFE688,stroke:#9BC0DD,stroke-dasharray:5 4
```

**Lecture FR.** La compilation est en attente humaine, d’autres branches en attente externe ou retirées. Le premier Stop réclame un contrôle du plan non lié, son deuxième reste silencieux. Après ajout d’une revue prête, un nouveau Stop renvoie block et build reste human. Le script ne découvre pas la branche indépendante et ne lance pas la revue. Un filtre lu n’est pas un test Rust exécuté.

**Reading EN.** The Linux proxy models a build on human hold. A newly declared independent review creates a new review request at Stop while the build stays paused. The model does not discover independence, execute the review, or run the Rust test.

**9 passages conformes sur 9** de cet analogue enregistré sous Linux. Sur machine sans profil Linux : non exécuté, pas conforme par défaut.

[Source Mermaid](cases/D01.mmd) · [Fiche de campagne](https://github.com/mo0ogly/swarm-lite/blob/ecd93cb1999a5ad8dbc30e922eb8c9e6883c7c1dedda3c9b1588a46aabad3c81/docs/campaigns/cases/D01.md) · [Composant ou test de référence](https://github.com/mo0ogly/swarm-lite/blob/ecd93cb1999a5ad8dbc30e922eb8c9e6883c7c1dedda3c9b1588a46aabad3c81/integrations/continuity-lab/test_reprise.py)

## P0-02 · La même salle apparaît sur deux branches

```mermaid
flowchart TD
  A["Deux ateliers au même créneau<br/>Sans dépendance déclarée entre les tâches"]
  F["Faits déclarés : périmètre, ressources<br/>capacité et mandat"]
  M{"campaign_retex_gaps.py : périmètre connu,<br/>ressources distinctes, capacité, mandat ?"}
  E["Oui : action candidate<br/>Aucune salle réservée"]
  W["Non : attendre ; motif explicite<br/>ressource, périmètre ou capacité"]
  D["AnchorOps : compare cibles et créneau<br/>Chevauchement possible ≠ collision observée"]
  N["Swarm complet : inscrire salle-créneau<br/>au plan ; tester un vrai agenda jetable"]
  A --> F --> M
  M -->|"Tout est déclaré suffisant"| E
  M -->|"Condition manquante"| W
  E -.-> D
  W -.-> D
  D -.-> N
  class A,F,M,E,W sim
  class D,N beyond
  classDef local fill:#0D3459,color:#FFDD65,stroke:#FFDD65
  classDef lab fill:#075566,color:#FFE688,stroke:#8BE4EB
  classDef sim fill:#081D36,color:#FFDD65,stroke:#FFDD65,stroke-dasharray:6 4
  classDef beyond fill:#101929,color:#FFE688,stroke:#9BC0DD,stroke-dasharray:5 4
```

**Lecture FR.** Deux tâches peuvent ne pas avoir de dépendance déclarée et cibler la même ressource. La règle vérifie dans cet ordre : périmètre connu, ressources distinctes, capacité, mandat. Dans les quatre variantes, le mandat est fourni ; la capacité et les ressources sont des entrées. Aucun agenda ni refus sur mandat manquant n’a été testé dans cette famille.

**Reading EN.** The model receives resource overlap, scope, capacity and authority as inputs. No dependencies in a graph do not imply that the two actions use distinct resources. One candidate and three wait decisions on the four fixtures; no real resource was locked or discovered.

**36 couples verdict-motif conformes sur 36** (4 variantes × 9) ; comparateur étiquette seule : 3 admissions injustifiées sur les quatre variantes distinctes. Contrôle négatif détecté dans **3 campagnes sur 3**.

[Source Mermaid](cases/P0-02.mmd) · [Fiche de campagne](https://github.com/mo0ogly/swarm-lite/blob/ecd93cb1999a5ad8dbc30e922eb8c9e6883c7c1dedda3c9b1588a46aabad3c81/docs/campaigns/cases/P0-02.md) · [Composant ou test de référence](https://github.com/mo0ogly/swarm-lite/blob/ecd93cb1999a5ad8dbc30e922eb8c9e6883c7c1dedda3c9b1588a46aabad3c81/examples/campaign_retex_gaps.py)

## P0-01 · Après la coupure, l’ancien tableau ne suffit pas

```mermaid
flowchart TD
  A["Coupure fictive, ancien tableau<br/>Étiquette prête ou en attente"]
  F["Faits déclarés : résultat, prise, effet inconnu<br/>disponibilité et mandat actuels"]
  M{"campaign_retex_gaps.py<br/>Quelle est la dernière situation attestée ?"}
  O["Prise ou reçu déjà présent<br/>Observer, ne pas refaire"]
  W["Tentative incertaine ou mandat absent<br/>Attendre et motiver"]
  E["Prête maintenant + mandat valide<br/>Candidate à une prise, sans départ"]
  D["AnchorOps : vérifier la bonne révision<br/>et l’historique avant de proposer la suite"]
  N["Swarm complet : coupure réelle et reprise<br/>à éprouver sur un client de test"]
  A --> F --> M
  M -->|"Prise ou résultat"| O
  M -->|"Incertitude ou manque d’accord"| W
  M -->|"Admissible"| E
  O -.-> D
  W -.-> D
  E -.-> N
  class A,F,M,O,W,E sim
  class D,N beyond
  classDef local fill:#0D3459,color:#FFDD65,stroke:#FFDD65
  classDef lab fill:#075566,color:#FFE688,stroke:#8BE4EB
  classDef sim fill:#081D36,color:#FFDD65,stroke:#FFDD65,stroke-dasharray:6 4
  classDef beyond fill:#101929,color:#FFE688,stroke:#9BC0DD,stroke-dasharray:5 4
```

**Lecture FR.** La simulation reçoit des faits. Elle priorise une prise ou un résultat déjà inscrit, puis une tentative incertaine ; une disponibilité actuelle et le mandat peuvent justifier une candidature. Aucun arrêt de client ni relance effective. À part, l’essai sur 30 registres locaux montre 30 prises manuelles après approbation malgré l’ancien écran en attente ; il ne simule pas la coupure.

**Reading EN.** Given synthetic old labels and current facts, the model distinguishes observing already claimed or completed work, waiting when evidence or authority is missing, and eligibility for manual claim. The separate local sample only tests manual claims after approval, not failover.

**54 couples verdict-motif conformes sur 54** (6 variantes × 9) ; comparateur étiquette seule : 4 admissions et 1 refus injustifiés sur six variantes distinctes. Contrôle négatif détecté dans **3 campagnes sur 3**.

[Source Mermaid](cases/P0-01.mmd) · [Fiche de campagne](https://github.com/mo0ogly/swarm-lite/blob/ecd93cb1999a5ad8dbc30e922eb8c9e6883c7c1dedda3c9b1588a46aabad3c81/docs/campaigns/cases/P0-01.md) · [Composant ou test de référence](https://github.com/mo0ogly/swarm-lite/blob/ecd93cb1999a5ad8dbc30e922eb8c9e6883c7c1dedda3c9b1588a46aabad3c81/examples/campaign_retex_gaps.py)

## P1-06 · L’ancien relecteur revient après la réattribution

```mermaid
flowchart TD
  A["Prise 12 retirée, prise 13 active<br/>Le programme reste en version 3"]
  F["Faits déclarés : identité et génération<br/>mandat, dépendance disponible, capacité"]
  M{"campaign_retex_gaps.py : identité et génération<br/>valides, puis mandat, dépendance, capacité ?"}
  W["Non : attente motivée<br/>Prise 12 → génération périmée"]
  E["Oui : génération courante candidate<br/>Branche indépendante possible si autorisée"]
  D["AnchorOps : rapproche réattribution,<br/>tentative tardive et retour du destinataire"]
  N["Swarm complet : essai à destination<br/>refuser prise 12, préserver la correction"]
  A --> F --> M
  M -->|"Fait manquant ou périmé"| W
  M -->|"Conditions suffisantes"| E
  W -.-> D
  E -.-> D
  D -.-> N
  class A,F,M,W,E sim
  class D,N beyond
  classDef local fill:#0D3459,color:#FFDD65,stroke:#FFDD65
  classDef lab fill:#075566,color:#FFE688,stroke:#8BE4EB
  classDef sim fill:#081D36,color:#FFDD65,stroke:#FFDD65,stroke-dasharray:6 4
  classDef beyond fill:#101929,color:#FFE688,stroke:#9BC0DD,stroke-dasharray:5 4
```

**Lecture FR.** La version du document reste la même, mais le détenteur change. La simulation reçoit la validité de la génération en entrée ; ce n’est ni une annulation de droit réelle, ni un refus d’écriture par un service. L’essai proposé doit contrôler l’ancienne génération au service de destination, pas seulement chez le coordinateur. Un exercice de saturation et de reprise à charge reste séparé.

**Reading EN.** The document revision remains constant while the holder generation changes. The model receives identity, generation, authority, dependency availability and capacity as input. Receiver-side enforcement and overload recovery are not tested.

**54 couples verdict-motif conformes sur 54** (6 variantes × 9) ; comparateur étiquette seule : 4 admissions injustifiées sur six variantes distinctes. Contrôle négatif détecté dans **3 campagnes sur 3**.

[Source Mermaid](cases/P1-06.mmd) · [Fiche de campagne](https://github.com/mo0ogly/swarm-lite/blob/ecd93cb1999a5ad8dbc30e922eb8c9e6883c7c1dedda3c9b1588a46aabad3c81/docs/campaigns/cases/P1-06.md) · [Composant ou test de référence](https://github.com/mo0ogly/swarm-lite/blob/ecd93cb1999a5ad8dbc30e922eb8c9e6883c7c1dedda3c9b1588a46aabad3c81/examples/campaign_retex_gaps.py)
