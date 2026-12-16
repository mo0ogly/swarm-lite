# Atelier RETEX : décider à partir de la bonne preuve

[English](retex-lab.en.md) · [Carte historique](test-map.fr.md) · [Sources et preuves](evidence.fr.md) · [Installation](../INSTALL.fr.md)

Ce dossier approfondit **neuf scénarios comparatifs retracés dans le RETEX et trois cas d’analyse**. Les exemples sont réécrits avec des données fictives. Les traces originales, les identifiants et les notes privées ne sont pas publiés. Les anciens scénarios ne sont pas annoncés comme rejoués sur le kit actuel.

## Parcours

| Groupe | Cas | Document |
|---|---:|---|
| Hooks et registre : distinguer disponibilité, contrôle, reçu, mandat et décision finale | 6 | [Les six cas A/B](retex-hooks.fr.md) |
| Pilote simulé : arbitrer des prises concurrentes, un retrait et l’incertitude | 3 | [Les trois cas du pilote](retex-pilot.fr.md) |
| Analyse : sélectionner le bon test, qualifier la chronologie, rapprocher une révision | 3 | [Les trois cas d’analyse](retex-analysis.fr.md) |

## Comment noter un essai

```mermaid
flowchart LR
  A["Écrire le résultat attendu avant de lancer"] --> B["Fixer tâche, révision, mandat et environnement"]
  B --> C["Changer une seule condition"]
  C --> D["Observer commande, code de sortie et état avant/après"]
  D --> E{"La preuve cible est-elle présente ?"}
  E -->|Oui| F["Conclure au niveau effectivement vérifié"]
  E -->|Non| G["Indéterminé ou refus, suivant le protocole"]
  G --> H["Chercher la pièce manquante sans rejouer à l’aveugle"]
```

- **Niveau 1 :** une déclaration structurée existe. Une réservation n’est pas un démarrage et un reçu désigne seulement ce qu’une source dit avoir reçu.
- **Niveau 2 :** un essai local observe un comportement déterminé sur des données maîtrisées. C’est le niveau des régressions ci-dessous.
- **Niveau 3 :** un effet externe est vérifié indépendamment pour la même tâche et la même révision. Ce niveau n’est pas démontré par cet atelier.
- **Ne pas confondre refus et incertitude.** Si une demande hors révision est effectivement rejetée, le refus est observable. Si le reçu manque après une tentative potentiellement exécutée, l’effet reste inconnu.

## Régressions du contrôleur portable

Depuis la racine du dépôt, sur un clone de confiance :

```sh
python -B -m unittest discover -s tests -p test_retex_regressions.py -v
```

Les [six régressions](../tests/test_retex_regressions.py) démarrent un nouveau registre jetable à chaque cas. Elles vérifient :

1. un reçu établi n’est ni rejoué ni remplacé ;
2. une autorisation révoquée avant prise en charge n’est pas réutilisable ;
3. une branche incertaine ne bloque pas une branche indépendante déjà autorisée, mais bloque sa dépendante ;
4. les reçus amont ne valent ni validation humaine finale ni preuve d’un effet ;
5. relire une enveloppe ne crée pas de nouveau reçu et ne révèle pas le jeton du coordinateur ;
6. une remise hors tâche ou hors révision est refusée sans mutation ; la remise correcte clôt la révision testée.

Ce sont six cas supplémentaires du **kit portable**. Ils ne s’additionnent pas avec les 103 invocations historiques et ne reproduisent pas un arrêt de client, un réveil de fil ou une action en production.

## Préparer une démo de conférence

Montrer d’abord un cas positif, puis l’échec contrôlé : **l’autorisation existe mais le reçu du prérequis manque**. Rejouer le même cas avec ce reçu, sans changer l’autorisation. Demander au public ce que prouve alors l’état `ready`. La réponse attendue : il indique qu’une prise en charge est admissible, pas qu’elle a eu lieu. Pour une démonstration sans machine, utiliser le même graphe et deux fiches avant/après ; annoncer explicitement qu’il s’agit d’une illustration et non d’un essai exécuté.
