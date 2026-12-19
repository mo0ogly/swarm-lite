# Swarm-Lite

[English](README.md)

Le lecteur de Swarm-Lite lit une trace locale au format JSON Lines pour répondre à une question précise : **qu’est-ce qui a été consigné pour cette tâche et cette révision, et où la trace s’arrête-t-elle ?** Il distingue acceptation, décision, action observée et effet déclaré confirmé. Il n’exécute aucune action, ne planifie rien, n’accorde aucun droit, ne contacte aucun réseau et ne reprend pas un fil arrêté.

## De Swarm à Swarm-Lite

**Swarm** est le projet de coordination d’agents à l’origine du kit. Son [retour d’expérience publié](https://www.linkedin.com/pulse/jai-confi%25C3%25A9-la-coordination-%25C3%25A0-une-ia-pourquoi-est-ce-encore-pizzi-ftgde/) décrit un problème concret : une tâche peut être prête et autorisée sans avoir démarré, et un reçu de remise ne prouve pas que le résultat attendu a pris effet.

**Swarm-Lite** permet d’utiliser hors ligne deux briques : un lecteur de traces et un contrôleur SQLite local qui vérifie les dépendances, l’autorisation pour une révision précise et l’unicité de la prise en charge. La démo se lance manuellement sur des données fictives. Elle ne fait pas tourner le harnais d’origine de Swarm, ne lance pas d’agents, ne reprend pas un fil arrêté et ne vérifie pas indépendamment les effets externes.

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

La CLI locale et les tests synthétiques visent à couvrir les quatre niveaux de preuve, les entrées invalides, les doublons identiques et contradictoires, les parents absents et les branches indépendantes sans emprunt de preuve. Un essai Linux cloud ne prouve pas la compatibilité Windows/macOS. La [matrice GitHub Actions](https://github.com/mo0ogly/swarm-lite/actions) lance les tests de la CLI sur Ubuntu, macOS et Windows avec Python 3.10 et 3.12. Consulter le résultat du commit visé : ces tests ne prouvent ni l’intégration à un SDK ni le fonctionnement dans un fil réel. Aucun workflow ne déploie quoi que ce soit. Voir la [checklist de publication](docs/release-readiness.md).

## Droits et assistance

La CLI hors ligne et ses adaptateurs de diagnostic facultatifs reposent sur du code prévu pour le dépôt public et des exemples fictifs. Le harnais natif et les registres privés de Swarm ne sont pas fournis. Le code est disponible sous [licence PolyForm Noncommercial 1.0.0](LICENSE). La licence définit les usages non commerciaux autorisés. Elle n’est pas approuvée par l’OSI comme licence open source. Voir [contribution](CONTRIBUTING.md), [signalement de sécurité](SECURITY.md) et [journal des changements](CHANGELOG.md).
