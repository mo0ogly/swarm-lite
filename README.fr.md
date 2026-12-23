# Swarm-Lite

[English](README.md) · [Site web](https://mo0ogly.github.io/swarm-lite/fr/)

Le lecteur de Swarm-Lite lit une trace locale au format JSON Lines pour répondre à une question précise : **qu’est-ce qui a été consigné pour cette tâche et cette révision, et où la trace s’arrête-t-elle ?** Il distingue acceptation, décision, action observée et effet déclaré confirmé. Il n’exécute aucune action, ne planifie rien, n’accorde aucun droit, ne contacte aucun réseau et ne reprend pas un fil arrêté.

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

[Architecture : Swarm et Swarm-Lite](docs/orchestration.fr.md) · [12 cas documentés](docs/retex-lab.fr.md) · [9 familles de scénarios à qualifier](docs/retex-gaps.fr.md)

## Lancer la campagne RETEX

Python 3.10+ et sa bibliothèque standard suffisent. Depuis la racine du dépôt :

```sh
sh scripts/demo-retex.sh
```

macOS : `./scripts/demo-retex.command`. Windows (PowerShell) : `& ".\scripts\demo-retex.ps1"`.

La campagne compare sept cas fictifs. Les deux variantes concordent trois fois et divergent quatre fois. Le contrôleur réel oppose six refus sans modifier l’état enregistré. Les deux variantes sont vérifiées par rapport aux résultats attendus. Aucun agent n’est lancé ; ce n’est pas un benchmark de modèles ou de prototypes de recherche.

[Navigateur RETEX](docs/retex-lab.fr.md) · [Manuel de la campagne](docs/retex-campaign.fr.md) · [Reproduire nos campagnes avec modèles](campaigns/REPLICATION.fr.md) · [Installation](INSTALL.fr.md) · [Architecture et démo de conférence](docs/orchestration.fr.md)

Approfondir : [coordination](docs/CONTROLLED-ORCHESTRATION.fr.md) · [hooks passifs](integrations/hooks/README.md) · [consignes agents](AGENTS.md) et [Claude](CLAUDE.md).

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
