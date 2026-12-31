# Orchestration contrôlée, sans lancement automatique

[English](CONTROLLED-ORCHESTRATION.en.md)

L’orchestration contrôlée ne consiste pas seulement à relire les explications des agents. Elle enregistre les dépendances, exige une autorisation explicite pour la révision exacte de la tâche, permet à un seul intervenant de la prendre en charge et consigne la remise déclarée pour la prise en charge active. Le système coordonne ces décisions. Il ne choisit pas de modèle, n’appelle pas d’API, ne lance pas d’intervenant et ne réveille pas de fil. Pendant cette démo, le présentateur réalise le travail à la main avec des données fictives.

## Deux tâches suffisent

Prenons un catalogue fictif : **A**, préparer une courte description ; **B**, relire cette description selon une grille simple et remettre le verdict. B dépend de la remise de A. L’autorisation de A ne vaut pas pour B. Même autorisée, B attend si A n’a pas été remise ; la remise de A n’autorise pas B.

| Étape | Ce que le système peut indiquer | Ce qu’il ne peut pas déduire |
|---|---|---|
| Bloquée | Dépendance ou autorisation manquante | Qui doit autoriser ou si l’on peut passer outre |
| Autorisée et prête | Dépendance satisfaite et autorisation sur la révision exacte | Que le travail a commencé |
| Prise en charge | Un seul intervenant a réservé cette révision localement ; une seconde demande ne doit pas créer un deuxième titulaire | Que l’intervenant travaille ou qu’une action externe n’a eu lieu qu’une fois |
| Résultat observé à part | Le présentateur ou une source indépendante peut montrer la pièce | Le contrôleur ne fournit ni commande ni transition distincte pour cette observation |
| Remise | Le titulaire a fourni un reçu à la clôture de la révision | Que l’effet réel a eu lieu ou qu’un tiers a authentifié le reçu |

Une autorisation couvre uniquement la tâche et la révision désignées ; ne pas la réutiliser après modification. Une prise en charge incertaine reste visible. Avant de l’abandonner ou de répéter une action dont l’effet est incertain, rétablir les faits. Une commande qui réussit ne prouve pas une exécution réelle.

## Deux limites visibles plutôt qu’une relance aveugle

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart LR
  P["Plan versionné"] --> D{"Dépendances reçues ?"}
  D -->|Non| W["Bloqué : nommer les pièces manquantes"]
  D -->|Oui| R{"Autorisation active ?"}
  R -->|Non| H["Attente d’un mandat"]
  R -->|Oui| C["Réservation SQLite unique"]
  C --> T["Enveloppe sans jeton"]
  T --> X["Intervenant choisi par l’opérateur"]
  X --> Q{"Pièce et retour vérifiables ?"}
  Q -->|Oui| A["Accepter tâche et révision"]
  Q -->|Non| U["Inconnu : pas de rejeu"]
  A --> N["Réexaminer les dépendances suivantes"]
  classDef base fill:#0D3459,color:#FFFFFF,stroke:#9BC0DD,stroke-width:1.5px
  classDef choix fill:#5B3A8C,color:#FFFFFF,stroke:#D6C2F5,stroke-width:1.5px
  classDef bien fill:#1B5E20,color:#FFFFFF,stroke:#A5D6A7,stroke-width:1.5px
  classDef attente fill:#7A4100,color:#FFFFFF,stroke:#FFCC80,stroke-width:1.5px
  class P,C,T,X,N base
  class D,R,Q choix
  class A bien
  class W,H,U attente
```

D’un côté, le contrôleur prévient une double **réservation dans son registre**. De l’autre, il ne déduit pas le déroulement ni l’effet d’une action d’après cette réservation.

## Démonstration de six minutes

1. **0:00–0:45 — Dépendance et mandat.** Montrer A → B. Inspecter B avant de commencer. Demander : « Si j’autorise B maintenant, peut-elle démarrer ? » Montrer qu’elle attend toujours A.
2. **0:45–2:00 — Remettre A.** Autoriser et prendre en charge A sur sa révision exacte. Écrire à la main une description fictive. Montrer la pièce fictive séparément alors que B attend toujours. Clore A avec son reçu synthétique, puis inspecter de nouveau B.
3. **2:00–3:30 — Réserver B une seule fois.** Prendre en charge cette révision de B avec un premier intervenant, puis essayer depuis un deuxième processus. Le deuxième essai ne doit pas créer une autre attribution. Aucune réservation ne lance de modèle ni n’écrit dans un système métier.
4. **3:30–4:45 — Résultat et reçu sont distincts.** Relire manuellement la description fictive. Montrer séparément le résultat observé et la remise déclarée. Clore B avec un reçu fictif pour la même révision. Demander quelle observation supplémentaire montrerait qu’une cible réelle a effectivement changé.
5. **4:45–6:00 — Échec et repli.** Si le registre est incomplet ou contradictoire, s’arrêter et nommer ce qui manque. Comparer à [l’analyseur de traces hors ligne](agent-contract.fr.md) : action observée ne veut pas dire effet indépendant, accusé de réception ne veut pas dire réveil automatique, et un hook ne peut pas causer un événement antérieur. Si la démo ne tourne pas, faire le même déroulé sur papier en l’annonçant comme illustration, pas comme un test d’exécution réussi.

## Portabilité et limites

Le contrat est indépendant des fournisseurs : on peut le présenter sans modèle, compte cloud ni hook installé. Importer les signaux d’un hôte exige un adaptateur explicite et des tests distincts. Un atelier séparé peut examiner des hooks externes facultatifs pour recueillir des observations plus riches. Ni le registre local ni ce guide ne certifient l’isolation des processus, l’identité, l’application des droits sur un autre système ou la reprise automatique.

## Commandes

Depuis la racine du dépôt, lancer la démonstration vérifiée par assertions. Elle utilise une base temporaire et des valeurs fictives :

```sh
python -B examples/controlled_run.py
```

Pour la démonstration manuelle, partir de [l’exemple de plan fourni](../examples/controlled.plan.json) ou enregistrer ce plan minimal sous `demo-plan.json` dans un dossier local maîtrisé. Remplacer `demo.sqlite3` ci-dessous par le chemin d’une base de démonstration locale neuve.

```json
{"schema":1,"tasks":[{"id":"a","revision":1,"objective":"Prepare a sample card","expected_delivery":"Fixture card count recorded","depends_on":[]},{"id":"b","revision":1,"objective":"Check the sample card count","expected_delivery":"Fixture count checked","depends_on":["a"]}]}
```

```sh
python -m swarm_lite.controller --db demo.sqlite3 init demo-plan.json
python -m swarm_lite.controller --db demo.sqlite3 status
python -m swarm_lite.controller --db demo.sqlite3 approve a --revision 1 --by demo-human
python -m swarm_lite.controller --db demo.sqlite3 approve b --revision 1 --by demo-human
python -m swarm_lite.controller --db demo.sqlite3 claim b --revision 1
python -m swarm_lite.controller --db demo.sqlite3 claim a --revision 1
python -m swarm_lite.controller --db demo.sqlite3 complete a --revision 1 --token TOKEN_A --receipt "fixture-a-received"
python -m swarm_lite.controller --db demo.sqlite3 claim b --revision 1
python -m swarm_lite.controller --db demo.sqlite3 claim b --revision 1
python -m swarm_lite.controller --db demo.sqlite3 complete b --revision 1 --token TOKEN_B --receipt "fixture-b-received"
python -m swarm_lite.controller --db demo.sqlite3 status
```

Remplacer `TOKEN_A` et `TOKEN_B` par les jetons du JSON rendu après une prise en charge réussie. La première demande sur B est refusée car A est en attente ; la dernière est refusée car B est déjà prise en charge. Les refus sortent avec le code 2. Exécuter ligne par ligne : les refus volontaires interrompraient un script qui s’arrête à la première erreur. Le libellé `--by` n’est pas authentifié. `complete` consigne le reçu fourni par le titulaire du jeton, pas une preuve qu’un destinataire ou système externe a fait quoi que ce soit. Ne pas journaliser de vrais jetons de prise en charge.

Autres actions (scénarios distincts du parcours réussi) : révoquer avant prise en charge ; signaler un résultat incertain au lieu de déclarer la clôture.

```sh
python -m swarm_lite.controller --db demo.sqlite3 revoke a --revision 1 --by demo-human
python -m swarm_lite.controller --db demo.sqlite3 unknown a --revision 1 --token TOKEN_A --reason "no-independent-observation"
```

Une tâche `unknown` reste fermée jusqu’à ce que quelqu’un observe la destination. Consigner alors l’observation ; `--evidence` est une référence opaque, conservée dans le journal des accords et non vérifiée :

```sh
python -m swarm_lite.controller --db demo.sqlite3 reconcile a --revision 1 --outcome no_effect --evidence OBS-1 --by demo-human
```

`no_effect` rend la tâche approuvée de nouveau réservable ; l’ancien jeton reste sans effet. `effect` la clôt avec cette référence et débloque ses dépendantes. Si l’observation est ambiguë, laisser la tâche `unknown`. S’assurer que le premier intervenant est arrêté : le registre ne peut pas rattraper un effet externe tardif.

Le banc natif facultatif est séparé dans `integrations/continuity-lab` ; ces commandes ne l’installent ni ne l’appellent.


## Brancher un intervenant réel, sans lui confier le registre

Après une prise en charge valide, le coordinateur génère l’enveloppe ci-dessous. Elle contient objectif, livrable attendu et reçus amont ; **pas** de jeton. Transmettre volontairement cette enveloppe à l’intervenant déjà habilité, par le canal prévu. Demander l’artefact séparément ainsi que la réponse JSON exacte.

```sh
python -m swarm_lite.controller --db demo.sqlite3 prepare a --revision 1 --token TOKEN_A
python -m swarm_lite.controller --db demo.sqlite3 accept a --revision 1 --token TOKEN_A --result result-a.json
```

`result-a.json` :

```json
{"schema":1,"task":"a","revision":1,"deliverable":"fixture-a-received"}
```

Avant `accept`, ouvrir et vérifier le livrable hors du registre. La référence est opaque ; la CLI ne l’ouvre pas. Garder la base et le jeton chez le coordinateur ; la ligne de commande et le fichier de base supposent un poste et des opérateurs locaux de confiance. Ne transmettre ni dossier interne, ni état de production, ni jeton à l’intervenant. En cas de retour absent ou douteux : `status`, puis `unknown` si l’issue ne peut pas être établie. Ne pas relancer par défaut.

Le comparateur `python -B examples/compare_interventions.py` change un fait à la fois sur un plan fictif. C’est un test local des décisions, pas une réplication scientifique. Voir la [matrice sources/preuves](evidence.fr.md).
