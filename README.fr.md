# Swarm-Lite

[English](README.md)

Le lecteur de Swarm-Lite lit une trace locale au format JSON Lines pour répondre à une question précise : **qu’est-ce qui a été consigné pour cette tâche et cette révision, et où la trace s’arrête-t-elle ?** Il distingue acceptation, décision, action observée et effet déclaré confirmé. Il n’exécute aucune action, ne planifie rien, n’accorde aucun droit, ne contacte aucun réseau et ne reprend pas un fil arrêté.

## Coordination contrôlée en deux commandes

Le contrôleur local tient le plan, l’autorisation pour une révision, la prise en charge exclusive et le reçu déclaré ou l’incertitude. Il ne lance pas de modèle et ne réveille pas de fil arrêté.

```sh
python -B examples/controlled_run.py
python -B examples/compare_interventions.py
```

- [Guide d’orchestration contrôlée](docs/CONTROLLED-ORCHESTRATION.fr.md) · [Sources et preuves](docs/evidence.fr.md) · [Carte des tests, configurations et cas du RETEX](docs/test-map.fr.md) · [Atelier RETEX : 12 cas](docs/retex-lab.fr.md)
- [Hooks de diagnostic passif](integrations/hooks/README.md) · [Laboratoire SQLite isolé](integrations/continuity-lab/README.fr.md)

- [Installation et dépannage](INSTALL.fr.md)
- [Architecture, schémas Mermaid et démo conférence](docs/orchestration.fr.md)
- [APEX](skills/apex/SKILL.md) · [reprise-mandat](skills/reprise-mandat/SKILL.md) · [AnchorOps](skills/anchorops/SKILL.md) · [AGENTS.md](AGENTS.md) · [CLAUDE.md](CLAUDE.md) · [Règles](rules/controlled-execution.fr.md)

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
