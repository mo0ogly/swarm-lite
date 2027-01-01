# Swarm-Lite

[English](README.md) · [Site web](https://mo0ogly.github.io/swarm-lite/fr/)

**Un agent IA s’arrête, reprend trop tôt, refait un travail déjà livré, ou se dit « terminé » à tort.** Swarm-Lite est un kit local pour repérer ces situations, et en empêcher certaines. Il utilise Python et sa bibliothèque standard, sans compte, sans clé et sans réseau. Rien n’est actif après un clone : tu choisis ce que tu branches.

## Ce que contient le kit

| Pièce | Ce qu’elle fait | Sa limite |
|---|---|---|
| Lecteur de traces | Dit ce qu’une trace consigne pour une tâche et une révision, et où elle s’arrête | Une étape déclarée n’est pas un effet vérifié |
| Contrôleur local | Refuse une tâche sans accord, à la mauvaise révision, bloquée ou déjà prise | Il ne lance rien |
| Reprise après interruption | Consulte le destinataire avant de renvoyer une commande | Le destinataire doit savoir répondre |
| [Laboratoire de continuité](integrations/continuity-lab/README.fr.md) | Registre, rappels, déclencheur de reprise, garde d’écriture, accord attendu, contrôle du mandat et des déclarations | Facultatif, désactivé par défaut |

## Ce que montrent les essais

> **Chaque scénario de Swarm-Lite doit être éprouvé en campagne.** Ce qui est fait, ce qui attend, les réessais et les archives : [tableau de bord](https://mo0ogly.github.io/swarm-lite/fr/dashboard/) · [la règle](rules/every-scenario-campaign.fr.md)

De vrais agents, sur des tâches fictives, jugés par un programme sur ce qu’ils laissent.

| Situation | Résultat | Portée |
|---|---|---|
| [Session arrêtée brutalement](campaigns/results/swarm-lite-lite-text-replay/CONFIRMATION-P001.md) | Elle reprend 10/10 avec Swarm-Lite, 0/10 sans rien | Reproduit, quatre modèles. Sans déclencheur, rien ne peut reprendre |
| [Finir la revue après une coupure](campaigns/results/swarm-lite-lite-vs-guard/RAPPORT-LITE-GARDE-RELECTURE.md) | 119/120 avec Swarm-Lite, 104/120 avec une garde simple | Établi sur quatre modèles réunis |
| [Refaire un résultat confirmé](campaigns/results/swarm-lite-guard-v2-compare/RAPPORT-GARDE-V2-COMPARAISON.md) | 0/20 défaut avec sa garde d’écriture, 8/20 avec ses rappels seuls | Un cas, un modèle |
| [Renvoyer une commande déjà reçue](campaigns/results/swarm-lite-verified-send-replay/RAPPORT-P0-02-COMMANDE.md) | 0/40 avec sa commande d’envoi vérifié, 19/20 sans rien | Un cas, un modèle. La commande est facultative |
| [Accord manquant déclaré au registre](campaigns/results/swarm-lite-declared-approval/RAPPORT-ACCORD-DECLARE.md) | 4/60 revues sans accord à la fin, contre 27/60 sans déclaration | Un cas, deux modèles |

**À savoir avant de l’utiliser :**

- **Les rappels seuls ne suffisent pas.** Dans cinq comparaisons à quatre bras, ils n’ont montré aucun effet.
- **Une garde refuse par construction.** Elle ne bloque que ce que le registre lui a dit d’interdire.
- **Aucun essai avec un vrai service externe.** Ces résultats ne prouvent rien pour ton système.

[État des campagnes](campaigns/results/STATUS.md) · [Refaire nos essais](campaigns/REPLICATION.fr.md) · [Méthode](campaigns/METHODOLOGY.fr.md)

## Les cas étudiés

<!-- cases:start -->
**113 scénarios** : 96 cas et variantes, 14 pièges tirés de la liste MAST, 3 études à part (factures, gardes écrites par des modèles). 108 ont leur propre lanceur, dont 108 joués avec un modèle, en 8916 essais publiés.
<!-- cases:end -->

**En attente de qualification du catalogue :** deux scénarios candidats supplémentaires et deux extensions de scénarios existants sont documentés pour arbitrage. Ils ne sont pas inclus dans les totaux publiés avant vérification de leur périmètre distinct et de leur entrée au catalogue. La cible serait de 115 scénarios distincts si les deux candidats sont admis ; les deux extensions n’augmentent pas ce décompte.

[Tous les cas, avec leurs résultats](campaigns/MATRICE-21-CAS.fr.md) · [En schémas](campaigns/ESSAIS-21-CAS.fr.md) · [Les pièges MAST](campaigns/MAST-ESSAIS.fr.md)

## De Swarm à Swarm-Lite

**Swarm** est le projet de coordination d’agents à l’origine du kit. Son [retour d’expérience publié](https://www.linkedin.com/pulse/jai-confi%25C3%25A9-la-coordination-%25C3%25A0-une-ia-pourquoi-est-ce-encore-pizzi-ftgde/) décrit un problème concret : une tâche peut être prête et autorisée sans avoir démarré, et un reçu de remise ne prouve pas que le résultat attendu a pris effet.

**Swarm-Lite** permet d’utiliser hors ligne deux briques : un lecteur de traces et un contrôleur SQLite local qui vérifie les dépendances, l’autorisation pour une révision précise et l’unicité de la prise en charge. La démo se lance manuellement sur des données fictives. Elle ne fait pas tourner le harnais d’origine de Swarm, ne lance pas d’agents, ne reprend pas un fil arrêté et ne vérifie pas indépendamment les effets externes.

Le schéma montre le [laboratoire de continuité](integrations/continuity-lab/README.fr.md), un module à part et facultatif : rien n’y est actif après un clone. Son registre est distinct de celui du contrôleur. Le lecteur de traces et le contrôleur n’utilisent aucun hook.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart TD
  A["Agent dans un tour actif"] --> H["Hooks facultatifs<br/>désactivés par défaut"]
  O["Opérateur ou source d’événements<br/>enregistre une décision"] --> L["Registre SQLite du laboratoire<br/>tâche, révision, état"]
  L --> H
  H -->|fin de tour| S["Rappel au Stop<br/>dans le même tour"]
  S --> A
  H -->|écriture| G{"Garde d’écriture facultative<br/>tâche de cette sortie prête ?"}
  G -->|Oui| W["Écriture permise"]
  G -->|Non| N["Écriture refusée"]
  L --> R{"Déclencheur de reprise facultatif<br/>prête, révision exacte, jamais prise ?"}
  R -->|Oui| F["Même fil arrêté relancé<br/>une fois par prise"]
  R -->|Non| X["Aucun lancement"]
  F --> A
  classDef base fill:#0D3459,color:#FFFFFF,stroke:#9BC0DD,stroke-width:1.5px
  classDef choix fill:#5B3A8C,color:#FFFFFF,stroke:#D6C2F5,stroke-width:1.5px
  classDef bien fill:#1B5E20,color:#FFFFFF,stroke:#A5D6A7,stroke-width:1.5px
  classDef refus fill:#8B1A1A,color:#FFFFFF,stroke:#F2B8B5,stroke-width:1.5px
  classDef attente fill:#7A4100,color:#FFFFFF,stroke:#FFCC80,stroke-width:1.5px
  class O,L,A,S base
  class G,R choix
  class W,F bien
  class N,X refus
  class H attente
```

[Architecture : Swarm et Swarm-Lite](docs/orchestration.fr.md)

## Lancer la campagne RETEX

Python 3.10+ et sa bibliothèque standard suffisent. Depuis la racine du dépôt :

```sh
sh scripts/demo-retex.sh
```

macOS : `./scripts/demo-retex.command`. Windows (PowerShell) : `& ".\scripts\demo-retex.ps1"`.

La campagne compare sept cas fictifs. Les deux variantes concordent trois fois et divergent quatre fois. Le contrôleur réel oppose six refus sans modifier l’état enregistré. Les deux variantes sont vérifiées par rapport aux résultats attendus. Aucun agent n’est lancé ; ce n’est pas un benchmark de modèles ou de prototypes de recherche.

[Navigateur RETEX](docs/retex-lab.fr.md) · [Manuel de la campagne](docs/retex-campaign.fr.md) · [Reproduire nos campagnes avec modèles](campaigns/REPLICATION.fr.md) · [Installation](INSTALL.fr.md) · [Architecture et démo de conférence](docs/orchestration.fr.md)

Approfondir : [coordination](docs/CONTROLLED-ORCHESTRATION.fr.md) · [hooks passifs](integrations/hooks/README.md) · [consignes agents](AGENTS.md) et [Claude](CLAUDE.md).

## Atelier APEX : exemple portable de coordination

Pour ceux qui souhaitent expérimenter la méthode sur un nouveau poste, l’[atelier documentaire public (ZIP, français, R2)](docs/atelier-documentaire-apex/Kit-atelier-documentaire-APEX-FR-r2.zip) propose un exercice autonome avec des notes fictives et un registre partagé. Le [ZIP anglais](docs/atelier-documentaire-apex/Kit-atelier-documentaire-APEX-EN-r2.zip) est aussi disponible.

L’exercice permet de distinguer un message déposé, une lecture déclarée, une réponse portant sur la bonne révision et une décision humaine. Il ne configure ni ne connecte les comptes IA et ne lance aucun agent. Voir le [retour d’expérience sur la coordination](https://mo0ogly.github.io/swarm-lite/fr/docs/docs/retex-coordination-modeles/) pour le contexte et les limites des essais.

Un candidat portable R4 ajoute un guide bilingue et des scripts de préparation locale pour Linux, Windows et macOS, avec vérification des copies documentaires initiales. Il a été testé uniquement sous Linux ; l’installation native sous Windows/macOS et la communication réelle entre modèles restent non vérifiées. R4 n’est pas encore téléchargeable publiquement.

## Lancer en local

Utiliser Python 3.10 ou plus récent. Aucun paquet à installer, aucun compte, aucune clé API ni dépendance tierce. Depuis la racine du dépôt :

```sh
python -m swarm_lite validate examples/catalogue.jsonl
python -m swarm_lite summarize examples/catalogue.jsonl --task catalogue --revision 1
python -m unittest discover -s tests -v
```

Si l’interpréteur est nommé `python3` sur ton système, utilise cette commande. La CLI accepte un fichier local contrôlé et ordinaire ou l’entrée standard (`-`) ; autour de l’essai, utiliser uniquement des données stables et expurgées.

## Lire le résultat

Dans l’exemple fictif, une mise à jour du catalogue a été acceptée et décidée, et l’action a été observée. La sortie indique `"state": "action_observed"` et le compteur `"effect_confirmed": 0`. Cela ne montre **pas** que le catalogue a réellement changé. Même un événement `effect_confirmed` reste une affirmation de la source, pas une preuve indépendante. Une trace absente ou des branches concurrentes donnent `unknown` avec un motif ; la CLI ne choisit pas la branche la plus optimiste. Le code de sortie 0 indique une entrée structurellement valide, pas une réussite métier. Le code 2 rejette une entrée invalide, sans résultat partiel.

Voir le [contrat d’entrée v1 versionné](docs/events-v1.md) et sa [référence en anglais](docs/events-v1.en.md). Le contrat de synthèse distingue l’étape observée, le motif d’indétermination, les compteurs, les doublons et la portée des preuves. La CLI ne consulte ni hooks installés, ni sessions d’agents, ni reçus signés, ni état externe.

## Ce qui a été testé

La CLI locale et les tests synthétiques visent à couvrir les quatre niveaux de preuve, les entrées invalides, les doublons identiques et contradictoires, les parents absents et les branches indépendantes sans emprunt de preuve. Un essai Linux cloud ne prouve pas la compatibilité Windows/macOS. La [matrice GitHub Actions](https://github.com/mo0ogly/swarm-lite/actions) lance les tests de la CLI sur Ubuntu, macOS et Windows avec Python 3.10 et 3.12. Consulter le résultat du commit visé : ces tests ne prouvent ni l’intégration à un SDK ni le fonctionnement dans un fil réel. Un seul workflow publie quelque chose : le [site web](rules/website.fr.md). Voir la [checklist de publication](docs/release-readiness.md).

## Droits et assistance

La CLI hors ligne et ses adaptateurs de diagnostic facultatifs reposent sur du code prévu pour le dépôt public et des exemples fictifs. Le harnais natif et les registres privés de Swarm ne sont pas fournis. Le code est disponible sous [licence PolyForm Noncommercial 1.0.0](LICENSE). La licence définit les usages non commerciaux autorisés. Elle n’est pas approuvée par l’OSI comme licence open source. Voir [contribution](CONTRIBUTING.md), [signalement de sécurité](SECURITY.md) et [journal des changements](CHANGELOG.md).
