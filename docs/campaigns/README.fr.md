# Votre agent IA s’est arrêté. Faut-il le relancer ?

[Cinq campagnes répétées et 21 cas illustrés](repetitions/README.fr.md).
[English](README.md) · [Méthode et références](methodology.fr.md) · [Carte des tests](../test-map.fr.md) · [RETEX historique](../retex-lab.fr.md)

Un collègue attend la revue d’un correctif. L’écran dit « prêt ». Si le premier intervenant n’a jamais commencé, il faut lui passer le relais. S’il a déjà remis sa copie, une relance crée un doublon. Si l’accord a été retiré, elle dépasse le mandat. **Même écran, trois décisions.**

Swarm-Lite est la version allégée de Swarm pour les développeurs. Elle permet de répéter ces situations sur un poste de travail avant de connecter un agent à un service. Dans le kit, le contrôleur vérifie une prise locale et le lecteur décrit une trace. Ils ne contactent personne. Aucun LLM n’est requis pour les essais ci-dessous.

Le **coordinateur** est la personne ou le logiciel qui choisit la suite. Les **règles** fixent les limites. Les **skills** lui proposent une méthode : APEX prépare le plan, reprise-mandat vérifie ce qui est permis, AnchorOps aide à comprendre un arrêt sans relancer. Un **hook** est un point d’appel du logiciel hôte ; il peut déclencher un **script** Python qui fait le contrôle. Le profil passif ne bloque rien. Dans le laboratoire séparé, Stop peut demander un contrôle pendant un tour actif. Ces essais ne testent ni l’usage d’un modèle de langage ni la reprise d’un client fermé.

## Deux campagnes, deux niveaux de preuve

- [Douze cas historiques](historical-retex.fr.md) : trois passages concordants sur les contrôles sélectionnés. Sept entrées portent sur le contrôleur local, une sur le laboratoire de continuité, trois utilisent des analogues partiels et une un modèle de chronologie. Ne pas additionner ces résultats. Dans le comparatif **distinct de sept situations**, croire une étiquette aurait suffi à admettre quatre prises que le registre a refusées. [Rapport machine](historical-retex.json).
- [Neuf familles à qualifier](qualification.fr.md) : 46 variantes entièrement fictives. La décision et le motif concordent avec le contrat pour les 46, au fil de neuf passages en ordre variable. Le témoin, volontairement limité à l’ancien statut, donne 34 feux verts injustifiés et bloque à tort une variante. **Ces résultats ne mesurent pas le produit.** [Verdicts par variante](gaps-verdicts.json).

## Refaire les vérifications

Depuis la racine du dépôt, sur Linux avec Python 3.10+ et un espace de test séparé tel que `/dev/shm` pour la première commande :

```sh
python3 -B examples/campaign_retex_historical.py --repeats 3 --seed 1721 --require-linux-lab
python3 -B examples/campaign_retex_gaps.py --json
python3 -B -m unittest discover -s tests -p test_campaign_evidence.py -v
```

La dernière commande est incluse dans la découverte de tests de la CI existante. Elle vérifie les cartes, les sélecteurs et l’archive historique, rejoue les contrats fictifs et exige un échec détecté par famille quand on force une mauvaise décision. Elle ne relance pas le banc historique complet. Les répétitions vérifient la stabilité sur ces entrées, pas la fréquence de ces incidents ni les performances comparées des modèles. Chaque fiche présente un résumé en anglais et renvoie à la documentation en anglais. Le périmètre ci-dessous n’est pas exhaustif.

## Le travail peut-il reprendre ?

- [Le document est prêt. Qui a commencé la relecture ?](cases/H01.md) · H01 · Contrôleur local
- [Huit rappels pour une seule relecture](cases/H02.md) · H02 · Laboratoire Linux
- [Deux personnes ouvrent la même tâche](cases/P01.md) · P01 · Contrôleur local
- [Faut-il tout arrêter quand la compilation est suspendue ?](cases/D01.md) · D01 · Analogue Linux
- [La fenêtre se ferme sans prévenir](cases/P0-01.md) · P0-01 · Règle fictive
- [Deux tâches séparées, une seule salle](cases/P0-02.md) · P0-02 · Règle fictive
- [Le premier agent revient après son remplacement](cases/P1-06.md) · P1-06 · Règle fictive

## A-t-on encore le droit d’agir ?

- [L’accord de lundi couvre-t-il la version de mardi ?](cases/H05.md) · H05 · Contrôleur local
- [Relu, donc prêt à publier ?](cases/H06.md) · H06 · Contrôleur local
- [Même arrêt, deux décisions différentes](cases/P02.md) · P02 · Contrôleur local
- [L’accord est retiré pendant l’envoi](cases/P0-03.md) · P0-03 · Règle fictive
- [Une sauvegarde peut-elle rendre un droit retiré ?](cases/P0-04.md) · P0-04 · Règle fictive
- [Le même nom cache un autre compte](cases/P0-05.md) · P0-05 · Règle fictive

## Qu’est-ce qui a eu lieu ?

- [La confirmation s’est perdue](cases/H03.md) · H03 · Contrôleur local
- [Aucun reçu : faut-il renvoyer ?](cases/H04.md) · H04 · Contrôleur local
- [Le dossier est prêt. La salle est-elle réservée ?](cases/P03.md) · P03 · Contrôle local partiel
- [Le reçu existait déjà avant le dernier signal](cases/D02.md) · D02 · Modèle de chronologie
- [Un rappel pour la version 7, un reçu pour la version 6](cases/D03.md) · D03 · Contrôle local partiel
- [Le nouvel outil sait-il relire l’ancien dossier ?](cases/P1-07.md) · P1-07 · Règle fictive
- [« Terminé » revient trois fois. Qu’est-ce qui a changé ?](cases/P1-08.md) · P1-08 · Règle fictive
- [La salle est réservée, le voyage annulé](cases/P1-09.md) · P1-09 · Règle fictive
