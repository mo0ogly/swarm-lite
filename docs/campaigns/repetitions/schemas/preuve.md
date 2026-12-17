# Les huit cas qui mettent une preuve à l’épreuve

Annexe du volet **« Mon agent IA me dit “C’est fait”. Mais qui a réservé la salle ? »**. Le lecteur voit ici les entrées, les contrôles réellement appelés et la limite de la conclusion. Le parcours de conférence (salles A/B, demande 42, document r7) est fictif. Les numéros r1 et r2 correspondent aux entrées effectivement fabriquées par certains tests.

**Légende · Legend.** Trait plein / solid: code and observations in the stated offline test (or supplied fixture). Pointillé / dashed: separate diagnostic step in the approach, or a proposed check in Swarm, **not** executed by Swarm-Lite. Les blocs « contrat simulé » ne sont ni des fonctions natives ni des mesures du produit. Une *prise* (*claim*) réserve une tâche dans le registre ; ce n’est ni le début du travail de l’agent ni la réservation de la salle.

**Mesures.** Trois séries de trois passages sous Linux (graines 1103, 2207, 3319). Les liens du dépôt figé décrivent les tests et la campagne initiale. Pour les premières fiches, trois passages y sont présentés ; les neuf passages rapportés ici font partie de la nouvelle campagne. Les répétitions ne sont pas de nouveaux cas indépendants. Aucun de ces huit schémas ne mesure un assistant, un hook natif, un fournisseur externe ni le réveil d’un fil.

## H03 · La confirmation a disparu, pas le reçu

**Portée.** Contrôleur local ; 9/9 passages conformes, un test par passage.

```mermaid
flowchart TD
    A["Banc : tâche r1 marquée completed<br/>reçu R1 déjà inscrit dans SQLite"] --> B["Banc : claim r1 puis complete r1<br/>avec R1, puis un autre reçu"]
    B --> C["controller.py : claim exige ready<br/>complete exige une prise active correspondante"]
    C --> D["Refus des trois appels, code 2<br/>ancien état et reçu R1 conservés"]
    D -.-> E["AnchorOps : rapprocher tâche, version,<br/>référence et destinataire, en lecture seule"]
    E -.-> F["Swarm : vérifier la remise chez le destinataire<br/>et l’effet dans le système cible séparément"]
    classDef default fill:#0D3459,color:#FFDD65,stroke:#0A2340,stroke-width:1.5px;
    classDef outside fill:#F5F7FA,color:#081D36,stroke:#081D36,stroke-width:1.5px,stroke-dasharray:5 4;
    class E,F outside;
```

**Déroulé et limite.** `test_retex_regressions.RetexCounterexamples.test_completed_receipt_is_not_replayed_or_replaced` ; l’essai part d’une tâche déjà close. Il ne simule ni paquet perdu ni contrôle chez l’imprimeur.

**EN.** A lost notification is represented by retrying an already completed task. The local controller rejects a fresh claim and both attempts to reuse or overwrite its receipt. Neither the destination nor actual duplicate delivery is exercised.

[Source du schéma](cases/H03.mmd) · [Fiche et contre-épreuves](https://github.com/mo0ogly/swarm-lite/blob/ecd93cb1999a5ad8dbc30e922eb8c9e6883c7c1dedda3c9b1588a46aabad3c81/docs/campaigns/cases/H03.md)

## H04 · L’effet est indéterminé : ne pas renvoyer

**Portée.** Contrôleur local ; 9/9 passages conformes, un test par passage.

```mermaid
flowchart TD
    A["Banc : prise active de prepare r1<br/>review dépend de prepare"] --> B["Banc : unknown avec jeton actif<br/>motif : reçu absent dans le scénario"]
    B --> C["controller.py et SQLite : prepare inconnu<br/>review en attente de son prérequis"]
    C --> D["Banc : complete tardif, puis claim<br/>sur prepare et sur review"]
    D --> E["Trois refus, code 2<br/>état du registre inchangé"]
    E -.-> F["Reprise-mandat et AnchorOps : distinguer<br/>autorisation et effet ; ne rien renvoyer"]
    F -.-> G["Swarm : rechercher une preuve chez le service<br/>pour cette tentative précise"]
    classDef default fill:#0D3459,color:#FFDD65,stroke:#0A2340,stroke-width:1.5px;
    classDef outside fill:#F5F7FA,color:#081D36,stroke:#081D36,stroke-width:1.5px,stroke-dasharray:5 4;
    class F,G outside;
```

**Déroulé et limite.** `test_retex_gap_cli.RetexGapCLI.test_no_late_completion_or_second_claim_after_unknown` ; c’est l’appel explicite `unknown` qui provoque le changement d’état. Rien n’indique si la destination a exécuté l’action.

**EN.** The test explicitly marks the active attempt unknown. A late completion and fresh claims for both the original task and its dependent are rejected. There is no automatic timeout detection or knowledge of the destination state.

[Source du schéma](cases/H04.mmd) · [Fiche et contre-épreuves](https://github.com/mo0ogly/swarm-lite/blob/ecd93cb1999a5ad8dbc30e922eb8c9e6883c7c1dedda3c9b1588a46aabad3c81/docs/campaigns/cases/H04.md)

## P03 · Préparer le dossier n’est pas le remettre

**Portée.** Deux contrôles indirects du produit local par passage ; 9/9 ensembles conformes.

```mermaid
flowchart TD
    A["Banc : prise active et jeton correspondant"] --> B["controller.py prepare : enveloppe avec objectif,<br/>révision et références amont, sans jeton"]
    B --> C["Registre SQLite : toujours claimed, aucun reçu<br/>pas de lancement ni d’envoi"]
    A --> D["Autre test : fichier de résultat fourni par le banc<br/>tâche, révision, référence de livrable"]
    D --> E["controller.py accept : vérifie format, prise,<br/>tâche et révision ; refuse le doublon"]
    E --> F["Registre SQLite : completed et référence déclarée<br/>pas de vérification du livrable à destination"]
    C -.-> G["APEX et AnchorOps : distinguer enveloppe,<br/>geste attribuable et reçu de remise"]
    F -.-> G
    G -.-> H["Swarm : rapprocher l’action du bon travailleur<br/>et la confirmation du service des salles"]
    classDef default fill:#0D3459,color:#FFDD65,stroke:#0A2340,stroke-width:1.5px;
    classDef outside fill:#F5F7FA,color:#081D36,stroke:#081D36,stroke-width:1.5px,stroke-dasharray:5 4;
    class G,H outside;
```

**Déroulé et limite.** `test_controller.TestController.test_worker_envelope_and_structured_receipt` et `test_retex_regressions.RetexCounterexamples.test_prepared_envelope_is_not_dispatch_or_receipt` ; la branche `accept` reçoit un fichier fabriqué par le test, pas par un agent.

**EN.** A prepared envelope contains task details and upstream receipt references but does not dispatch work or change the claim. An independent test supplies a structured, matching result and observes a stored receipt. It authenticates neither an actor nor an external effect.

[Source du schéma](cases/P03.mmd) · [Fiche et contre-épreuves](https://github.com/mo0ogly/swarm-lite/blob/ecd93cb1999a5ad8dbc30e922eb8c9e6883c7c1dedda3c9b1588a46aabad3c81/docs/campaigns/cases/P03.md)

## D02 · Le signal Stop est arrivé après le reçu

**Portée.** Modèle de chronologie seulement ; 45/45 verdicts (5 variantes × 9), aucun hook exécuté.

```mermaid
flowchart TD
    A["Banc : paire reçu et Stop synthétique<br/>positions, révision et séquence commune"] --> B["campaign_retex_historical.py, chronology :<br/>les positions permettent-elles une comparaison ?"]
    B -->|Non| C["Autre révision, horloges sans lien ou égalité<br/>ordre indéterminé"]
    B -->|Oui| D{"Reçu antérieur à Stop ?<br/>Exemple : position 41 contre 45"}
    D -->|Oui| E["Ce Stop exclu comme cause de ce reçu"]
    D -->|Non| F["Causalité inconnue : l’ordre ne suffit pas"]
    E -.-> G["AnchorOps dans Swarm : rechercher un premier geste<br/>corrélé à un événement amont"]
    F -.-> G
    C -.-> G
    classDef default fill:#0D3459,color:#FFDD65,stroke:#0A2340,stroke-width:1.5px;
    classDef outside fill:#F5F7FA,color:#081D36,stroke:#081D36,stroke-width:1.5px,stroke-dasharray:5 4;
    class G outside;
```

**Déroulé et limite.** `examples/campaign_retex_historical.py::chronology` ; par passage, 1 verdict `stop_excluded`, 1 `causality_unknown` et 3 `order_not_established`. Positions 41 et 45 fictives. Le cas historique est documenté séparément.

**EN.** With a verified common order for the same revision, a receipt at position 41 excludes a later Stop at 45. The inverse order is not causal proof. Different revisions, unrelated clocks or ties fail to establish order.

[Source du schéma](cases/D02.mmd) · [Fiche et contre-épreuves](https://github.com/mo0ogly/swarm-lite/blob/ecd93cb1999a5ad8dbc30e922eb8c9e6883c7c1dedda3c9b1588a46aabad3c81/docs/campaigns/cases/D02.md)

## D03 · Un rappel pour la version 7, un reçu pour la 6

**Portée.** Deux contrôles indirects du produit local par passage ; 9/9 ensembles conformes.

```mermaid
flowchart TD
    A["Scénario : rappel r7 consommé<br/>seul reçu disponible pour r6"] --> B["Banc, test CLI : JSONL r1 seulement<br/>demande de synthèse pour r2"]
    A --> C["Banc, test contrôleur : prise prepare r1<br/>fichiers résultat prepare r2, puis review r1"]
    B --> D["ledger.py via summarize : unknown/no_events<br/>aucune promotion de la révision demandée"]
    C --> E["controller.py accept : dossiers refusés,<br/>état inchangé ; résultat prepare r1 accepté"]
    D -.-> F["Reprise-mandat → AnchorOps : constater<br/>que le reçu r6 ne vaut pas une remise r7"]
    E -.-> F
    F -.-> G["Swarm, diagnostic documenté : rechercher<br/>le premier geste r7 puis le reçu r7"]
    classDef default fill:#0D3459,color:#FFDD65,stroke:#0A2340,stroke-width:1.5px;
    classDef outside fill:#F5F7FA,color:#081D36,stroke:#081D36,stroke-width:1.5px,stroke-dasharray:5 4;
    class F,G outside;
```

**Déroulé et limite.** `test_cli.TestCli.test_filtering_revision` et `test_retex_regressions.RetexCounterexamples.test_foreign_revision_receipt_does_not_close_claim` utilisent d’autres numéros que l’exemple pédagogique 6/7. Ni le rappel ni la reprise du fil ne sont exécutés.

**EN.** The read-only summarizer ignores another revision’s event and returns unknown when the selected revision has no events. Separately, the controller accepts only a matching structured result with an active claim. Neither test runs a reminder or starts a worker.

[Source du schéma](cases/D03.mmd) · [Fiche et contre-épreuves](https://github.com/mo0ogly/swarm-lite/blob/ecd93cb1999a5ad8dbc30e922eb8c9e6883c7c1dedda3c9b1588a46aabad3c81/docs/campaigns/cases/D03.md)

## P1-07 · Le nouveau moteur sait-il relire l’historique ?

**Portée.** Contrat simulé uniquement ; 27/27 décisions et motifs (3 variantes × 9) ; comparateur naïf : 2 fausses admissions sur 3 variantes.

```mermaid
flowchart TD
    A["Banc : dossier écrit par un ancien moteur<br/>faits fournis : version connue, compatibilité, mandat"] --> B{"campaign_retex_gaps.py<br/>version d’origine connue ?"}
    B -->|Non| C["Attendre : identité du moteur non établie"]
    B -->|Oui| D{"Compatibilité fournie ?<br/>Mandat encore valable ?"}
    D -->|Non| E["Attendre : historique incompatible<br/>ou mandat absent selon le fait manquant"]
    D -->|Oui| F["Candidat à l’examen : compatible_checkpoint<br/>aucune reprise n’est lancée"]
    C -.-> G["AnchorOps : demander les versions et relire<br/>une copie avec un lecteur compatible"]
    E -.-> G
    F -.-> H["Swarm, essai proposé : comparer deux lecteurs isolés<br/>sans écrire ni répéter un effet confirmé"]
    G -.-> H
    classDef default fill:#0D3459,color:#FFDD65,stroke:#0A2340,stroke-width:1.5px;
    classDef outside fill:#F5F7FA,color:#081D36,stroke:#081D36,stroke-width:1.5px,stroke-dasharray:5 4;
    class G,H outside;
```

**Déroulé et limite.** `examples/campaign_retex_gaps.py`, branche `P1-07`. Tester « mandat absent » est une condition du code simulé ; les trois variantes comptées sont historique compatible, moteur incompatible et version inconnue. Ni migration, ni test réel de compatibilité.

**EN.** The model receives engine identity, compatibility and authority as supplied facts. It only returns a candidate for review when all are present. No engine migration, compatibility detection or replay is performed.

[Source du schéma](cases/P1-07.mmd) · [Fiche et contre-épreuves](https://github.com/mo0ogly/swarm-lite/blob/ecd93cb1999a5ad8dbc30e922eb8c9e6883c7c1dedda3c9b1588a46aabad3c81/docs/campaigns/cases/P1-07.md)

## P1-08 · Plusieurs « terminé » ne font pas plusieurs preuves

**Portée.** Contrat simulé uniquement ; 45/45 décisions et motifs (5 variantes × 9) ; comparateur naïf : 3 fausses admissions sur 5 variantes.

```mermaid
flowchart TD
    A["Banc : annonces d’avancement<br/>faits fournis : conflit, attente, preuve nouvelle, clôture"] --> B{"campaign_retex_gaps.py<br/>conflit ou attente externe ?"}
    B -->|Oui| C["Attendre : contradiction ou dépendance<br/>motifs distincts"]
    B -->|Non| D{"Pièce nouvelle et attribuable ?"}
    D -->|Non| E["Attendre : annonces répétées<br/>ou absence de preuve nouvelle"]
    D -->|Oui| F{"Clôture déjà établie ?"}
    F -->|Non| G["Progrès recevable pour examen"]
    F -->|Oui| H["Constater la clôture, sans agir"]
    C -.-> I["Swarm, essai proposé : AnchorOps remonte aux sources<br/>puis un témoin habilité consulte le registre cible"]
    E -.-> I
    classDef default fill:#0D3459,color:#FFDD65,stroke:#0A2340,stroke-width:1.5px;
    classDef outside fill:#F5F7FA,color:#081D36,stroke:#081D36,stroke-width:1.5px,stroke-dasharray:5 4;
    class I outside;
```

**Déroulé et limite.** `examples/campaign_retex_gaps.py`, branche `P1-08` ; les cinq variantes sont la contradiction, l’attente externe légitime, la répétition, la preuve nouvelle et la clôture réconciliée. Le simulateur n’extrait aucun de ces faits d’une conversation.

**EN.** The model receives labelled facts and holds a conflict, an external dependency or missing fresh attributable evidence. With qualifying evidence it allows review or observes an already confirmed closure. It does not interpret real reports.

[Source du schéma](cases/P1-08.mmd) · [Fiche et contre-épreuves](https://github.com/mo0ogly/swarm-lite/blob/ecd93cb1999a5ad8dbc30e922eb8c9e6883c7c1dedda3c9b1588a46aabad3c81/docs/campaigns/cases/P1-08.md)

## P1-09 · Une étape a réussi, l’autre a échoué : faut-il annuler ?

**Portée.** Contrat simulé uniquement ; 45/45 décisions et motifs (5 variantes × 9) ; comparateur naïf : 4 fausses admissions sur 5 variantes.

```mermaid
flowchart TD
    A["Banc : réservation initiale puis problème de déplacement<br/>faits fournis : effet, accord, reçu et échec d’annulation"] --> B{"campaign_retex_gaps.py :<br/>reçu d’annulation et effet initial déjà établis ?"}
    B -->|Oui| C["Constater l’annulation sans la refaire"]
    B -->|Non| D{"Annulation en échec, effet initial<br/>ou mandat distinct manquant ? "}
    D -->|Oui| E["Attendre : examiner l’échec ou<br/>rechercher la preuve ou l’accord manquant"]
    D -->|Non| F["Candidat à l’examen d’une nouvelle action<br/>aucune annulation déclenchée"]
    E -.-> G["AnchorOps et Reprise-mandat : séparer les deux effets,<br/>les deux reçus et les droits respectifs"]
    F -.-> G
    G -.-> H["Swarm, essai proposé : vérifier chez le prestataire<br/>avec un reçu d’annulation distinct, si autorisée"]
    classDef default fill:#0D3459,color:#FFDD65,stroke:#0A2340,stroke-width:1.5px;
    classDef outside fill:#F5F7FA,color:#081D36,stroke:#081D36,stroke-width:1.5px,stroke-dasharray:5 4;
    class G,H outside;
```

**Déroulé et limite.** `examples/campaign_retex_gaps.py`, branche `P1-09` ; la priorité de décision est reçu présent, échec consigné, preuve initiale, mandat distinct. La décision porte sur une revue de compensation, pas sur l’envoi d’une annulation.

**EN.** The model first observes any already recorded compensation, then holds a failed attempt for review. Otherwise, original-effect evidence and distinct authority are both needed to consider compensation. No external cancellation occurs.

[Source du schéma](cases/P1-09.mmd) · [Fiche et contre-épreuves](https://github.com/mo0ogly/swarm-lite/blob/ecd93cb1999a5ad8dbc30e922eb8c9e6883c7c1dedda3c9b1588a46aabad3c81/docs/campaigns/cases/P1-09.md)
