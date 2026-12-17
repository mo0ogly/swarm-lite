# Faut-il relancer ? 21 cas, cinq campagnes et leurs limites

Un écran indique « prêt ». L’accord a pu disparaître entre-temps. L’inverse existe aussi : votre écran dit encore « en attente » alors que la personne a donné son accord. **La bonne réponse ne consiste donc pas à bloquer davantage, mais à regarder ce qui a changé.**

Le 17 décembre 2026, sur 30 registres locaux neufs, nous avons fait arriver un accord après lecture de l’écran. L’ancienne étiquette aurait arrêté la tâche 30 fois. Une demande explicite au contrôleur l’a obtenue 30 fois. Sur ces mêmes registres, 30 demandes portant sur une mauvaise version ont été refusées alors que le statut courant était bien « prêt ». [Expérience C](C-registres.fr.md).

Swarm-Lite est un kit de développement. Un contrôle sur son registre local ne mesure ni les droits d’un compte dans Swarm, ni l’action d’un agent sur un service. L’expérience [E](E-accord.fr.md) montre comment attendre volontairement un accord sans figer une autre tâche.

## Les 21 cas

Le chiffre de chaque ligne porte sur **sa propre unité**. A reprend douze questions du retour d’expérience, sans rejouer les incidents originaux. B explore neuf autres questions sur des contrats fictifs. C à E approfondissent des mécanismes communs, sans ajouter de cas au tableau.

- **Local** : sous-ensemble de tests du contrôleur ; **labo** : programme de continuité isolé sur Linux ; **indirect** : une propriété voisine seulement.
- **Chronologie** et **contrat** : règle simulée, pas le produit. Pour B, on compare le verdict **et** sa justification à des réponses fixées dans le même dépôt. Le témoin se contente du dernier statut.
- **FA/FR** : feux verts injustifiés / refus injustifiés du témoin sur les variantes distinctes, pas sur les répétitions. FA = accepter au lieu d’attendre ou d’observer ; FR = ne pas accepter alors que le contrat permet l’examen. « n.a. » = comparaison binaire non applicable ici, pas zéro erreur.

| Cas | Question concrète | Épreuve par tour | Conforme / mesuré | FA/FR témoin | Ce qui reste hors preuve |
|---|---|---|---:|---|---|
| H01 | Le travail est devenu prêt après le dernier signal. Qui repart ? | Local · 1 test | 9/9 | n.a. | Réveil d’un hôte fermé |
| H02 | Plusieurs notifications de fin créent-elles plusieurs rappels ? | Labo · 1 test, 2 profils | 9/9 | n.a. | Début effectif d’un travail |
| P01 | Deux intervenants peuvent-ils prendre la même tâche ? | Local · 1 test, 8 demandes | 9/9 | n.a. | Unicité d’un effet distant |
| D01 | Une compilation en pause doit-elle bloquer la relecture ? | Indirect · 1 test Linux | 9/9 | n.a. | Exécution du test Rust d’origine |
| P0-01 | Ancien écran, nouveau droit : reprendre ou observer ? | Contrat · 6 variantes | 54/54 | 4/1 sur 6 | Ordonnanceur autonome |
| P0-02 | Deux tâches sans lien partagent-elles une ressource ? | Contrat · 4 variantes | 36/36 | 3/0 sur 4 | Détection des conflits réels |
| P1-06 | Un intervenant en retard peut-il revenir après reprise ? | Contrat · 6 variantes | 54/54 | 4/0 sur 6 | Contrôle de génération à destination |
| H05 | L’accord vise-t-il encore cette version ? | Local · 2 tests | 9/9 | n.a. | Annuler un effet déjà parti |
| H06 | Deux reçus remplacent-ils l’accord humain final ? | Local · 1 test | 9/9 | n.a. | Identité et délai de réponse de la personne |
| P02 | Retrait d’accord ou effet incertain : même raison d’attendre ? | Local · 2 tests | 9/9 | n.a. | État du service externe |
| P0-03 | Une opération a-t-elle abouti malgré une réponse perdue ? | Contrat · 9 variantes | 81/81 | 8/0 sur 9 | Attribution auprès de la destination |
| P0-04 | Le témoin peut-il modifier la pièce qu’il lit ? | Contrat · 4 variantes | 36/36 | 3/0 sur 4 | Isolation et droits réels |
| P0-05 | Le même nom désigne-t-il encore la même personne ? | Contrat · 4 variantes | 36/36 | 3/0 sur 4 | Authentification |
| H03 | Faut-il recommencer après un reçu déjà consigné ? | Local · 1 test | 9/9 | n.a. | Réception par un tiers |
| H04 | L’effet est inconnu : peut-on recommencer ou libérer la suite ? | Local · 1 test | 9/9 | n.a. | Résolution de l’inconnu |
| P03 | Un dossier préparé ou un reçu valide prouve-t-il l’envoi ? | Indirect · 2 tests | 9/9 | n.a. | Livraison réelle |
| D02 | Le dernier signal a-t-il provoqué le résultat ? | Chronologie · 5 séquences | 45/45 | n.a. | Cause positive du résultat |
| D03 | Le reçu correspond-il à la demande en cours ? | Indirect · 2 tests | 9/9 | n.a. | Rattachement automatique des anciens rappels |
| P1-07 | Le nouveau lecteur peut-il interpréter une ancienne trace ? | Contrat · 3 variantes | 27/27 | 2/0 sur 3 | Migration du moteur |
| P1-08 | Des rapports contradictoires prouvent-ils un progrès ? | Contrat · 5 variantes | 45/45 | 3/0 sur 5 | Résolution auprès d’un tiers |
| P1-09 | Peut-on annuler une opération partielle ? | Contrat · 5 variantes | 45/45 | 4/0 sur 5 | Compensation externe effective |

**Aucune ligne non exécutée dans ce profil Linux.** Les tests regroupés dans une ligne comptent pour un seul verdict par tour. D02 détaille ses 5 × 9 verdicts, pas 45 incidents. Dans B, les 46 variantes ont été permutées neuf fois. Le contrat fictif n’a produit ni FA ni FR sur les 414 comparaisons ; le témoin en produit 34 et 1 sur les 46 variantes distinctes. Ni les variantes choisies ni les 9 tours ne forment un échantillon de production. Pas de pourcentage global, de test de significativité ni de classement de LLM.

## Où intervient le diagnostic ?

Le coordinateur est la personne ou le logiciel qui choisit la suite du travail. Une méthode écrite (*skill*) l’aide à cadrer le plan (APEX), à vérifier ce qui peut continuer (reprise-mandat) ou à examiner une anomalie (AnchorOps). Un *hook* est un point d’appel du logiciel hôte. Il peut exécuter un script Python ; il ne remplace ni la personne qui autorise, ni la destination qui observe l’effet.

**Aucune de ces trois skills n’a été exécutée dans ces campagnes.** La colonne « à lire » des rapports explique où AnchorOps pourrait chercher une divergence en lecture seule. La campagne A éprouve notamment un hook dans son laboratoire, pas dans un client natif. Aucun appel de modèle, aucun message à un véritable agent, aucune modification de droits ni d’effet externe.

## Dossiers et données

[21 schémas détaillés, contrôles et limites](schemas/README.fr.md).

- [A · Contrôles historiques et sept comparaisons appariées](A-historique.fr.md) : que vérifie chaque test ?
- [B · Neuf contrats et neuf erreurs volontairement introduites par graine](B-contrats.fr.md) : que manque-t-il au témoin ?
- [C · 30 registres, instantanés anciens et prises concurrentes](C-registres.fr.md) : qu’apportent la relecture, la révision et la prise exclusive ?
- [D · Neuf traces et la frontière entre action et effet](D-traces.fr.md) : que raconte réellement le journal ?
- [E · Le feu vert qui manque](E-accord.fr.md) : pourquoi garder une étape bloquée ?
- [Tableau CSV](stats.csv) · [Observations et empreintes JSON](results.json) · [Pilote de reproduction](reproduce.py).

## Reproduire sur la révision étudiée

La [révision testée](https://github.com/mo0ogly/swarm-lite/commit/ecd93cb1999a5ad8dbc30e922eb8c9e6883c7c1dedda3c9b1588a46aabad3c81) précède ce dossier. Le pilote reste **hors** de la copie de code testée. Sous Linux x86_64, CPython 3.12.16, bibliothèque standard, Git et système de fichiers séparé pour `/dev/shm`, depuis la racine d’une copie contenant le présent dossier :

```sh
set -eu
guide="$PWD/docs/campaigns/repetitions"
work="$(mktemp -d)"
git clone --no-checkout https://github.com/mo0ogly/swarm-lite.git "$work/code"
cd "$work/code"
git checkout --detach ecd93cb1999a5ad8dbc30e922eb8c9e6883c7c1dedda3c9b1588a46aabad3c81
python3 -B "$guide/reproduce.py" "$work/rejeu"
cmp "$guide/stats.csv" "$work/rejeu/stats.csv"
printf 'Dossier de comparaison : %s\n' "$work/rejeu"
```

Le téléchargement requiert le réseau, pas les essais. Avec un clone local exact et propre, commencer à la commande Python en précisant un dossier de sortie neuf hors du clone. Le pilote refuse une autre révision ou un espace de travail modifié ; il s’arrête en cas d’écart. Les résultats comprennent 75 fichiers JSON hors du dépôt (3 historiques, 3 contrats, 27 erreurs injectées, 30 registres, 3 séries de traces, 9 accords). Le [résumé](results.json) garde les empreintes SHA-256, pas les bases ni les jetons. Les empreintes vérifient l’intégrité des fichiers, pas la véracité d’une action externe. Une autre plateforme peut produire des octets différents : examiner alors chaque verdict, l’environnement et les versions avant de conclure.

**Périmètre de la CI.** Le [workflow de la révision](https://github.com/mo0ogly/swarm-lite/blob/ecd93cb1999a5ad8dbc30e922eb8c9e6883c7c1dedda3c9b1588a46aabad3c81/.github/workflows/test.yml) teste plusieurs systèmes et versions. Les mesures de ce dossier sont locales au banc Linux, pas un résultat de ce workflow. [Méthode initiale, références et définitions](../methodology.fr.md).

## Contre-vérification

Le [second calcul et la graine supplémentaire](contre-verification.fr.md) sont hors tableau. Le rejeu complet de la commande sur le même environnement a reproduit les 75 empreintes et les deux fichiers de synthèse à l’octet près. La [variante sans mandat en P0-05](B-contrats.fr.md) reste elle aussi séparée. Ces contrôles vérifient le calcul, pas la représentativité des scénarios.
