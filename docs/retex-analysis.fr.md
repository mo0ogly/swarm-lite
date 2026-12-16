# Trois diagnostics d’orchestration : sélectionner, dater, attribuer

[Navigateur RETEX](retex-lab.fr.md) · [Annexe exécution et audit](test-map.fr.md)

[Retour à l’atelier](retex-lab.fr.md) · [English](retex-analysis.en.md)

Ce chapitre sépare les constats historiques des exemples pédagogiques fictifs ci-dessous. Les exemples décrivent les pièces nécessaires pour conclure ; ils ne sont ni des traces de production ni des exécutions supplémentaires. Le [RETEX public](https://swarm-agentic.com/articles/swarm-orchestration-harnais/fr.html) et la [carte d’essais de la branche, figée au commit 5a34b03](https://github.com/mo0ogly/swarm-lite/blob/5a34b033e86ec38c710574b3ec0476aaf10cac06a5bf872e363a5f0897181d24/docs/test-map.fr.md) distinguent les constats R1, R2 et B r7/reçu r6.

<a name="case-d01"></a>

## R1. Une compilation suspendue n’interdit pas toute revue

**D01 · Périmètre :** Historique : filtre relu, test Rust non exécuté.

**Constat historique.** Le filtre sélectionnait, à la lecture du code, le cas prévu. Ni le test ni le refus attendu n’ont été observés. La suspension visait la compilation, pas la revue indépendante.

**Exemple original.** L’équipe prépare un import de fiches de salle. La compilation et le test sont suspendus ; la revue du code est autorisée. Le sélecteur exact vise `test_refuse_revision_obsolete`. La source contient aussi `test_refuse_revision_absente`. Vérifier le mode de comparaison et l’identifiant qualifié à partir de la révision du code visée : un simple préfixe commun ne permettrait pas de distinguer les deux. La revue peut livrer cette conclusion maintenant ; elle ne peut pas lancer le binaire, ni écrire « le refus est passé ».

```mermaid
flowchart LR
    M["Mandat : revue autorisée"] --> V["Comparer filtre, définition et révision"]
    M --> C["Compilation et exécution suspendues"]
    V --> R["Sélection statique documentée"]
    C --> N["Aucun verdict d'exécution"]
```

**Preuve décisive.** Filtre exact, emplacement de la définition au même commit, sémantique du sélecteur et mandat qui distingue revue et exécution. Cette chaîne prouve une sélection attendue, pas un résultat observé. **Contrôles négatifs.** Filtre trop large → ambiguïté ; mauvaise révision → conclusion non transférable ; revue dépendante d’un binaire indisponible → attendre cette dépendance, sans étendre l’arrêt aux tâches indépendantes. La branche vérifie la séparation des états dans `test_reprise.py::test_build_hold_with_ready_independent_review` ; elle ne rejoue pas le test de l’article.

<a name="case-d02"></a>

## R2. Une remise antérieure à Stop n’a pas été déclenchée par ce Stop

**D02 · Périmètre :** Diagnostic historique de chronologie.

**Constat historique.** La remise a été reçue avant Stop. Cela exclut ce Stop comme déclencheur du résultat, sans établir le véritable déclencheur.

**Exemple original.** Une relecture de fiche salle porte la référence `relecture-m01-r4`. Le destinataire l’enregistre en position 41 dans une trace ordonnée ; le Stop du parent figure en position 45. Un résumé en position 47 affirme que « Stop a lancé la relecture ». Le reçu contredit cette attribution. Si l’on veut identifier le déclencheur, il faut rechercher une première action corrélée en amont et distinguer l’auteur de la relecture, son déclencheur et son destinataire.

```mermaid
sequenceDiagram
    participant A as Producteur
    participant D as Destinataire
    participant P as Parent
    A->>D: Remise r4
    D->>D: Reçu r4, position 41
    P->>P: Stop, position 45
    Note over P,D: Ce Stop est trop tardif pour avoir causé la remise
```

**Preuve décisive.** Le reçu et le Stop sont corrélés à la bonne tâche/révision et à un ordre vérifiable (séquence commune ou relation causale attestée, pas deux horloges non rapprochées). **Contrôles négatifs.** Reçu de r3, promesse d’envoi ou fuseau/horloge non rapprochés → ordre non établi ; Stop avant reçu → causalité toujours non démontrée ; doublon de Stop → ne pas réexpédier une remise. Le test `test_reprise.py::test_duplicate_delivery_and_repeated_stop` couvre le contrôle de répétition, pas la chronologie historique. Le RETEX public reste la source de l’ordre historique.

<a name="case-d03"></a>

## AnchorOps. Un rappel r7 et un reçu r6 ne valent pas une preuve r7

**D03 · Périmètre :** Diagnostic historique ; rejet portable hors révision.

**Constat historique.** B r7 a été déclarée prête ; un rappel a été consommé, mais le seul reçu concernait r6. AnchorOps a demandé la première action r7 et le reçu du destinataire r7, sans agir.

**Exemple original.** B prépare la fiche d’inventaire d’une salle. r6 concernait M01 ; r7 corrige la salle en M02. Le registre dit « r7 prête », puis « rappel consommé ». Le tableau affiche un reçu signé « M01/r6 ». La conclusion n’est ni « r7 livrée » ni « r7 certainement jamais démarrée » : le démarrage et l’effet r7 ne sont pas établis. Demander l’identifiant de la première action de r7, puis un reçu corrélé à la bonne salle et révision. Si l’effet attendu est visible chez un destinataire, il reste à établir par une lecture indépendante autorisée.

```mermaid
flowchart TD
    R["B r7 prête"] --> H["Rappel r7 consommé"]
    H --> U["Démarrage et effet r7 non établis"]
    O["Reçu M01 / r6"] --> X["Révision obsolète pour M02 / r7"]
    X --> U
    U --> A["Rechercher première action r7"]
    A --> E["Rechercher reçu destinataire r7 et effet distinct"]
```

**Preuve décisive.** Une chaîne de corrélation tâche–révision–action–reçu, avec destination et effet attendus. **Contrôles négatifs.** Reçu r6 ; reçu sans première action corrélable ; rappel consommé sans autre trace ; révocation postérieure au rappel mais antérieure à la première action. Dans chaque cas, ne pas promouvoir le statut sans preuve et ne pas rejouer sur une trace incertaine. `test_pending.py::test_recovers_consumed_ready_without_writes` couvre la lecture après consommation ; `test_reprise.py::test_new_human_instruction_and_delayed_event` couvre l’événement périmé après retrait ; `test_criteria.py::test_loss_or_revision_change` couvre la dérive de révision. Aucun ne montre le réveil d’un fil fermé dans un client réel.

## Ce que l’on reprend d’AnchorOpt

[AnchorOpt, prépublication v1, fig. 1 et §3.1–3.2](https://arxiv.org/html/2612.25069v1) distingue des points d’intervention avant génération, avant exécution et après exécution. Dans ces trois cas, la question est : **quel événement rend quel signal observable, quelle décision ce signal autorise-t-il, et quelle preuve manque encore ?** Le hook donne un point d’appel ; le contrôle inclut aussi le signal, la règle et l’opération possible. Stop est ici un événement de fin de tour, pas un contrôle après chaque outil. AnchorOps est un diagnostic en lecture seule inspiré de cette séparation, ni une réimplémentation de l’optimiseur scientifique ni un mécanisme de reprise automatique.
