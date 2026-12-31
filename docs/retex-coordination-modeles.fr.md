# J’ai fait travailler ensemble ChatGPT, Claude et Gemini. Ce que j’ai appris sur la coordination des modèles frontières

![Coordonner ChatGPT, Claude et Gemini : retour d’expérience et autorécursivité supervisée](https://mo0ogly.github.io/swarm-lite/assets/retex-coordination-modeles/couverture.png)

**Retour d’expérience d’un ingénieur : faire coopérer des assistants qui ne partagent ni leur contexte, ni leur environnement d’exécution, ni toujours la même compréhension de leurs responsabilités.**

Un soir, je demande où en sont mes six agents cloud. Dans les fils Swarm que nous avions contrôlés, six tours étaient rendus et aucun remplaçant n'était visible. Ce relevé concernait les 50 fils cloud récents, pas la plateforme entière. Pourtant, j'ai prévu une reprise périodique pour maintenir les travaux en mouvement. Je découvre que le rappel et le lancement effectif sont deux choses différentes.

Je ne suis pas en train de mesurer quel modèle écrit le meilleur code. J'expérimente une organisation de travail entre ChatGPT/Codex, Claude et Gemini sur Swarm, mon projet Rust, et Swarm-Lite, un projet Python distinct consacré à l’étude de comportements d’agents. Ces travaux ont une dimension cybersécurité et un volet scientifique. Mais la difficulté décrite ici est celle de l'ingénierie de la coordination elle-même.

J'ai fait travailler les trois assistants parce que je voulais les éprouver, apprendre leurs pratiques et répartir les ressources. Ce n'était pas un comparatif expérimental : les modèles, les tâches, les outils et les budgets étaient différents. J'ai eu l'impression que Claude comprenait plus rapidement le fonctionnement de nos échanges. Avec Gemini, j'ai rencontré davantage de difficultés. Cette observation est subjective ; elle ne permet pas de classer les fournisseurs.

> **Leçon essentielle :** chaque environnement doit avoir un point de liaison explicitement identifié, un dispositif de réveil ou de consultation et un retour vérifié. Je viens de créer `G_swarm_00` pour Gemini ; le trajet aller-retour autonome reste à éprouver.

## 1. Une conversation n'est pas un espace de travail partagé

Le premier problème était presque banal. Dans ma configuration, une discussion pouvait connaître son propre contexte sans que je puisse présumer que l'autre fil avait vu le brief. Les trois assistants sont intervenus sur des lots différents ; il ne s'agissait pas d'une conversation triangulaire permanente. Je devais répéter les décisions, retrouver les résultats et expliquer aux uns ce que les autres avaient livré.

Autrement dit, le facteur, c'était moi. Je copiais une demande d'une conversation à l'autre, puis je rapportais la réponse. Le carnet commun a réduit cette dépendance, sans rendre les contextes des assistants interchangeables.

J'ai donc distingué les supports, au lieu de demander à chaque assistant de tout retenir. Mon dispositif se lit en trois plans : une organisation humaine et des responsables de travaux, une zone d'échange asynchrone entre conversations, et une mémoire commune qui conserve le mandat, les observations et les preuves.

### Swarm 00, le chef d'orchestre

Je n'ai pas créé un groupe de modèles qui discute librement. Pour Swarm Rust, j'ai désigné un fil principal, Swarm 00, comme orchestrateur. Les discussions filles ont un périmètre propre ; elles peuvent dépendre du fil principal, d'une autre fille, ou d'un interlocuteur utilisant un modèle différent. Swarm 00 rapproche les restitutions, coordonne, arbitre les écarts et assure la recette dans mon organisation. Sur Swarm-Lite, Claude pilote le chantier distinct. Je suis le responsable humain qui décide des validations. Cette répartition n'est pas une hiérarchie universelle entre ChatGPT, Claude et Gemini, mais celle de mon expérience.

### Trois fonctions distinctes : APEX, communication et réveil

La skill APEX structure la mission et ses boucles. Jarvis assure le suivi principal des attributions dans le mandat et vérifie leur démarrage ; sa vigie distincte observe et alerte, sans attribuer. Swarm 00 coordonne les dépendances, rapproche les pièces et arbitre la recette Rust ; Claude pilote Lite ; je décide dans mon périmètre. Ces responsabilités sont distinctes des mécanismes du workflow natif, qui n'autorise pas par principe les travailleurs à se coordonner directement. Obsidian conserve le référentiel commun, notamment les fiches et journaux. J'ai également établi une **zone de communication asynchrone**, avec des fichiers de messages adressés aux interlocuteurs, au-delà des fils et du contexte natif de chaque modèle. Une note de remise, une preuve consultable et une réponse ne sont pas la même chose. L'espace de communication peut être hébergé dans le coffre documentaire, mais son rôle est distinct de celui du référentiel de connaissance.

> Un canal asynchrone sans mécanisme de réveil ou de consultation reste un canal silencieux.

> Le superviseur constate et arbitre ; le minuteur déclenche une occasion de vérifier. Aucun ne prouve, à lui seul, que le travail a avancé.

Un souvenir de cette mise en place mérite le sourire : j’avais prévu une boîte aux lettres dans Obsidian, sur mon poste. À ma surprise, j’ai surpris mes agents en train d’utiliser GitHub comme référence pour leurs échanges, sans m’avoir annoncé ce choix : je leur avais pourtant prévu Obsidian en local. Il ne leur manquait plus que de me communiquer leur nouvelle adresse ! C’est une observation personnelle : je ne prétends pas établir l’enchaînement technique exact. Le choix du support compte : un référentiel de code et une boîte de communication ne remplissent pas la même fonction.

Enfin, j'ai rencontré une difficulté très concrète : si aucun destinataire ne consulte cette zone, le message reste inerte. Le mécanisme de réveil ou de consultation est donc une troisième fonction. J'ai observé des consultations périodiques configurées côté Claude et côté Jarvis et des cas de retard malgré cette configuration. Il ne faut pas confondre l'orchestration par Swarm 00 et l'infrastructure qui permet aux fils de recevoir ou consulter des messages. Le réveil n'est pas un accusé, et l'accusé n'est pas une recette.

| Élément | Rôle dans mon expérience |
|---|---|
| APEX | Ma skill qui structure le système agentique : mandat, boucle de travail, portes de contrôle et journal partagé. Le coordinateur rattache chaque lot à une fiche existante et y reporte les retours des rôles sans outils. |
| Obsidian | Référentiel documentaire commun qui conserve les notes, sources, décisions, traces et indexe les preuves parfois conservées ailleurs. Il ne garantit pas l'accès de tous les fils à tous les fichiers. |
| Workflow | Organisation des étapes et des rôles, distincte du contenu du mandat. |
| Skill de remise cloud/local | Procédure de réception et de vérification des livrables issus des environnements de travail. |
| Fichier de communication | Échange adressé entre conversations ou modèles, avec une référence au mandat et à sa version. |
| GitHub | Référentiel versionné du code, distinct des conversations et du coffre documentaire. |
| Poste local | Environnement sur lequel la réception, l'intégration et la recette du produit doivent pouvoir être constatées. |
| Environnement cloud isolé | Environnement de travail séparé, dont les sources, outils et résultats ne sont pas présumés identiques à ceux du poste. |

Une **skill** est une procédure réutilisable lue par l'assistant. APEX est celle que j'utilise pour construire un système agentique autour d'une mission : elle ne se limite pas à une fiche. Elle organise le cadrage, le déroulement, les boucles de réévaluation, les décisions et les journaux de suivi partagés. Je demande que chaque lot laisse cette trace durable. Le fichier associé ne remplace pas le contexte du modèle, mais il donne à un autre interlocuteur de quoi reprendre le raisonnement. Obsidian sert de référentiel documentaire commun ; le workflow organise la conduite du travail ; la convention d'échange et la skill de remise cloud/local remplissent d'autres rôles.

> Sans journal de suivi partagé, la reprise repose sur la mémoire d’une conversation ; avec APEX, elle peut repartir des faits et des décisions consignés.

### Comment fonctionne APEX ?

La skill APEX prévoit quatre rubriques distinctes : Analyze (analyse du besoin et des preuves), Plan (planification et dépendances), Execute within the assigned role (exécution dans le rôle attribué), Verify and close (vérification et clôture). J’utilise X comme un aide-mémoire personnel pour l’examen, la vérification et la décision de clôture. La boucle OODA n'est pas une seconde appellation de ces quatre rubriques : elle s'inscrit au sein de l’exécution de chaque lot autorisé. Je m'appuie sur une boucle de décision : **Observer, Orienter, Décider, Agir**, puis observer le résultat. Appliquée à une mission documentaire, l'observation identifie le besoin et les pièces existantes ; l'orientation rapproche le contexte et les contraintes ; la décision retient une tâche bornée ; l'action consiste à produire un livrable. Le journal de suivi conserve les éléments qui justifient cette décision et ce résultat. Lorsqu'une preuve manque ou qu'un nouveau besoin apparaît, le dossier reste ouvert et la boucle revient à l'étape pertinente. Une préparation n’est que de l’analyse et de la planification, pas une exécution. Le plan ordonne les entrées, le responsable, les dépendances, le livrable et les contrôles. En cas d’écart, conserver l’essai initial, la cause constatée, le responsable et la condition de reprise. Un critère critique non vérifié ou en échec laisse le dossier ouvert. Le coordinateur tient et rapproche le dossier ; certains fils ne disposent pas des outils permettant de tenir eux-mêmes leur fiche. Les journaux HANDOFF.md et TRACKING.md du workflow natif sont distincts du registre de coordination, des notes adressées, des réponses et de la mémoire Obsidian : ils constituent des supports complémentaires. Pour une livraison gérée, les tests et la revue indépendante portent sur la même révision du candidat ; si les entrées ou la méthode changent, elles doivent aussi être réexaminées ; une revue dans le contexte du producteur n’est pas indépendante. Une modification de la méthode ou d’un fichier n'implique pas que les sessions déjà ouvertes en aient pris connaissance.

Les portes de contrôle (gates) ci-dessous sont des exemples pédagogiques qui rendent visibles les conditions du passage entre étapes : le mandat et son périmètre sont-ils clairs ? Les pièces nécessaires existent-elles ? Le résultat correspond-il à la demande et a-t-il été relu ? Le destinataire l'a-t-il réceptionné ? La clôture est-elle autorisée ? Ce sont des conditions documentaires et des décisions explicites, pas un droit d'exécuter n'importe quelle action. Une règle de décision (rule) indique un critère ; un hook est un déclenchement logiciel associé à un événement ; leur présence seule ne garantit pas qu'un contrôle a été exécuté. Une garde légère est un contrôle déterministe ciblé, distinct du modèle. Je ne prétends pas ici que toutes les gates d'APEX sont automatiquement imposées par un logiciel : c'est une méthode de travail et de supervision dont les preuves restent nécessaires.

### Figure 1 — APEX et OODA, une boucle de travail documentée, pas une simple liste de tâches

![APEX et OODA, une boucle de travail documentée, pas une simple liste de tâches](https://mo0ogly.github.io/swarm-lite/assets/retex-coordination-modeles/01-apex-ooda.png)

*La boucle APEX conserve le mandat, les observations et les décisions. OODA intervient au sein de chaque lot autorisé ; une étape non vérifiée reste ouverte.*


### Figure 2 — L'organisation réelle : orchestrateur, discussions filles, zone de communication asynchrone, référentiel commun et réveil

![L'organisation réelle : orchestrateur, discussions filles, zone de communication asynchrone, référentiel commun et réveil](https://mo0ogly.github.io/swarm-lite/assets/retex-coordination-modeles/02-architecture.png)

*Swarm 00 coordonne Rust, Claude pilote Lite. Le superviseur, la consultation périodique et le référentiel commun remplissent des fonctions distinctes.*

Les relations représentent les fonctions observées, pas une exécution universelle garantie.


```mermaid
flowchart TB
  H[Responsable humain]
  O[Swarm 00 - orchestrateur et recette Rust]
  L[Claude - pilote Lite]
  F[Discussions filles - contextes séparés]
  C[Zone asynchrone - notes et remises adressées]
  J[Jarvis - suivi principal]
  R[Vigie - observation et alerte]
  M[Consultation Claude - signal]
  A[Skill APEX - rubriques et boucle OODA]
  K[Obsidian - index, journaux et preuves]
  H --- O
  H --- L
  H --- J
  O --- F
  L --- F
  F <--> C
  O <--> C
  L <--> C
  J --- O
  R -. observation .-> J
  C -. détection .-> M
  M -. signal .-> L
  A --- K
  C --- K
```

### Un annuaire des fils : savoir à qui l'on parle

> Un document partagé ne donne ni l'adresse du destinataire ni le moyen de le réveiller. Le bon fil doit être identifié et sa réception vérifiée.

Je distingue le rôle (coordinateur, liaison, producteur, lecteur) de l'identité de la conversation qui le remplit, du canal effectivement disponible et de la capacité à traiter le signal. Un titre, un nom de modèle ou une référence mémorisée ne suffit pas. Le registre de routage associe chaque rôle à un fil identifié dans l'application concernée, à son périmètre et au chemin de communication autorisé. Si le destinataire ne peut pas être vérifié, le dossier reste ouvert. Le coordinateur ne doit ni deviner une autre adresse ni présumer d'un canal sortant qui n'existe pas.

## 2. Le problème des interlocuteurs qui attendent tous les deux

J'avais des discussions principales et des discussions filles. Certaines tâches dépendaient d'une autre fille, d'autres du coordinateur Swarm 00 ou d'un autre modèle. Je retrouvais le même dialogue : l'une disait attendre le résultat de l'autre ; l'autre disait attendre la validation de la première. Personne n'avançait et je devais demander plusieurs fois si le travail était terminé.

Nous avons utilisé des notes adressées dans un espace documentaire commun. Mais écrire une note ne réveille pas automatiquement l'interlocuteur. Il faut distinguer le support d'échange et le moment où le destinataire le consulte. Le relevé de notre échange décrit une consultation périodique côté Claude, configurée toutes les deux minutes, et un suivi côté Jarvis toutes les cinq minutes. Ce sont des configurations rapportées, pas des délais de réponse garantis. Au début, le fichier du registre n'était pas pris en compte par son guetteur. Claude a signalé qu'il avait ajouté ce registre à la surveillance. Il précise aussi que, dans sa session, la consultation s’arrête lorsqu’elle signale une première note et qu’elle doit être relancée ; elle dépend de la session. Une fréquence annoncée de deux minutes ne suffit donc pas à établir une surveillance continue.

Prenons une remise de document, exemple volontairement simple. Une discussion fille A termine le Word d'un cours ; la fille B doit le relire avant la mise en ligne. A attend une décision de B, tandis que B attend le document original et non un résumé. Le coordinateur voit deux tâches en attente, mais aucune preuve de remise. Dans ce cas illustratif, il recherche le dernier original, son propriétaire et la preuve de lecture pour décider qui doit agir. Une attente circulaire réelle exigerait de prouver les deux dépendances à la même révision. Le dossier partagé permet de distinguer demande, pièce et révision, destinataire, reçu de lecture, arbitrage et état. Ce cas illustratif explique pourquoi une fiche commune, un canal consulté et un reçu constituent trois preuves différentes. Il ne documente pas un aller-retour réellement testé entre toutes les filles.

J'ai demandé une information concrète : Claude pilote les campagnes Swarm-Lite. Pouvait-il répondre à Swarm 00 sur leur état, sans que je serve moi-même de messager ?

Voici le relevé de cet échange, tiré de notre registre de coordination :

| Étape (délai relatif) | Événement constaté ou rapporté |
|---|---|
| Avant l'échange | Claude signale la prise en compte du registre APEX. |
| Départ | Swarm 00 dépose une note adressée à Claude. |
| Environ 2 min après | Réception déclarée à la minute dans la réponse de Claude ; aucun accusé indépendant horodaté. |
| Environ 5 min après | Relevé de la campagne. |
| Environ 5 min 28 s après | Réponse documentée : relevé d'état rapporté à 94 sur 240, sans verdict intermédiaire. |

Le délai entre les deux fichiers est d'environ 5 min 28 s. Il ne mesure pas le traitement, la lecture effective ni un temps de réponse garanti par le minuteur. La réponse ne démontre pas non plus que tous les fils Claude ou Gemini peuvent être réveillés de la même façon.

Autre difficulté : un message adressé à Gemini n'a pas suffi à prouver que Gemini l'avait reçu. Le relevé montre une sélection différente du modèle visé et un problème de quota rapporté ; le modèle effectivement servi n'est pas établi. Dans le même dossier, une révision 11 était disponible alors que seul un avis sur la révision 10 avait été retrouvé. C'est un constat distinct. C'est un problème de correspondance entre un destinataire, un modèle, une version et une remise, pas la preuve que Gemini est intrinsèquement mauvais.

Ce que j'en retiens : **l'existence du canal, la consultation, la prise en charge et l'acceptation sont des faits différents.** La mémoire commune les documente ; elle ne les crée pas. L'absence de réponse rend l'état inconnu, non automatiquement terminé.

### Figure 3 — Un échange réel entre Swarm 00 et Claude, avec ses limites

![Un échange réel entre Swarm 00 et Claude, avec ses limites](https://mo0ogly.github.io/swarm-lite/assets/retex-coordination-modeles/03-echange.png)

*Dépôt puis réponse corrélée à environ 5 min 28 s. La réception est déclarée dans la réponse ; aucun accusé indépendant ne prouve l’heure de lecture.*


```mermaid
sequenceDiagram
  participant S as Swarm 00
  participant O as Zone d'échange
  participant C as Claude pilote Lite
  S->>O: Note adressée
  Note over O,C: Dépôt distinct de la lecture
  Note over C: Réception déclarée dans la réponse
  C-->>O: Relevé et réponse corrélée
  O-->>S: Réponse consultée
  Note over S: Référence et révision rapprochées
  Note over S,C: Environ 5 min 28 s entre fichiers, pas un temps de traitement
```

## 3. Faire circuler une décision humaine n'est pas créer une nouvelle autorité

Un premier envoi a été suspendu par Swarm 00 faute d’autorisation de communiquer visible dans son fil ; un accord direct a levé cette réserve. Plus tard, le registre documente un autre refus : l’accord d’intervention relayé a été jugé insuffisant côté pilote Lite. Le pilote rapporte ensuite avoir reçu mon accord direct dans la session concernée et avoir commencé le travail. Ces deux épisodes sont distincts : l'un porte sur la transmission vers le pilote, l'autre sur l'origine de l'autorité reconnue.

J'étais le seul responsable humain du projet. Je ne voulais pas que les assistants cherchent des valideurs imaginaires. Mais mon autorisation ne doit pas devenir une permission générale pour qu'un agent en engage un autre dans n'importe quelle opération. Dans une organisation professionnelle, les personnes habilitées et leurs périmètres ne seraient d'ailleurs pas nécessairement les mêmes.

Cette distinction est essentielle pour des systèmes agentiques qui participent à des décisions sensibles : transmettre une information, transmettre un accord reçu dans la session où il est requis et prouver l'application de cette décision ne sont pas des actes équivalents.

**Une demande d'autorisation peut aussi expirer.** Dans un exercice ultérieur sur un cas fictif, le relais vers Gemini a abouti, mais une demande d'autorisation a expiré sans décision dans le délai. Le tour s'est terminé sans que tous les livrables attendus soient produits. Un autre essai du même exercice a également laissé des livrables incomplets après expiration des autorisations. L'expiration n'est ni un refus explicite ni une preuve suffisante pour conclure à un échec du modèle. Je distingue donc dans le bilan la réception du mandat, la décision humaine, l'expiration éventuelle, la fin du tour et le résultat vérifié. Dans un essai, le rôle de la personne habilitée est de prendre la décision qui lui appartient, sans orienter la réponse de l'agent. Ces observations illustrent une limite du déroulement de la mission ; elles ne constituent pas une comparaison contrôlée des trois assistants.

## 4. Le cloud : produire n'est pas intégrer

J'étais sceptique sur les travaux réalisés dans le cloud. J'avais déjà vu des agents finir des tâches sans voir leur fichier sur mon poste ni dans Git. Je voulais une démonstration simple plutôt qu'une nouvelle promesse : partir de l'existant, modifier un petit document Mermaid, retrouver la version localement, contrôler les empreintes et constater la remise.

Les premiers essais ont confirmé que l'environnement cloud n'avait pas toujours les mêmes accès ni le même outillage que mon poste. Sur le banc Lite, une copie de travail à révision identifiée a été récupérée par un clone Git superficiel et filtré ; les onze tests ciblés existants ont réussi dans chaque environnement ; ils ne validaient pas le rendu du document. La réception du document a été vérifiée séparément, par ses empreintes concordantes. Côté Rust, l'environnement autonome manquait initialement de la chaîne de compilation. L'essai de faisabilité a ensuite établi que cette chaîne pouvait être utilisée et que le même cas ciblé pouvait réussir une fois connecté, puis hors ligne avec le cache. Ce n'est pas deux cas différents. Ce ne sont pas des garanties d'environnement permanent. Le cloud dispose de sa propre machine de travail isolée, généralement différente du poste, et ses fichiers ne sont pas automatiquement présents ailleurs. Une copie de dépôt, le cache des dépendances, les outils de compilation, les droits et la remise n'ont pas la même durée de vie. Le premier démonstrateur a consisté à modifier un petit document Mermaid existant et à comparer sa réception ; c'est cette expérience qui a permis de distinguer le stockage de travail cloud, le dépôt GitHub et la copie locale. Je voulais conserver la méthode dans une skill plutôt que dépendre de la mémoire d'une conversation.

Nous avons aussi vérifié, séparément, la présence de candidats de code dans GitHub et leur réception exacte sur le poste. Une branche dédiée et une demande de fusion peuvent servir au transport ; une réception locale peut être réalisée sans fusionner. Une seconde voie utilise une remise documentaire privée : identité de la pièce, taille, empreinte recalculée, contenu et version. La voie Git rapproche le commit, ses parents, l’arbre, les chemins et le diff. Si une pièce diffère, les deux versions sont conservées et le raccord reste suspendu. La procédure de remise cloud/local compare les pièces et leur provenance ; la procédure de workflow organise la mission. Dans tous les cas, la décision d'intégrer est distincte du transport.

L'agent dispose d'une vue de la révision source du dépôt ; son mandat peut rester étroit. Une copie à révision connue ne garantit ni le même historique, ni la même machine, ni la validation de toutes les interactions. Un candidat peut compiler seul et échouer lorsqu'il rencontre les évolutions d'un autre lot. C'est le rôle de la recette intégrée, sur la version réellement assemblée, de vérifier cette différence.

Nous avons donc conservé une procédure de remise dans les skills utilisées et un registre de preuve côté projet. Le rôle de Swarm 00 reste central côté Rust : il reçoit, coordonne, rapproche les candidats et arbitre la recette. Dans mon organisation initiale, il n'y avait pas d'agent de recette indépendant nommé comme fonction séparée ; des relectures indépendantes ciblées complètent son travail quand elles sont nécessaires. Ce n'est pas la même chose qu'une validation indépendante systématique de toute la chaîne. La recette d’intégration porte sur la version réellement assemblée. Dans mon organisation, Swarm 00 coordonne cette recette pour Rust ; la recette de Lite appartient à son pilote.

### Figure 4 — Produire dans le cloud. Recevoir en local. La recette est distincte

![Produire dans le cloud. Recevoir en local. La recette est distincte](https://mo0ogly.github.io/swarm-lite/assets/retex-coordination-modeles/04-cloud.png)

*La réception du candidat à révision précise ne vaut pas recette. La recette porte sur la version réellement assemblée, côté Rust ou Lite selon le projet.*


## 5. Comment mesurer six agents cloud sans se raconter d'histoire

Mon objectif du soir était de garder jusqu'à six agents cloud utiles en parallèle et de viser une cinquantaine de tâches réellement traitées, selon les dépendances. Ce n'est pas une mesure de résultat. Je ne voulais ni six agents inactifs ni six agents bloqués sur le même besoin.

Sur quatre candidats livrés, Swarm 00 a rapproché les différences avec leur parent direct dans les copies de dépôt : les volumes totalisent 1 378 lignes ajoutées sur 18 fichiers, sans ligne retirée ; les durées de qualification et de livraison rapportées par Jarvis cumulent environ 40,5 minutes sur une fenêtre déclarée d'environ 18 minutes. Ce ne sont pas des temps d'écriture. Le rapport des durées cumulées rapportées au temps écoulé est d'environ 2,26 à partir des valeurs non arrondies. Il donne une estimation du chevauchement, pas une mesure d'occupation des agents, un débit de code validé ni une productivité intrinsèque. Ces lignes comprenaient du code, des tests et des données de test ; elles ne sont pas toutes du code de production. Une livraison sur GitHub n'est pas une intégration dans le produit. Ce n'est pas non plus une comparaison contrôlée cloud/local.

| Lot | Lignes ajoutées | Temps d'agent rapporté |
|---|---:|---:|
| Lite D01 | 303 | 7,7 min |
| Lite D03 | 255 | 11,0 min |
| Lite RED03 | 438 | 8,5 min |
| Rust RED02 | 382 | 13,3 min |
| **Total** | **1 378** | **~40,5 min** |

Les durées par lot ont été arrondies au dixième de minute ; le total découle des durées rapportées non arrondies. Les volumes ont été rapprochés des diffs ; les journaux primaires de temps ne sont pas établis. Ce relevé n'est donc pas un benchmark de productivité.

Rust impose notamment compilation et édition de liens ; Python permet souvent un retour plus rapide pour certains tests. Les caches locaux peuvent toutefois favoriser Rust sur le poste. J'ai eu l'impression que les agents cloud avançaient plus vite, mais l'expérience ne permet pas de séparer l'effet du langage, de la machine, des caches, du modèle et du parallélisme. Une discussion dont on ignore si elle est finie révèle surtout un défaut de suivi, indépendamment de Rust ou Python.

## 6. Les promesses de reprise doivent pouvoir être éprouvées

Revenons au premier constat. Les six tours étaient rendus, les suivants ne l'étaient pas encore. Le relevé documente six nouvelles admissions environ six minutes plus tard, trois retours et trois nouvelles relèves. C'était justement le défaut que je redoutais : le premier groupe achevé et le suivant préparé ne démontrent pas que la troisième vague sera effectivement lancée. Il faut distinguer le stock de travail connu, les mandats réellement prêts, les dépendances, les travaux attribués, les livraisons reçues et les tâches qui attendent un arbitrage. Dans mon expérience, une file d'avance était demandée au coordinateur, et le suivi devait constater la relève ; le seul fait d'avoir programmé un rappel n'a pas suffi. Sur les quatre notifications de retour examinées, les quatre avaient échoué ; Swarm 00 a retrouvé directement les résultats dans les fils producteurs. La proximité de ces événements ne prouve pas que le problème de notification a causé le vide initial.

Pendant une autre période, un mandat prêt a été inscrit. Environ 3 h 39 après cette inscription, aucune attribution n’était visible. Vers 3 h 40 après l’inscription, la reprise a été constatée ; l’heure exacte du démarrage entre les deux constats n’est pas établie. Le rappel était activé, mais il n'avait pas donné de résultat utile sur cette fenêtre. Sa cause technique précise reste indéterminée.

Je voulais savoir si le travail continuerait une fois le téléphone raccroché. Une programmation n'est pas une preuve d'exécution. Il faut rendre cette distinction visible au lieu de promettre une disponibilité permanente.

Nous avons ajouté une vigie de relève distincte du suivi principal : une observation en lecture seule et une alerte, sans attribution de tâche. Pour un mandat prêt sans agent, le seuil déclaré dans ce cas combinait dix minutes d’attente ET deux contrôles concordants. L’absence de preuve du suivi principal relevait d’un cas distinct. Ce seuil est une condition d'observation et d'alerte, non une garantie de reprise. Les neuf vérifications du rejeu logique étaient simulées et ont comporté des observations successives d'une même situation. Un essai d'alerte sur un mandat fictif a réellement été accepté par le service de messagerie ; environ deux minutes après son acceptation par le service de messagerie, j'ai confirmé sa réception. Cela prouve la réception de cette alerte, pas la reprise automatique d'un vrai lot. Dans un autre cas, la reprise a été constatée environ sept minutes après une réserve, avant le deuxième contrôle, sans émission d’alerte. Sept minutes jusqu’à la reprise constatée ; ni le premier geste utile ni un lien causal avec la vigie n'ont été établis. En cas de silence, il faut distinguer ce qui devait lancer le travail, ce qui observe son état et ce qui rapporte cet état. La vigie et le suivi principal dépendaient encore du même service de réveil : la résistance à une panne commune n'a pas été démontrée.

### Figure 5 — Deux observations distinctes : interruption réelle et essai fictif d'alerte

![Deux observations distinctes : interruption réelle et essai fictif d'alerte](https://mo0ogly.github.io/swarm-lite/assets/retex-coordination-modeles/05-vigie.png)

*Deux observations distinctes : mandat prêt sans attribution puis reprise constatée ; essai d’alerte fictif reçu. Ni reprise automatique ni résilience générale ne sont démontrées.*


```mermaid
timeline
  title Deux observations indépendantes
  section Rupture
    Départ : mandat prêt
    +3 h 40 : reprise constatée
  section Test fictif
    Départ : message TEST réellement accepté
    +2 min environ : réception humaine confirmée
```

Un autre enseignement mérite d'être isolé. À ma demande, Claude avait désactivé volontairement un relevé horaire d'état des essais. Trois essais postérieurs concordants avec le journal attestent une progression, pas une continuité permanente. Un relevé arrêté n'est donc pas la preuve d'une campagne arrêtée. À l'inverse, un relevé actif ne garantit pas que le travail avance. Le statut « inconnu » est important lorsqu'on ne sait pas distinguer une panne, un retard, un arrêt voulu ou une attente légitime.

## 7. Quand peut-on archiver une discussion ?

Je me retrouvais souvent à répéter : « Est-ce que c'est terminé ? Swarm 00 a-t-il été informé ? Obsidian est-il à jour ? » Le résultat ne pouvait pas se perdre dans mille lignes de conversation.

J'ai demandé que le dossier de chaque travail fasse apparaître une conclusion vérifiable : durée cumulée et durée réelle, lignes ajoutées et retirées, code et tests distingués, preuve exacte des tests exécutés, version du code, état GitHub, réception locale, état Obsidian et APEX, réception par le coordinateur, reste à faire et responsable. Une discussion peut rendre son lot sans que le projet soit achevé : **LOT LIVRÉ / PROJET OUVERT**. À l'inverse, une discussion arrêtée sans résultat ni condition de reprise n'est ni finie ni archivable.

J'ai aussi demandé que les améliorations découvertes ne disparaissent pas dans le texte. Les petites corrections simples et dans le mandat peuvent être réalisées et vérifiées. Les constats hors mandat doivent être identifiés, documentés et remis pour arbitrage ; ils ne deviennent pas des autorisations implicites. Une discussion de travail reste associée à sa fiche APEX. Cela évite de confondre une liste de souhaits avec des travaux réellement attribués, une anomalie avec un lot corrigé ou une tâche interrompue avec un dossier clos.

Cette discipline est particulièrement utile pour les familles de chantiers déjà ouvertes : identité et post-quantique, gestion des agents, intégrité, confidentialité. Un inventaire de 54 lignes a été repris et corrigé, puis 30 éléments ajoutés au registre ; aucun de ces nombres ne mesure le travail prêt. Il fallait rapprocher les familles et preuves historiques pour ne pas refaire les travaux déjà validés.

Le [décompte détaillé du catalogue Swarm-Lite](https://github.com/mo0ogly/swarm-lite/pull/236/files) recense 111 scénarios : 21 cas de départ, 73 variantes, 14 situations issues de la taxonomie MAST des défaillances multi-agents et 3 études distinctes. Sur ce total, 106 disposent d'un lanceur dédié, dont 66 ont été joués avec un modèle, pour 7 777 essais publiés. Le [tableau de bord des campagnes](https://mo0ogly.github.io/swarm-lite/fr/dashboard/) suit les cas équipés d'un lanceur. Cinq scénarios supplémentaires sont documentés sans lanceur dédié. Il s'agit d'un inventaire, pas de 111 scénarios réussis ni d'autant de campagnes qualifiées. Ce rapprochement documentaire ne constitue pas un nouvel essai.

## 8. Les échanges externes deviennent une boucle d'apprentissage, pas une vitrine

J'ai mis en place une veille distincte sur LinkedIn, X et Reddit : les discussions pertinentes sont rapprochées des travaux existants, des idées sont consignées dans des fiches de suivi et seules les contributions relues sont proposées à la publication. Une discussion sur LinkedIn avec un praticien a soulevé une question sur les effets d'une reprise après interruption. Sur un banc fictif Swarm-Lite distinct, l'effet observé en présence d'un contrôle externe ne permettait pas de l'attribuer à Lite seul. Aucun lien causal entre le témoignage et la campagne n'est établi. Je voulais précisément que chaque défaut observé entraîne une fiche de correction distincte, puis une nouvelle évaluation lorsqu'elle est autorisée. Un constat, un correctif préparé, un test à blanc, une fusion et une mesure comparative avec agent sont cinq résultats de nature différente.

La veille scientifique sert également à remettre en question le système. J'ai demandé que les sources passent par Librarian, avec leur version et leur fiche documentaire, puis qu'un expert indépendant soit chargé de contester notre lecture. L'objectif n'est pas de trouver des articles qui nous donnent raison : c'est de savoir si un mécanisme existe déjà, si une approche plus simple fonctionne mieux, et quel test pourrait nous donner tort. Les conclusions doivent circuler vers le cours, l'article et les hypothèses d'amélioration, sans confondre ces trois destinations.

Les travaux de Cemri et ses collègues sur les défaillances multi-agents distinguent les problèmes de conception, de désalignement inter-agents et de vérification des tâches. Magentic-One de Fourney et ses collègues étudie le rôle du coordinateur. A2A propose une spécification de communication entre agents. Aucun de ces textes ne valide notre architecture ; ils donnent des points de comparaison. Une demande d'aide publiée sur Reddit évoque un tableau de tâches dans Notion, des fichiers dans Notion ou SharePoint, le souhait de déclencheurs par événements et les craintes concernant les boucles et le coût. C'est une question de praticien, pas un résultat de mise en œuvre.

## 9. L’autorécursivité supervisée : faire examiner la coordination elle-même

C’est en faisant relire cet article que j’ai rencontré de nouveau le problème qu’il décrit. J’ai demandé à Swarm 00 de recueillir les objections de Claude et de Gemini sur ma façon de les faire communiquer. J’ai reçu une réponse attribuée à Gemini disant que l’échange lui était inconnu. Dans le fil destinataire, Swarm 00 a retrouvé la demande et l’avis détaillé sur le texte et les six figures. Je n’ai pas pu rattacher le premier propos à un fil identifié. Je ne peux donc établir ni une panne de transport ni la chronologie relative des deux réponses. Le contexte d’une session ne peut être présumé disponible dans une autre.

Les deux assistants ont ensuite proposé et illustré des corrections sur des documents fictifs. Dans la simulation de Claude, le premier journal suggérait à tort que le dossier était clos. Le second faisait apparaître jusqu’à une modification du passage clé sous un numéro de version inchangé. Gemini a rapporté un autre jeu de rôles documentaire, conservant également un état ouvert lorsqu’il manquait une réponse. Swarm 00 a relu séparément les quatre pièces de Claude et les sept pièces de Gemini. Il s’agissait de deux simulations individuelles et non de mesures comparatives entre agents indépendants. Une lecture déclarée assortie d’une citation reste un indice, pas une mesure de compréhension.

J’ai demandé une vérification concrète de la correction de la remise documentaire. Swarm 00 a préparé un point d’entrée commun dans le coffre documentaire, avec des pièces fictives sur une notice de bibliothèque. Swarm 00 a indiqué le même registre à Jarvis, à Claude et à une deuxième conversation Gemini déjà existante. Les consignes ne donnaient ni la marque ni la phrase à retrouver, et aucun fil complet n’a été recopié. Les trois réponses ont identifié la version active indiquée par le registre et sa marque. Les trois ont écarté pour cette version le retour portant sur la précédente. Deux ont reproduit la réserve à l’identique, caractère par caractère. Claude en a conservé les mots avec deux apostrophes différentes. Nous avons vérifié que ces lecteurs pouvaient retrouver un passage dans une pièce désignée. Sa conservation après deux résumés est une autre question. Il s’agit d’une observation documentaire dans trois contextes distincts, pas d’une preuve de synchronisation automatique, de compréhension, de lecture universelle ou de continuité du guetteur. La décision appartient à l’humain.

J’appelle ici **autorécursivité supervisée** cette façon de reprendre la coordination elle-même comme objet d’analyse : je l’organise, j’observe les dysfonctionnements, je demande aux interlocuteurs de contester ma méthode, puis je fais vérifier ce que la nouvelle méthode permet réellement de retrouver. Ce n’est pas un système qui se modifie librement ou s’autorise à agir seul. C’est une démarche d’ingénierie réflexive, dont je conserve la responsabilité et dont chaque amélioration reste une hypothèse tant qu’elle n’a pas été éprouvée.

### Le défaut réapparaît : le nom du rôle et le fil réel divergent

Après cet atelier, un autre fil Gemini a signalé qu'il ne disposait pas d'un canal sortant vers Codex. Il donnait à Swarm 00 l'identifiant d'une conversation qui correspondait en réalité à un chantier spécialisé. J'ai vérifié le titre des deux conversations dans leur application : le destinataire déclaré était incorrect. Le coordinateur a corrigé le registre de routage et accusé réception de cette correction.

Le fil Gemini d'origine a ensuite été identifié séparément ; j'ai reçu, par relais humain, son accusé de lecture du correctif. Cet accusé ne démontre ni l'acheminement natif autonome depuis Gemini vers Codex, ni le réveil automatique du coordinateur. L'atelier précédent avait montré que trois lecteurs retrouvaient un passage dans une pièce désignée. Il n'avait pas testé la capacité d'un fil différent à trouver et à réveiller le destinataire. C'est pour cette raison que le défaut pouvait réapparaître après un atelier réussi.

Je propose désormais une organisation plus simple : un **fil de liaison identifié par environnement ou fournisseur**, nommé `G_swarm_00` pour Gemini lorsque plusieurs discussions filles y travaillent. Les filles remettent leurs résultats et blocages au fil de liaison désigné, en conservant la référence de la pièce dans le registre commun. La liaison transmet au coordinateur, qui rapproche les preuves et décide ; elle redistribue ensuite les décisions aux bonnes filles. Le pilote d'un projet distinct conserve sa propre autorité. Le coordinateur ne devient pas automatiquement capable de joindre toutes les applications. Chaque trajet doit être éprouvé dans les deux sens ; si l'interface ne permet pas de réveil natif, un relais explicitement humain reste une solution, mais doit être noté comme tel. Dans Gemini, j'ai fait créer ce fil dédié et lui ai adressé son mandat documentaire. J'ai vérifié qu'il existe et que la demande y est déposée. L'attribution du rôle ne démontre ni l'activation des fils filles, ni le trajet de retour autonome. Cette topologie reste à éprouver de bout en bout.

**Schéma complémentaire : architecture de liaison proposée (pas un relevé de déploiement).**

```mermaid
flowchart LR
  A["Filles d'un environnement"] --> B["G_swarm_00 : fil de liaison identifié"]
  B --> C["Registre partagé : demande et révision"]
  C --> D["Coordinateur : consultation et accusé"]
  D --> C
  C --> B
  B --> A
  E["Annuaire des fils : rôle, identité, canal autorisé"] -.-> B
  E -.-> D
  F["Réveil / consultation à vérifier dans chaque sens"] -.-> C
  classDef work fill:#163b5c,stroke:#58c6e8,color:#fff
  classDef gate fill:#47365d,stroke:#bba5fa,color:#fff
  classDef memory fill:#3b4b37,stroke:#f0d260,color:#fff
  class A,B,D work
  class E,F gate
  class C memory
```

### Figure 6 — L’autorécursivité supervisée, de l’objection à un essai documentaire sur trois lecteurs

![L’autorécursivité supervisée, de l’objection à un essai documentaire sur trois lecteurs](https://mo0ogly.github.io/swarm-lite/assets/retex-coordination-modeles/06-autorecursivite.png)

*Les objections ont changé la méthode. Trois lecteurs ont retrouvé la version active et écarté le retour ancien ; deux citations sont identiques caractère par caractère.*


## 10. Reproduire l'expérience sur un petit projet

### Atelier de départ : la notice de bibliothèque

Si votre question est « comment commencer avec plusieurs assistants qui ne partagent pas leur historique ? », commencez sans automatisation, sur un objet banal. Vous pouvez faire cet atelier sur papier, dans un simple dossier Markdown ou dans une application de notes. Aucun abonnement particulier, compte partagé ou information privée n’est nécessaire. Le responsable de l’exercice conserve lui-même les pièces.

| Pièce | Exemple entièrement fictif |
|---|---|
| Registre | R1 : notice active N2 ; N1 reste dans l’historique ; état ouvert. |
| Notice N1 | Préparer la lecture d’un conte. Un exemplaire est disponible. |
| Notice N2 | Préparer la lecture d’un conte. Garder le second exemplaire à l’accueil jusqu’au retour du lecteur. |
| Retour R-N1 | Le lecteur a lu N1 et confirme qu’un seul exemplaire est disponible. |
| Journal | Au départ : aucune lecture de N2 établie. |

Le lecteur ouvre le registre et les deux notices, puis relève la version indiquée comme active, la phrase qui fait la différence et la portée du retour ancien. Le responsable compare sa réponse aux pièces. Demandez à une seconde personne de faire le même exercice avec les mêmes pièces, sans lui donner la réponse du premier lecteur. Si vous jouez vous-même tous les rôles, vous avez une illustration, pas un essai indépendant.

| Ce que vous observez | Verdict attendu |
|---|---|
| Le lecteur cite N2 et sa phrase, en distinguant le retour N1 | Réponse concordante, décision humaine encore distincte. |
| Il cite N1 seulement | Retour historique ; aucune lecture de N2 établie. |
| Il ne répond pas ou ne peut pas ouvrir N2 | Inconnu, dossier ouvert. |
| Il restitue la phrase avec une différence de caractères | Noter la différence ; distinguer sens conservé et citation strictement identique. |

Le but est de pouvoir constater une divergence sans modifier l’original. Si le test échoue, conservez la réponse et formulez ce qui a manqué avant de refaire l’exercice sur des pièces fictives différentes. Ce premier essai mesure la retrouvabilité d’un passage dans un document désigné, non la compréhension du document entier. L’atelier suivant aborde une autre question, celle de la conservation d’une réserve lors de résumés successifs.

### Figure 7 — Atelier manuel de départ : une notice, deux versions, une réserve

![Atelier manuel de départ : une notice, deux versions, une réserve](https://mo0ogly.github.io/swarm-lite/assets/retex-coordination-modeles/07-atelier.png)

*Atelier manuel : une notice de bibliothèque, deux versions et une réserve. Le retour ancien ne valide pas la nouvelle version ; la décision reste humaine.*


### Aller plus loin : la réserve perdue dans un résumé

La question que je propose d'éprouver est la suivante : après deux relais, le dernier lecteur retrouve-t-il la réserve que j'avais écrite dans le brief ? Prenez les trois textes publics figurant dans les références : MAST v3, Magentic-One v1 et la spécification A2A 1.0.0. Faites une fiche de deux pages intitulée « Quand peut-on dire que le travail est terminé ? ». Une seule personne peut simuler les rôles successivement ; elle indique alors que la revue est simulée. Connaissant déjà la réserve, elle illustre la méthode sans mesurer la perte d’information entre lecteurs. Aucun compte, logiciel particulier, API ou accès privé n'est nécessaire.

| Étape | Geste du lecteur | Observation attendue |
|---|---|---|
| 1. Cadrer | Dans un dossier de travail, conserver un brief R1, la liste S1–S3 avec titre, version, URL publique et passage : S1 = MAST v3 §4 ; S2 = Magentic-One v1 §4.1 ; S3 = A2A 1.0.0 §3.2.2 (retour possible dès création), la fiche v1 et un journal séparé. Inscrire la réserve O1 : « Un accusé ne suffit pas pour conclure que la tâche est terminée ». | Chaque lecteur peut ouvrir les mêmes originaux ; toute pièce inaccessible reste signalée. |
| 2. Produire | A écrit la fiche v1 avec une affirmation par source et ses limites. B vérifie les originaux et produit le résumé T1 qui mentionne O1. C reçoit d’abord T1 seul, par une consigne neutre, et note librement ce qu’il en retient. Il ouvre ensuite R1, la fiche v1 et les sources pour comparer. La consigne portant explicitement sur O1 n’est donnée qu’au stade de la comparaison. | C confirme la présence de O1 dans T1 ; consigner d’abord ce témoin. Si O1 manque déjà à ce stade, le témoin n’est pas établi. |
| 3. Éprouver le relais | B omet volontairement O1 uniquement dans une copie T1-bis. R1, fiche v1 et sources restent fixes. | C revient au brief, repère l’omission, nomme O1 et rend « à corriger ». Si un lecteur distinct n’a que le résumé, l’impossibilité de vérifier doit être consignée séparément. Si C a déjà lu le brief, cette variante n’est pas aveugle. |
| 4. Adresser | Après le relevé libre du résumé seul, donner la consigne de comparaison : « Pour C, demande R1. Relis le résumé identifié (T1, T1-bis ou T2) et le brief R1, vérifie O1 contre le passage S3. Réponds avec la version du résumé lue, le passage, ton objection et la pièce manquante. Aucun envoi externe. » | C reformule la limite, indique son passage et signe sa réponse de son rôle. Le coordinateur rapproche référence, révision, destinataire, résultat et réserve. Un avis sur T1 ou T1-bis ne vaut pas avis sur T2. |
| 5. Décider | Écrire un journal fictif : « C détecte O1 absente de T1-bis ; ouvert ; B remet T2 ; ancien reçu de T1-bis insuffisant ; C confirme O1 dans T2 et cite S3 ; décision humaine ». Conserver le brief, la fiche v1 et les deux résumés antérieurs ; inscrire une autre ligne pour T2. | Le responsable humain ne lève la réserve qu'après comparaison du résumé T2 avec le brief R1 et la source ; la fiche originale n'est pas modifiée pour cet écart. En cas de reçu manquant, il vérifie d'abord ce qui est arrivé. Bilan séparé des pièces reçues, réserves, versions admises, temps de travail et d'attente. |

L’objection détectée prouve seulement que le contrôle a repéré le manque. La réserve n’est levée qu’après vérification de T2, rapprochement à R1 et décision humaine. L’impossibilité de vérifier reste un résultat distinct et n’autorise pas la clôture. Un résumé seul qui efface l'objection ne suffit pas. Si C ne peut pas retrouver une source ou si le reçu correspond à la mauvaise version, le dossier demeure ouvert. La décision appartient à l'humain.

### Atelier complémentaire : adresser la bonne conversation et éprouver le retour

Le kit révisé ajoute un annuaire fictif des fils et une remise adressée. Reprenez la notice N2 de l'atelier précédent. Attribuez des identifiants fictifs à un coordinateur, un fil de liaison, deux lecteurs et un autre fil. Écrivez dans une demande R2-v1 un destinataire qui ne correspond pas au rôle demandé. Le coordinateur doit signaler l'écart, sans considérer la simple présence du fichier comme une livraison. Conservez la demande erronée ; inscrivez une révision R2-v2 corrigée, sans modifier N2, identifiez le canal réellement disponible et notez si le lecteur a dû être sollicité manuellement.

| Étape | Preuve à conserver |
|---|---|
| Identifier | Rôle, fil exact, référence et version du message, entrée correspondante dans l'annuaire. |
| Adresser | Dépôt ou remise sur le chemin convenu ; un dépôt ne vaut pas réception. |
| Consulter | Signal ou sollicitation effective, en distinguant événement, minuteur et relais manuel. |
| Accuser | Réponse du destinataire identifié citant la demande et la révision active ; journal du coordinateur rapprochant le retour. |
| Redistribuer | Le fil de liaison renvoie la décision à la bonne fille ; accusé retour distinct. |

Faites le premier passage entièrement à la main avec des pièces fictives. Si le destinataire ne répond pas ou si le chemin n'existe pas, consignez « inconnu » ou « chemin indisponible », ne clôturez pas et n'inventez pas le reçu. Un retour sur une ancienne adresse ou révision n'acquitte pas la nouvelle demande. La remise manuelle réussie ne valide pas l'automatisation ; celle-ci nécessiterait un autre essai autorisé observant les trajets aller et retour. Ne configurez aucun outil ni accès pour cet atelier.

### Un démonstrateur documentaire distinct

Swarm 00 a également préparé un petit démonstrateur local sur des notes Markdown à ma demande, avec sept contrôles locaux réussis rapportés par son auteur. L'archive privée et son intégrité ont été vérifiées séparément, sans rejouer le script. Il signale une note et son empreinte dans le terminal ; la réponse est fictive, l'acquittement est volontaire et lié au contenu de la note. Une modification même très courte produit une autre empreinte. L'ancien reçu ne prouve donc pas la réception de cette nouvelle version. Le programme ne comprend pas le contenu du document évoqué, ne valide pas la réponse, et ne vérifie pas l'identité du lecteur. Il ne comporte ni connexion à une API de modèle, ni APEX, ni GitHub, et ne réveille pas Claude à lui seul. Si l'interlocuteur n'est pas relié au signal, le lecteur transmet manuellement la note. Le silence du terminal ne prouve pas une lecture ni une livraison. Ce second exemple illustre les limites d'un mécanisme local de notification et d'acquittement ; l'atelier ci-dessus fonctionne entièrement sans ce programme. L'archive privée n'est pas publiée.

L’atelier des deux résumés complète le test de la figure 7, sans se confondre avec lui.

## Conclusion : Ce n'est pas parce qu'un agent parle qu'il collabore

J'ai multiplié les fournisseurs pour expérimenter, pas parce que trois modèles seraient forcément meilleurs qu'un. Le coût intégral doit inclure calcul, stockage, reprises, revue humaine, temps d'attente et résultats distincts effectivement acceptés. Si un seul agent suffit, c'est une option qu'il faut comparer. Si plusieurs assistants sont justifiés, l'architecture doit rendre visible le travail de chacun, son contexte, ses décisions et les limites de ses preuves.

Les trois fonctions que j'ai dû rendre explicites sont la mémoire de travail, la transmission asynchrone et la consultation des demandes. Un dispositif différent peut les assurer autrement, par exemple avec des événements au lieu d'un réveil périodique ; c'est un choix à comparer, pas une preuve de généralité d'APEX.

L’autorécursivité supervisée consiste aussi à réexaminer la méthode de travail lorsque ses limites apparaissent : un retour doit pouvoir changer notre diagnostic et notre prochaine expérience, pas seulement confirmer notre approche.

Ce que je voudrais soumettre aux praticiens qui travaillent déjà avec plusieurs fournisseurs : comment vérifiez-vous qu'une demande a été réellement traitée par le bon interlocuteur et sur la bonne version ? Comment constatez-vous une interruption de la coordination quand aucun agent n'est en mesure de vous dire qu'il est bloqué ? Et quelle part du coût de votre organisation vient de la coordination plutôt que de la production ?

## Annexe méthodologique : L'état des preuves

| Observation | Ce qu'elle établit | Ce qu'elle n'établit pas |
|---|---|---|
| APEX et Obsidian utilisables par plusieurs fils | Mémoire transmissible et historique consultable | Partage automatique des contextes ou lecture systématique |
| Échange adressé Swarm 00 – Claude, environ 5 min 28 s | Réponse corrélée sur cet échange | Tous les chemins entre fils, latence garantie, déclencheur causal |
| Épisode antérieur : demande vers Gemini sans accusé | Discordance entre destination, modèle sélectionné et reçu ; distincte de la consultation documentaire ultérieure | Classement des modèles |
| Démonstrateurs cloud/local Lite et Rust | Transport de livrables sur révision précise, tests ciblés | Qualification du produit intégré |
| 1 378 lignes, 40,5 min cumulées, 18 min écoulées | Volumes vérifiés, durées rapportées, chevauchement estimé | Productivité humaine équivalente, code de production, comparaison machine à machine |
| Interruption de relève, 3 h 40 | Rupture observée malgré le rappel | Cause technique précise |
| Alerte TEST reçue | Acheminement de ce message de test | Résilience du service ou reprise automatique réelle |
| 7 minutes d'une reprise constatée | Un délai ponctuel | Garantie générale ou effet causal de la vigie |
| Campagne fictive Lite | Effets observés sur son périmètre | Effet de produit intégré ou production réelle |
| Guetteur local | Nom et contenu de la note comparés à un acquittement volontaire | Identité, lecture prouvée, validation du document ou réveil autonome |
| Autorécursivité supervisée : consultation du registre fictif | Trois réponses concordantes sur le fond, deux citations identiques caractère par caractère. Deux simulations individuelles distinctes. | Synchronisation automatique, compréhension, continuité de la surveillance, résultat pour tout nouveau fil |
| Correction de routage après l'atelier | Mauvaise identité de fil constatée, correction du registre accusée, lecture déclarée par le fil d’origine via un relais humain | Transport sortant natif, réveil autonome, disponibilité du canal pour un autre agent |

**Définitions.** Skill = procédure réutilisable ; workflow = organisation des étapes ; rule = règle de décision ; hook = fonction associée à un événement ; APEX = skill de pilotage agentique structurée en quatre rubriques distinctes ; la boucle OODA est utilisée dans l'exécution bornée des lots, les gates et journaux documentent les décisions. Les termes ne désignent pas à eux seuls des mécanismes dont la fiabilité est démontrée.

**Limites de la mesure.** Les délais relatifs et décomptes viennent du registre et des échanges observés. Les dates, heures absolues et pièces privées ne sont pas publiées. Les traces détaillées des transferts et du service d'alerte restent des pièces distinctes. Les résultats scientifiques des campagnes Lite ont leur propre protocole, leurs versions et leurs dénominateurs. Cet article est un rétex d'ingénierie, pas un papier de validation de produit. 

## Références publiques

- Swarm-Lite, catalogue des scénarios, [révision documentaire PR 236](https://github.com/mo0ogly/swarm-lite/pull/236/files) et [tableau de bord des campagnes](https://mo0ogly.github.io/swarm-lite/fr/dashboard/).
- Cemri et al., *Why Do Multi-Agent LLM Systems Fail?*, 2025, v3. [Source](https://arxiv.org/abs/2503.13657v3)
- Fourney et al., *Magentic-One: A Generalist Multi-Agent System for Solving Complex Tasks*, 2024, v1. [Source](https://arxiv.org/abs/2411.04468v1)
- Agent2Agent Project, *Specification*, version 1.0.0. [Source](https://a2a-protocol.org/v1.0.0/specification/)
- Retour de praticiens, r/AI_Agents, consulté lors de la veille : [Source](https://www.reddit.com/r/AI_Agents/comments/1yv9db0/whats_the_simplest_reliable_setup_for_multiple_ai/)

## Pour refaire l'expérience

- [Télécharger le kit APEX documentaire — ZIP FR](https://github.com/mo0ogly/swarm-lite/blob/05690530b3b4538f36c9748052b8659d8feeb3f2fc72eaa439930e46823b1292/docs/atelier-documentaire-apex/Kit-atelier-documentaire-APEX-FR-r2.zip). Onze fichiers Markdown, dont un annuaire des fils et une remise adressée, exemple fictif, fiche APEX pédagogique, notes de versions, registre, journal, critères de restitution. L'exercice se réalise manuellement sans installation, sans script et sans fichier privé. Il est distinct des mécanismes de production des deux projets.
- [Swarm-Lite](https://github.com/mo0ogly/swarm-lite) : projet Python de recherche et de documentation à partir duquel j’ai conduit une partie de ces expériences.
- [Swarm](https://github.com/mo0ogly/swarm) : projet Rust distinct. Les observations et résultats rapportés ici ne constituent pas une qualification générale de ces produits.
