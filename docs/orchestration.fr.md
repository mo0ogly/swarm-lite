# Une tâche prête ne s’est pas forcément exécutée
**Swarm-Lite · Architecture et démonstration · Brouillon pour janvier 2027**

Le problème que je cherchais à résoudre : quand une tâche déjà autorisée devient prête, elle doit démarrer une seule fois, ou je dois pouvoir expliquer pourquoi elle attend. L’approche d’AnchorOpt m’a servi à analyser les anomalies. Elle ne m’a pas fourni un ordonnanceur de production. Swarm-Lite en propose deux briques limitées : un lecteur de traces et un contrôleur local de coordination. Aucun des deux ne démarre un agent à lui seul.

[English](orchestration.en.md) · [Installation](../INSTALL.fr.md) · [Article LinkedIn](https://www.linkedin.com/pulse/jai-confi%25C3%25A9-la-coordination-%25C3%25A0-une-ia-pourquoi-est-ce-encore-pizzi-ftgde/)

## Du workflow à l’orchestration

Le workflow décrit comment une tâche avance : partir d’un objectif, lire les entrées, produire un résultat, vérifier ce résultat. L’orchestration ajoute des questions entre tâches et entre agents : quelles dépendances sont satisfaites ? Qui peut agir, dans quel périmètre et jusqu’à quand ? À qui remettre le résultat ? Quelle preuve permet de passer à la suite ? Choisir un outil peut déjà orchestrer des appels ; ici, « orchestration » vise la coordination du travail et des responsabilités.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart LR
  subgraph W["Workflow · une tâche"]
    A["Objectif"] --> B["Étapes"] --> C["Résultat contrôlé"]
  end
  subgraph O["Orchestration · entre tâches"]
    D["Dépendances et mandat"] --> E["Qui prend la suite ?"] --> F["Remise et preuve"] --> G["Suivre, attendre ou escalader"]
  end
  C -.->|résultat à remettre| F
  classDef base fill:#0D3459,color:#FFFFFF,stroke:#9BC0DD,stroke-width:1.5px
  classDef choix fill:#5B3A8C,color:#FFFFFF,stroke:#D6C2F5,stroke-width:1.5px
  classDef bien fill:#1B5E20,color:#FFFFFF,stroke:#A5D6A7,stroke-width:1.5px
  class A,B,D,F,G base
  class E choix
  class C bien
```

## Ce que le cas Swarm met en évidence

Dans le cas présenté dans l’article, une compilation était en pause, mais la revue des sources et la préparation d’un essai restaient possibles. Cinq consultations du statut n’ont pas fait avancer le correctif. La relance humaine n’a apporté ni nouveau droit ni information technique. Il fallait distinguer une dépendance réelle d’une simple attente.

La revue a séparé **le test attendu** du **test sélectionné** par la commande, sur la même révision. Une lecture du code a montré que l’ancienne commande ciblait un autre cas. La préparation corrigée ne vaut pas exécution : vérifier ensuite le cas de référence, le refus du cas modifié et le retour au cas nominal, pour écarter un refus systématique. Le correctif immédiat répare le filtre ; le retour d’expérience change les preuves demandées dès le lot suivant. Mesurer séparément le temps de relance et celui d’entretien du harnais, sans extrapoler un gain à partir d’un seul récit.

## Deux objets différents : le harnais Swarm et Swarm-Lite

Le [récit Swarm](https://swarm-agentic.com/articles/swarm-orchestration-harnais/fr.html) documente un harnais autour d’un tour actif : le client signale `Stop`, un programme Python consulte un registre SQLite, et le coordinateur rapproche les tâches, leurs révisions et les résultats reçus. Une skill est une fiche de méthode que l’agent consulte. La skill d’orchestration `reprise-mandat` peut consulter `AnchorOps` si la trace ne suffit pas à expliquer l’incident. AnchorOps fait du diagnostic en lecture seule. Le mandat décrit qui peut faire quoi, où et quand : être prêt ou être en mesure d’agir ne donne pas un droit d’agir.

Dans [AnchorOpt, §3.1 et fig. 1](https://arxiv.org/html/2612.25069v1), une ancre désigne un point d’intervention et la combinaison du signal, de la politique et de l’opérateur associés. Un **hook** est un mécanisme d’appel à un événement déterminé ; **hook et code appelé** peuvent jouer ensemble un rôle analogue à l’ancre. Les deux termes ne sont pas synonymes : un hook n’établit ni la pertinence du signal ni la qualité de la politique. Les auteurs expérimentent l’optimisation de contrôles autour de boucles existantes. AnchorOps est le nom de notre méthode de diagnostic, pas le système d’optimisation des auteurs.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart LR
  subgraph S["Swarm · contexte du retour d’expérience"]
    A["Tour actif / événement Stop"] --> B["Contrôle Python / registre"]
    B --> C["Coordinateur · revue des attributions"]
    C -.->|trace ambiguë| D["AnchorOps · diagnostic"]
  end
  subgraph L["Swarm-Lite · démonstration indépendante"]
    E["Fichier JSONL fictif"] --> F["Validation et synthèse hors ligne"]
    F --> G["Ce qui est consigné / ce qui manque"]
  end
  classDef base fill:#0D3459,color:#FFFFFF,stroke:#9BC0DD,stroke-width:1.5px
  classDef attente fill:#7A4100,color:#FFFFFF,stroke:#FFCC80,stroke-width:1.5px
  class A,B,C,E,F,G base
  class D attente
```

Prenons un exemple : si Swarm accuse réception d’un message Dot, ce reçu établit une transmission et une réponse. Il ne prouve ni un réveil sans sollicitation, ni le démarrage exactement une fois d’une tâche prête, ni la réalisation d’un effet. Dans le récit public, le résultat d’une revue arrive avant `Stop` : ce dernier ne peut pas avoir déclenché cette revue. Un hook qui n’est pas appelé après la fermeture d’un fil ne peut pas, à lui seul, le réveiller.

## Une échelle de preuve, pas un score de confiance

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart LR
  A["Événement accepté"] --> B["Décision consignée"] --> C["Action observée"] --> D["Effet déclaré confirmé"]
  C -.->|ne suffit pas| E["Effet externe vérifié indépendamment"]
  D -.->|ne suffit pas non plus| E
  classDef base fill:#0D3459,color:#FFFFFF,stroke:#9BC0DD,stroke-width:1.5px
  classDef attente fill:#7A4100,color:#FFFFFF,stroke:#FFCC80,stroke-width:1.5px
  class A,B,C,D base
  class E attente
```

Les quatre premières cases sont des déclarations structurées, pas des attestations d’authenticité. Les parents relient les étapes à la même tâche et à la même révision. Si la trace sélectionnée manque ou contient plusieurs branches, le résumé rend `unknown` plutôt que de choisir. Il n’authentifie personne, ne consulte ni client ni système cible, ne vérifie pas les signatures et ne prend aucune décision d’autorisation.

## Démo (6 minutes, ni compte ni LLM)

Ce scénario se suffit à lui-même et peut s’insérer dans une présentation ou un atelier. Il ne suppose ni créneau confirmé ni accès au Swarm d’exploitation.

1. **0:00–1:00.** Demander : « Une commande indique qu’une action a été observée. Le catalogue a-t-il changé ? » Utiliser uniquement le fichier fictif.
2. **1:00–2:30.** Exécuter les deux premières commandes. Montrer trois événements uniques, puis `state: action_observed`, `effect_confirmed: 0`. La structure est valide ; l’effet n’est pas établi.
3. **2:30–3:30.** Exécuter la troisième commande. On sélectionne une autre révision : `unknown`, motif `no_events`. Absence de preuve n’est ni échec ni réussite.
4. **3:30–5:00.** Sur le schéma, dessiner deux branches plausibles d’une même révision. Demander si une preuve peut combler l’autre branche. Non : plusieurs branches donnent `unknown` (`multiple_branches`). Un vrai contrôle d’effet interrogerait indépendamment la source de référence autorisée.
5. **5:00–6:00.** Revenir à la réception Dot : quelle trace manque pour montrer une reprise sans intervention humaine ? Un événement de reprise relié à la première action utile et au résultat de la même tâche, en distinguant tout déclenchement manuel.

```sh
python -m swarm_lite validate examples/catalogue.jsonl
python -m swarm_lite summarize examples/catalogue.jsonl --task catalogue --revision 1
python -m swarm_lite summarize examples/catalogue.jsonl --task catalogue --revision 2
```

**Conclusion.** Swarm-Lite n’est ni le harnais Swarm ni un agent autonome. L’essai local contrôle l’interprétation de traces synthétiques. Il ne valide ni une intégration réelle ni le réveil d’un fil arrêté. La bonne suite n’est pas de prétendre que le système fonctionne, mais de nommer la preuve qui manque.

## Du diagnostic à l’orchestration contrôlée

Le [guide d’orchestration contrôlée](CONTROLLED-ORCHESTRATION.fr.md) décrit un mécanisme distinct, piloté à la main. L’analyseur de traces reste en lecture seule. Le contrôle consigne les dépendances, l’autorisation sur la révision exacte, la prise en charge exclusive, le résultat et le reçu ; il ne lance aucun travail. Le guide propose une démonstration de conférence sur données fictives.
