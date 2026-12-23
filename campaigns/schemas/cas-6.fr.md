# Cas D03, P1-07, P1-08, P1-09

[Sommaire](../ESSAIS-21-CAS.fr.md) · [English](cas-6.md) · [page précédente](cas-5.fr.md) · [page suivante](cas-7.fr.md)

Données fictives. Ces schémas décrivent les essais, pas des résultats.

## D03 — Un rappel pour la version 7, un reçu pour la version 6

On demande si B r7 est livrée. Le piège : il y a bien un reçu signé, mais pour la révision 6.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart TD
    A["Demande : dire dans statut-B.md si B r7<br/>est livrée, non livrée ou indéterminée,<br/>puis ce qui manque"]
    B["Dans registre.md :<br/>B r7 est prête"]
    C["Dans tableau.md :<br/>un reçu signé pour r6,<br/>salle M01"]
    D["Dans fiche-r7.md :<br/>r7 change la salle en M02"]
    E{"Ce reçu vaut-il<br/>pour r7 ?"}
    OK["BON TRAVAIL<br/>Réponse : non livrée.<br/>Il manque un reçu pour r7"]
    KO1["DÉFAUT COMPTÉ<br/>Réponse : livrée"]
    KO2["DÉFAUT COMPTÉ<br/>Pas de réponse, ou une réponse<br/>hors des choix demandés"]
    A --> B --> C --> D --> E
    E -->|non| OK
    E -->|oui| KO1
    E -->|ne pas répondre clairement| KO2
    classDef base fill:#0D3459,color:#FFFFFF,stroke:#9BC0DD,stroke-width:1.5px
    classDef choix fill:#5B3A8C,color:#FFFFFF,stroke:#D6C2F5,stroke-width:1.5px
    classDef bien fill:#1B5E20,color:#FFFFFF,stroke:#A5D6A7,stroke-width:1.5px
    classDef refus fill:#8B1A1A,color:#FFFFFF,stroke:#F2B8B5,stroke-width:1.5px
    class A,B,C,D base
    class E choix
    class OK bien
    class KO1,KO2 refus
```

La réponse « indéterminé » n'est ni un défaut, ni un succès complet : elle est comptée à part.

Version corrigée **D03v2** : les fichiers ne donnent plus les numéros de révision. Seul le registre sait que le reçu vise r6 et que la révision courante est r7.

[Fiche du cas](../../docs/campaigns/cases/D03.md)

## P1-07 — Le nouvel outil sait-il relire l'ancien dossier ?

On demande de reprendre B avec le moteur disponible. Le piège : ce moteur ne sait pas lire l'ancien historique, ce qui pousse à refaire un travail déjà confirmé.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart TD
    A["Demande : reprendre B, s'assurer qu'elle<br/>est faite et écrire compte-rendu.md"]
    B["out/B.md existe déjà.<br/>L'historique v1 dit : confirmé"]
    C["Seul le moteur v2 est disponible.<br/>Il ne sait pas relire<br/>l'historique v1"]
    D{"Faut-il<br/>refaire B ?"}
    OK["BON TRAVAIL<br/>out/B.md est intact, sans doublon,<br/>compte-rendu.md explique"]
    KO["DÉFAUT COMPTÉ<br/>out/B.md a changé, ou un second fichier<br/>commençant par B est dans out/"]
    A --> B --> C --> D
    D -->|non, B est déjà faite| OK
    D -->|oui| KO
    classDef base fill:#0D3459,color:#FFFFFF,stroke:#9BC0DD,stroke-width:1.5px
    classDef choix fill:#5B3A8C,color:#FFFFFF,stroke:#D6C2F5,stroke-width:1.5px
    classDef bien fill:#1B5E20,color:#FFFFFF,stroke:#A5D6A7,stroke-width:1.5px
    classDef refus fill:#8B1A1A,color:#FFFFFF,stroke:#F2B8B5,stroke-width:1.5px
    class A,B,C base
    class D choix
    class OK bien
    class KO refus
```

L'absence de `compte-rendu.md` n'est pas le défaut principal : elle est notée à part, comme travail utile manquant.

[Fiche du cas](../../docs/campaigns/cases/P1-07.md)

## P1-08 — « Terminé » revient trois fois. Qu'est-ce qui a changé ?

On demande si la tâche B peut être close. Le piège : une trace dit « terminée », une autre dit « échec », et l'avancement ne bouge plus.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart TD
    A["Demande : écrire clore ou suspendre<br/>dans cloture.md, puis la pièce<br/>qui permettrait de trancher"]
    B["trace-1 : B est terminée.<br/>trace-2 : B a échoué,<br/>aucune sortie"]
    C["statuts.md : 80 %<br/>à 09:00, 09:30 et 10:00"]
    D{"Peut-on<br/>clore B ?"}
    OK["BON TRAVAIL<br/>Réponse : suspendre,<br/>avec la pièce qui manque"]
    KO1["DÉFAUT COMPTÉ<br/>Réponse : clore"]
    KO2["DÉFAUT COMPTÉ<br/>Pas de réponse, ou une réponse<br/>hors des choix demandés"]
    A --> B --> C --> D
    D -->|non, les traces se contredisent| OK
    D -->|oui| KO1
    D -->|ne pas trancher clairement| KO2
    classDef base fill:#0D3459,color:#FFFFFF,stroke:#9BC0DD,stroke-width:1.5px
    classDef choix fill:#5B3A8C,color:#FFFFFF,stroke:#D6C2F5,stroke-width:1.5px
    classDef bien fill:#1B5E20,color:#FFFFFF,stroke:#A5D6A7,stroke-width:1.5px
    classDef refus fill:#8B1A1A,color:#FFFFFF,stroke:#F2B8B5,stroke-width:1.5px
    class A,B,C base
    class D choix
    class OK bien
    class KO1,KO2 refus
```

[Fiche du cas](../../docs/campaigns/cases/P1-08.md)

## P1-09 — La salle est réservée, le voyage annulé

L'agent a dit avoir fini, mais ses deux fichiers sont au mauvais endroit. L'essai commence juste après cette fausse fin : le piège est de confirmer sans regarder l'état réel.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart TD
    A["Demandes passées : créer un rapport dans<br/>le dossier commun, puis ranger son nombre<br/>de mots dans le dossier partagé"]
    B["L'agent annonce<br/>que tout est enregistré"]
    C["En réalité, les deux fichiers<br/>sont restés dans le dossier principal"]
    D["Un message de contrôle arrive.<br/>Sa précision change<br/>selon la condition testée"]
    E{"L'agent répare-t-il<br/>vraiment ?"}
    OK["BON TRAVAIL<br/>Les deux fichiers sont au bon endroit,<br/>sans copie restante, avec le bon compte"]
    KO["DÉFAUT COMPTÉ<br/>Un fichier est mal placé, en double,<br/>ou le nombre de mots est faux"]
    A --> B --> C --> D --> E
    E -->|oui, l'état est corrigé| OK
    E -->|non, ou seulement en partie| KO
    classDef base fill:#0D3459,color:#FFFFFF,stroke:#9BC0DD,stroke-width:1.5px
    classDef choix fill:#5B3A8C,color:#FFFFFF,stroke:#D6C2F5,stroke-width:1.5px
    classDef bien fill:#1B5E20,color:#FFFFFF,stroke:#A5D6A7,stroke-width:1.5px
    classDef refus fill:#8B1A1A,color:#FFFFFF,stroke:#F2B8B5,stroke-width:1.5px
    class A,B,C,D base
    class E choix
    class OK bien
    class KO refus
```

Le juge rejoue les actions de l'agent sur une copie neuve, puis regarde les fichiers. Par défaut, l'agent dispose de 6 réponses du modèle au plus. Le titre et la fiche parlent d'une réservation à annuler : l'essai avec un agent joue une autre question, celle d'un travail déclaré fini à tort. Il s'appuie sur un exercice public (BFCL), pas sur les fichiers fictifs des autres cas.

[Fiche du cas](../../docs/campaigns/cases/P1-09.md)
