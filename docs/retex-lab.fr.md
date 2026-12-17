# RETEX : 12 cas, un seul parcours de preuves

[English](retex-lab.en.md) · [Annexe tests et CI](test-map.fr.md) · [Recherche et sources](evidence.fr.md) · [Scénarios à qualifier : blocages et identités](retex-gaps.fr.md)

**[21 cas : faut-il relancer, attendre ou vérifier ?](campaigns/README.fr.md)**

Commencer ici. Les neuf cas hooks/pilote et les trois diagnostics sont historiques ; les exemples réécrits utilisent des données fictives. Les tests portables actuels vérifient des analogues précis, ni un déploiement en production ni un réveil automatique.

## Choisir un parcours

- **Découvrir (6 min) :** commencer par [D01](retex-analysis.fr.md#case-d01), puis [H03](retex-hooks.fr.md#case-h03) et [P01](retex-pilot.fr.md#case-p01). Terminer par la [démo de conférence](CONTROLLED-ORCHESTRATION.fr.md).
- **Exécuter :** suivre [l’installation](../INSTALL.fr.md), puis les [commandes et profils](test-map.fr.md#profils-et-commandes). Utiliser des données fictives et une copie jetable. Une répétition sur papier reste une illustration, pas un test réussi.
- **Auditer :** partir des identifiants ci-dessous et de la [carte recherche–preuves](evidence.fr.md). Les méthodes exactes, le lien CI et les décomptes historiques sont dans [l’annexe](test-map.fr.md).

Pour rejouer les exemples et contre-exemples : [campagnes avec et sans harnais](retex-campaign.fr.md).

## Navigateur des cas

| ID | Cas | Preuve ou analogue portable |
|---|---|---|
| H01 | [Prête après le dernier Stop](retex-hooks.fr.md#case-h01) | Historique ; contrôle local de disponibilité |
| H02 | [Quatre Stop, une demande de revue](retex-hooks.fr.md#case-h02) | Banc local ; demande ≠ action |
| H03 | [Réponse perdue, reçu conservé](retex-hooks.fr.md#case-h03) | Régression portable : reçu non rejoué |
| H04 | [Effet indéterminé](retex-hooks.fr.md#case-h04) | Portable : état inconnu, sans rejeu |
| H05 | [Mandat retiré ou révision périmée](retex-hooks.fr.md#case-h05) | Régressions portables : retrait et mauvaise révision |
| H06 | [Décision finale humaine](retex-hooks.fr.md#case-h06) | Régression portable : le reçu ne vaut pas accord |
| P01 | [Deux prises concurrentes](retex-pilot.fr.md#case-p01) | Démo portable : une prise ; aucun effet réel prouvé |
| P02 | [Mandat retiré, résultat incertain](retex-pilot.fr.md#case-p02) | Contrôles portables distincts : retrait et incertitude |
| P03 | [Reçu présent, réservation incertaine](retex-pilot.fr.md#case-p03) | Portable : pas de rejeu ; enveloppe ≠ remise |
| D01 | [Suspendre la compilation sans bloquer la revue](retex-analysis.fr.md#case-d01) | Historique : filtre relu, test Rust non exécuté |
| D02 | [Remise antérieure à Stop](retex-analysis.fr.md#case-d02) | Diagnostic historique de chronologie |
| D03 | [B r7 prête, reçu de r6](retex-analysis.fr.md#case-d03) | Diagnostic historique ; rejet portable hors révision |

## Interpréter la preuve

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

Un enregistrement structuré est une déclaration. Un essai local peut établir un comportement dans les conditions testées. Aucun des deux ne constitue une preuve indépendante d’un effet externe. Une demande rejetée est un refus observé ; un reçu manquant après une action possible laisse l’effet indéterminé. La suite portable compte 35 tests de Swarm-Lite et 5 exemples de modèle ; le banc Linux facultatif compte 57 tests. Voir [l’annexe](test-map.fr.md) pour les exécutions et décomptes historiques distincts.
