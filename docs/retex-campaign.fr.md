# Campagnes de démonstration : avec et sans harnais

[English](retex-campaign.en.md) · [Index des 12 cas](retex-lab.fr.md) · [Annexe de validation](test-map.fr.md)

La démo rejoue des **demandes de prise en charge**, pas le travail des agents. Utiliser un clone de confiance et Python 3.10 ou plus récent. La seule écriture est un registre fictif et jetable, distinct pour chaque cas. Aucun modèle, réseau, hook natif ou système métier n’est appelé.

## Lancer

```sh
sh scripts/demo-retex.sh                         # Les deux campagnes
sh scripts/demo-retex.sh --campaign admission    # Éligibilité, mandat et dépendances
sh scripts/demo-retex.sh --campaign continuity   # Retrait, incertitude et reçu existant
sh scripts/demo-retex.sh --json                  # Sortie structurée
```

Sous macOS : `./scripts/demo-retex.command --json`. Sous Windows (PowerShell) : `& ".\scripts\demo-retex.ps1" -Campaign all -Json`. Si le lanceur PowerShell n’est pas autorisé, utiliser directement `py -3 -B examples/retex_campaign.py --json`, sans changer la politique. Le code 0 signifie que les assertions de la campagne sont vérifiées. Il ne signifie pas que chaque demande a été acceptée. Une différence inattendue ou un registre modifié par un refus fait échouer la campagne.

## Ce que « sans harnais » veut dire ici

Les deux bras reçoivent la **même demande** (tâche, révision, dernier état affiché). Le témoin simplifié ne prend qu’une décision simulée : une étiquette `ready` suffit. Il ne réserve rien. Le bras contrôlé interroge le registre à jour et appelle la vraie commande `claim` du kit. Il compare notamment la révision, l’autorisation, les dépendances et la présence d’un résultat précédent. L’accès à l’état à jour est précisément la différence étudiée.

```mermaid
flowchart LR
  A["Même demande fictive"] --> B["Témoin : dernier état affiché"]
  A --> C["Contrôleur : état actuel et révision demandée"]
  B --> D["Décision simulée · aucune écriture"]
  C --> E["Réservation locale ou refus motivé"]
  D --> F["Comparer les décisions"]
  E --> F
  F --> G["Vérifier que tout refus laisse le registre inchangé"]
```

## Les cas à montrer

| Campagne | Cas | Témoin | Contrôleur |
|---|---|---|---|
| Admission | Révision valable et mandat actif | Prendrait la tâche | Réserve, sans inventer de reçu |
| Admission | Autorisation absente, état non prêt | Ne prendrait pas | Refuse |
| Admission | Dépendance prise en charge mais sans reçu | Ne prendrait pas | Refuse |
| Admission | Tâche affichée prête, demande r2 pour une tâche r1 | Prendrait | Refuse la révision |
| Continuité | Dernière annonce prête, mandat retiré depuis | Prendrait | Refuse |
| Continuité | Dernière annonce prête, tentative précédente non élucidée | Prendrait | Refuse le rejeu |
| Continuité | Dernière annonce prête, reçu déjà enregistré | Prendrait | Refuse le doublon |

**Contre-épreuve.** Les deux bras laissent passer le cas valide et s’abstiennent dans deux cas déjà visibles comme non prêts. Sur les quatre autres entrées, le témoin prendrait à tort. Dans les six refus, le contrôleur doit laisser l’état persistant inchangé. Demander au public de prédire le verdict avant d’afficher le résultat.

Ce test mesure **des décisions locales sur ces sept entrées**, pas la performance d’un modèle ou d’un agent, la fréquence d’une erreur dans le monde réel, ni un démarrage exactement une fois. Le témoin est une règle pédagogique volontairement limitée, pas un modèle représentatif de tous les systèmes sans harnais. Les 12 cas historiques restent documentés à part dans l’index.
