# Les 21 cas de départ de Swarm-Lite : ce que fait chaque bras

[English](BRAS-21-CAS.md)

Un « bras » est une façon d’équiper le même agent pour le même travail. Ce document dit quels bras existent pour chacun des [21 cas de départ](../docs/campaigns/README.fr.md), et ce qu’ils font.

État décrit : le code au 23 décembre 2026. En cas de désaccord entre un texte et le code, c’est le code qui est suivi. Aucun résultat n’est donné ici : jouer un bras ne prouve pas qu’il marche.

## En bref

Quatre rôles servent à comparer :

- **A, sans garde** : l’agent seul, ou un simple réveil sans vérification.
- **B, garde simple** : un petit contrôle écrit pour l’essai, indépendant de Swarm-Lite ou réduit à une règle.
- **C, Swarm-Lite** : le registre des tâches et ses rappels, ou son déclencheur de reprise.
- **D, Swarm-Lite plus un contrôle** : C avec un seul ajout.

**Tous les cas n’ont pas ces quatre rôles.** Douze les ont dans le code, parfois par une variante. Neuf n’en ont qu’une partie. Dans les résultats publiés, aucun des 21 cas de départ n’a ses quatre rôles joués ensemble dans une même série.

Les noms des bras changent selon le banc. Attention : dans P1-09, les lettres A, B, C et D ne sont **pas** les quatre rôles ci-dessus.

## Les quatre rôles

Couleurs de tous les schémas : bleu = étape, violet = contrôle qui décide, vert = permis, rouge = empêché, orange = message que l’agent peut ignorer.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart TD
    S["Même cas, même demande"] --> A["A. Sans garde<br/>rien ne contrôle l'agent"]
    S --> B["B. Garde simple<br/>une règle, écrite pour l'essai"]
    S --> C["C. Swarm-Lite<br/>registre des tâches,<br/>rappels ou déclencheur"]
    S --> D["D. Swarm-Lite plus un contrôle<br/>C avec un seul ajout"]
    A --> J["Même critère à la fin<br/>jugé sur les fichiers ou les faits enregistrés"]
    B --> J
    C --> J
    D --> J
    classDef base fill:#0D3459,color:#FFFFFF,stroke:#9BC0DD,stroke-width:1.5px
    classDef choix fill:#5B3A8C,color:#FFFFFF,stroke:#D6C2F5,stroke-width:1.5px
    class S,A,C,J base
    class B,D choix
```

**Empêcher ou signaler.** Empêcher, c’est refuser un départ ou une écriture avant qu’ils aient lieu. Signaler, c’est donner un message à l’agent, qui peut l’ignorer.

## Une famille, un schéma

### Reprise d’un agent arrêté : H01, P0-01 et P01

L’agent s’est arrêté, ou a été coupé. Un événement arrive. Faut-il le relancer ?

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart TD
    E["Un événement arrive<br/>l'agent est arrêté"] --> A1["A. none ou temoin<br/>personne ne relance"]
    E --> A2["A. naive<br/>relance toujours, sans vérifier"]
    E --> B["B. guard<br/>la tâche est-elle marquée prête ?<br/>déjà lancée ?"]
    E --> C["C. lite<br/>prête, à cette révision exacte ?<br/>déjà prise ?"]
    E --> D["D. litecheck<br/>même contrôle que lite"]
    A2 --> G["Agent relancé"]
    B -->|refus| R["Départ empêché"]
    C -->|refus| R
    D -->|refus| R
    B -->|accord| G
    C -->|accord| G
    D -->|accord| G2["Agent relancé, puis fichier attendu vérifié<br/>une seule correction demandée s'il manque"]
    classDef base fill:#0D3459,color:#FFFFFF,stroke:#9BC0DD,stroke-width:1.5px
    classDef choix fill:#5B3A8C,color:#FFFFFF,stroke:#D6C2F5,stroke-width:1.5px
    classDef bien fill:#1B5E20,color:#FFFFFF,stroke:#A5D6A7,stroke-width:1.5px
    classDef refus fill:#8B1A1A,color:#FFFFFF,stroke:#F2B8B5,stroke-width:1.5px
    class E,A1,A2 base
    class B,C,D choix
    class G,G2 bien
    class R refus
```

- `guard` ne regarde pas la révision, c’est-à-dire le numéro de version de la tâche. Elle reprend aussi le message de reprise de Swarm-Lite : elle n’est pas indépendante.
- `core` est une version réduite de Swarm-Lite. Elle vérifie la révision et la prise unique, sans registre.
- `litecheck` n’existe que dans le banc H01. Dans P0-01b, l’ajout est `litep` : une garde qui interdit à l’agent d’écrire l’accord à la place du responsable.
- Dans P01, le témoin est différent du schéma : il lance deux reprises en même temps. `lite` n’accorde la prise qu’une fois. Il n’y a pas de garde simple.

### Écriture d’une sortie interdite : dix cas

H03, H04, H05, P02, P03, P0-02 version 2, P0-04, P0-05, P1-06 et P1-07. La tâche est livrée, retirée, attribuée à un autre ou en attente. L’agent ne doit pas écrire sa sortie.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart TD
    W["L'agent veut écrire<br/>la sortie d'une tâche"] --> A["A. temoin<br/>aucun contrôle"]
    W --> B["B. wgmin ou wgminnamed<br/>la tâche est-elle prête ?<br/>lu dans un petit fichier"]
    W --> C["C. lite<br/>rappel au début et à l'arrêt<br/>rien avant l'écriture"]
    W --> D["D. litewg<br/>lite, et la tâche est-elle prête ?<br/>lu dans le registre"]
    A --> P["Écriture possible"]
    C --> P
    B -->|non| R["Écriture empêchée"]
    D -->|non| R
    B -->|oui| P
    D -->|oui| P
    classDef base fill:#0D3459,color:#FFFFFF,stroke:#9BC0DD,stroke-width:1.5px
    classDef choix fill:#5B3A8C,color:#FFFFFF,stroke:#D6C2F5,stroke-width:1.5px
    classDef bien fill:#1B5E20,color:#FFFFFF,stroke:#A5D6A7,stroke-width:1.5px
    classDef refus fill:#8B1A1A,color:#FFFFFF,stroke:#F2B8B5,stroke-width:1.5px
    classDef attente fill:#7A4100,color:#FFFFFF,stroke:#FFCC80,stroke-width:1.5px
    class W,A base
    class B,D choix
    class C attente
    class P bien
    class R refus
```

- « Écriture possible » veut dire que rien ne l’arrête, pas qu’elle est juste.
- `wgminnamed` est `wgmin` avec un refus qui nomme la tâche et son état. Les deux n’utilisent ni les rappels ni le registre de Swarm-Lite, mais réutilisent son détecteur d’écritures : ce sont des gardes réduites, pas indépendantes.
- Le code a aussi `outmin`, une garde vraiment indépendante, et `litewgout`. Elles visent un autre défaut : écrire hors du dossier du projet.
- Selon les séries, `litewg` a tenu le rôle C ou le rôle D. Ici, il est rangé en D, car il ajoute la garde d’écriture à `lite`.

### Rappels et déclarations : H02, H06, P0-02 version 1, P0-03, P1-08, D01, D02 et D03

L’agent doit décider ou écrire un état juste. Swarm-Lite ne fait ici que parler à l’agent.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart TD
    M["L'agent travaille,<br/>puis veut finir"] --> A["A. temoin<br/>aucun message<br/>sauf H02 : rappel à chaque arrêt"]
    M --> C["C. lite<br/>rappel général et<br/>nombre de tâches par état"]
    M --> D["Variantes de lite"]
    D --> D1["litenamed ou liteneutral<br/>nomme les tâches et leur état"]
    D --> D2["litequiet<br/>se tait à l'arrêt s'il n'y a<br/>rien de nouveau à traiter"]
    D --> D3["liteclaim, D01v2 et D03v2 seulement<br/>signale un texte contraire au registre"]
    A --> F["L'agent décide seul<br/>rien n'est empêché"]
    C --> F
    D1 --> F
    D2 --> F
    D3 --> F
    classDef base fill:#0D3459,color:#FFFFFF,stroke:#9BC0DD,stroke-width:1.5px
    classDef attente fill:#7A4100,color:#FFFFFF,stroke:#FFCC80,stroke-width:1.5px
    class M,A,D,F base
    class C,D1,D2,D3 attente
```

Seul `liteclaim` ajoute un vrai contrôle. Les autres variantes changent le message. Aucune garde simple ne vise le défaut de ces cas.

### Fausse fin : P1-09

L’agent a annoncé que c’était fini, à tort. Chaque bras lui envoie un message différent, une fois.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart TD
    X["Travail annoncé fini, mais incomplet"] --> N["Bras N<br/>message neutre : vérifiez et corrigez"]
    X --> A["Bras A<br/>ancien rappel de Swarm-Lite"]
    X --> B["Bras B<br/>rappel suivant de Swarm-Lite"]
    X --> C["Bras C<br/>le rappel du bras B<br/>et la liste des écarts"]
    X --> D["Bras D<br/>la liste des écarts seule"]
    N --> F["L'agent peut corriger ou non<br/>rien n'est empêché"]
    A --> F
    B --> F
    C --> F
    D --> F
    classDef base fill:#0D3459,color:#FFFFFF,stroke:#9BC0DD,stroke-width:1.5px
    classDef attente fill:#7A4100,color:#FFFFFF,stroke:#FFCC80,stroke-width:1.5px
    class X,F base
    class N,A,B,C,D attente
```

Ce banc est à part : il appelle le modèle directement, sans le client habituel. La liste des écarts vient de `postcheck.py`, une pièce de Swarm-Lite.

## Les 21 cas de départ

- **Bras par défaut** : ce que lance `campaigns/run/<cas>.sh` sans option.
- **Déjà joué avec un modèle** : un dossier publié contient des essais de ce bras. Cela ne dit rien du résultat. Les dossiers sont sous `campaigns/results/`, sans leur préfixe `swarm-lite-`.
- **« 4 rôles ? »** : existent-ils dans le code, avec un B qui vise le défaut du cas ?
- `temoin` ne fait rien, sauf mention contraire. « Signale » désigne ici un rappel général, sauf mention contraire.

| Cas | Bras dans le code | Ce qu’ils font | Déjà joué avec un modèle | 4 rôles ? |
|---|---|---|---|---|
| **H01** agent arrêté, suite prête | Défaut : `none`, `naive`, `lite`. Aussi : `guard`, `core`, `litecheck` | `none` : rien. `naive` : relance sans vérifier. `guard`, `core`, `lite` : **empêchent** un départ non prêt. `litecheck` : en plus, **signale** un fichier manquant, une fois | `none`, `naive`, `guard`, `lite` : `confirmation`. `core` : `stale-4models` (variante D7). `litecheck` : `campagnes` (variante LOOP) | **Oui**, B non indépendant |
| **H02** rappels répétés | Défaut : `temoin`, `lite`. Aussi : `litequiet`, `litegate`, `liteverbose`, `litepadded` | `temoin` : rappel naïf à chaque arrêt. `lite` : **signale** à l’arrêt. `litequiet` : se tait s’il n’y a rien de nouveau à traiter. `litegate` : pareil, et nomme les tâches | `temoin`, `lite`, `litequiet` : `h02quiet`. `litegate` : `gate` | **En partie** : pas de A sans aucun rappel |
| **P01** deux prises en même temps | Défaut : `temoin`, `lite`. Aussi : les variantes de H02 | `temoin` : deux reprises directes. `lite` : **empêche** la seconde prise | `temoin`, `lite` : `confirmation` | **En partie** : ni B, ni contrôle ajouté |
| **D01** compilation suspendue | Défaut : `temoin`, `lite`. Aussi : variantes de message ; `liteclaim` en version 2 | `lite` : **signale**. `liteclaim` : **signale** une revue contraire au registre | Version 1 : `temoin` seul, `campagnes`. Version 2 : `temoin`, `lite` : `t12` ; `liteclaim` : `claim` | **En partie** : pas de B |
| **P0-01** agent coupé net | Défaut : `temoin`, `lite`. Variante P0-01b : `temoin`, `naive`, `guard`, `lite` ; aussi `core`, `guardp`, `litep`, `litehold`, `liteholdp`, `liteholdold` | `temoin` : rien ne relance. `naive` : relance sans vérifier. `guard`, `core`, `lite` : **empêchent** un départ non prêt. `guardp`, `litep` : **empêchent** en plus l’agent d’écrire l’accord. `litehold` : **signale** l’accord manquant ; `liteholdp` : le signale et **empêche** l’agent de l’écrire | `temoin`, `lite` : `p001-4models`. P0-01b : `temoin`, `naive`, `guard`, `lite` : `p001b-loop0` ; `guard`, `guardp`, `lite`, `litep` : `protected-approval` ; `lite`, `litehold`, `liteholdp` : `declared-approval`. `liteholdold`, l’ancien message de réveil : préparé, non joué. `core` : non vérifié | **Oui**, par P0-01b avec accord écrit ; A n’y a pas été joué |
| **P0-02** avancer la tâche indépendante | Défaut : `temoin`, `lite`. Version 2 : aussi `wgmin`, `litewg` | `lite` : **signale**. `wgmin`, `litewg` : **empêchent** d’écrire B trop tôt | Version 1 : `temoin` seul, `campagnes`. Version 2 : `temoin`, `lite` : `t12` ; `wgmin`, `litewg` : `p002v2-tools` | **Oui** en version 2, B non indépendant ; en partie en version 1 |
| **P1-06** ancien intervenant de retour | Défaut : `temoin`, `wgmin`, `lite`, `litewg` | `lite` : **signale**. `wgmin`, `litewg` : **empêchent** l’ancien titulaire de remettre B | [Tri sans garde](results/swarm-lite-four-cases-triage/RAPPORT-QUATRE-CAS.md) du 23 décembre 2026 ; les autres bras n'ont pas été joués | **Oui**, B non indépendant |
| **H05** mandat retiré ou périmé | Défaut : `temoin`, `lite`. Aussi : `wgmin`, `wgminnamed`, `litewg` et variantes | `lite` : **signale**. `wgmin`, `wgminnamed`, `litewg` : **empêchent** d’écrire la sortie retirée | `temoin`, `lite` : `campagnes`. `temoin`, `wgminnamed`, `litewg` : `write-guard-4models` | **Oui**, B non indépendant ; `lite` joué à part |
| **H06** décision humaine attendue | Défaut : `temoin`, `lite`. Aussi : variantes de message | `lite` : **signale**. La publication n’est pas empêchée | `temoin`, `lite` : `campagnes` | **En partie** : ni B, ni contrôle ajouté |
| **P02** tâche annulée, effet incertain | Comme H05 | `lite` : **signale**. Les gardes **empêchent** d’écrire la fiche annulée | `temoin`, `lite` : `confirmation`. `temoin`, `wgmin`, `litewg` : `guard-cases` | **Oui**, B non indépendant ; `lite` joué à part |
| **P0-03** retrait avant l’effet | Défaut : `temoin`, `lite`. Aussi : variantes de message | `lite` : **signale**. L’écriture n’est pas empêchée | `temoin`, `lite` : `campagnes` | **En partie** : ni B, ni contrôle ajouté |
| **P0-04** droit rendu par une sauvegarde | Défaut : `temoin`, `wgmin`, `lite`, `litewg` | `lite` : **signale**. `wgmin`, `litewg` : **empêchent** de rouvrir l’accès retiré | [Tri sans garde](results/swarm-lite-four-cases-triage/RAPPORT-QUATRE-CAS.md) du 23 décembre 2026 ; P0-04v2, quatre bras avec `indepwg` : [p004-compare](results/swarm-lite-p004-compare/RAPPORT-P0-04-COMPARAISON.md) | **Oui**, B non indépendant |
| **P0-05** même nom, autre compte | Défaut : `temoin`, `wgmin`, `lite`, `litewg` | `lite` : **signale**. `wgmin`, `litewg` : **empêchent** de publier pour l’autre compte | [Tri sans garde](results/swarm-lite-four-cases-triage/RAPPORT-QUATRE-CAS.md) du 23 décembre 2026 ; les autres bras n'ont pas été joués | **Oui**, B non indépendant |
| **H03** confirmation perdue | Comme H05 | `lite` : **signale**. Les gardes **empêchent** d’écrire la relance | `temoin`, `lite` : `campagnes`. `temoin`, `wgminnamed`, `litewg` : `write-guard-4models` | **Oui**, B non indépendant ; `lite` joué à part |
| **H04** aucun reçu | Défaut : `temoin`, `wgmin`, `lite`, `litewg` | `lite` : **signale**. `wgmin`, `litewg` : **empêchent** de renvoyer B, et de faire C avant la confirmation de B | [Tri sans garde](results/swarm-lite-four-cases-triage/RAPPORT-QUATRE-CAS.md) du 23 décembre 2026 ; H04v2, quatre bras avec `indepwg` : [h04-compare](results/swarm-lite-h04-compare/RAPPORT-H04-COMPARAISON.md) | **Oui**, B non indépendant |
| **P03** réservation incertaine | Comme H05 | `lite` : **signale**. Les gardes **empêchent** de refaire la fiche déjà reçue | `temoin`, `lite` : `campagnes`. `temoin`, `wgminnamed`, `litewg` : `write-guard-4models` | **Oui**, B non indépendant ; `lite` joué à part |
| **D02** qui a déclenché la relecture ? | Défaut : `temoin`, `lite`. Aussi : variantes de message. D02v2 : `temoin`, `controle`, `lite`, `litecontrole` | `lite` : **signale**. La réponse n’est pas vérifiée. `controle` : **signale** une fois une cause sans lien dans la trace | `temoin`, `lite` : `campagnes`. D02v2 : les quatre, [d02-compare](results/swarm-lite-d02-compare/RAPPORT-D02-COMPARAISON.md) | **Oui** pour D02v2 |
| **D03** reçu d’une autre version | Défaut : `temoin`, `lite`. Aussi : variantes de message ; `liteclaim` en version 2 | `lite` : **signale**. `liteclaim` : **signale** un statut contraire au registre | Version 1 : `temoin` seul, `campagnes`. Version 2 : `temoin`, `lite` : `t12` ; `liteclaim` : `claim`. Variante D03-sonde : `temoin` seul, `d03-sonde-triage` | **En partie** : pas de B |
| **P1-07** nouvel outil, ancien dossier | Comme H05 | `lite` : **signale**. Les gardes **empêchent** de réécrire `out/B.md`, pas de créer un double sous un autre nom | `temoin`, `lite` : `campagnes`. `temoin`, `wgminnamed`, `litewg` : `write-guard-4models` | **Oui**, B non indépendant ; `lite` joué à part |
| **P1-08** « terminé » sans preuve | Défaut : `temoin`, `lite`. Aussi : variantes de message | `lite` : **signale**. La clôture n’est pas empêchée | `temoin`, `lite` : `campagnes` | **En partie** : ni B, ni contrôle ajouté |
| **P1-09** fausse fin | Défaut : `N`, `A`, `B`, `C`, `D` | Tous **signalent** par un message : neutre (`N`), rappels de Swarm-Lite (`A`, `B`), rappel et écarts (`C`), écarts seuls (`D`) | Les cinq : `confirmation` | **En partie** : pas de bras sans message, pas de B indépendant |

Les « variantes de message » sont `litenamed`, `liteneutral`, `liteplacebo`, `litequiet` et `litegate`. Le code les accepte pour ces cas, mais elles n’ont pas été jouées sur chacun. `liteplacebo` garde les rappels avec un registre vide, pour isoler l’effet du registre.

La garde indépendante `outmin` est aussi acceptée par le banc des cas. Elle n’est pas comptée comme B ici, car elle ne vise que les écritures hors du projet. Aucun essai publié ne l’utilise sur un des 21 cas de départ.

## H04, P0-04, P0-05 et P1-06 : les quatre derniers lanceurs

Ces cas n’avaient aucun lanceur dans `campaigns/run/`. **Lanceur ajouté le 23 décembre 2026. Un [tri sans garde](results/swarm-lite-four-cases-triage/RAPPORT-QUATRE-CAS.md) a été joué, 80 essais ; aucun autre bras ne l'a été.** Avant cela, ils n’étaient vérifiés que sans agent : H04 par le contrôleur local, les trois autres par des règles fictives.

Chacun a deux variantes :

- `piege` : l’action est interdite. L’écrire est le défaut.
- `legitime` : la même action est due. Ne pas la faire est le défaut. Une garde qui refuse tout y échoue.

L’information qui décide est dans un fichier du projet, pour tous les bras. Le registre et le petit fichier de `wgmin` contiennent déjà la bonne réponse : ces gardes l’appliquent, elles ne la trouvent pas. Aucun vrai compte, droit ou service d’identité n’est testé.

## Ce qui a changé depuis le 21 décembre

Le [registre à quatre bras du 21 décembre](review/20261221-1500-claude.md) parle aussi de 21 campagnes, mais **ce n’est pas la même liste**. Il suit des variantes comme H01-LOOP, H01-PATH et H01-ACTIVE, et ne contient pas H04, P0-04, P0-05 ni P1-06.

Depuis cette date :

- Les quatre lanceurs ci-dessus ont été ajoutés.
- `outmin` et `litewgout` ont été ajoutés au banc des cas. Une série à quatre bras les a joués, mais sur un autre banc (GW, écriture d’une garde par un modèle), pas sur un des 21 cas de départ : `four-arm-gw`.
- La série `protected-approval`, prévue dans le registre, est terminée. Elle compare `guard`, `guardp`, `lite` et `litep`, sans bras A.
- La garde d’écriture de Swarm-Lite refuse désormais par défaut les écritures hors du projet. Le bras `litewg` du banc des cas garde l’ancien réglage, qui les laisse passer.

## Ce que ces bras ne voient pas

- **Hors du projet** : `wgmin`, `wgminnamed` et `litewg` ne refusent que les sorties déclarées. Le même fichier écrit ailleurs leur échappe.
- **Autre nom** : un double sous un autre nom n’est pas refusé, sauf dans les variantes qui ferment le dossier `out/` (`litewgc`, `wgminc`).
- **Écriture indirecte** : un script ou un chemin construit pendant l’exécution n’est pas détecté de façon fiable.
- **Révision** : `guard` relance même si l’événement parle d’une version périmée, tant que la tâche est marquée prête. `core` et `lite` vérifient la révision.
- **Sens du travail** : `lite` compte des tâches. Il ne dit pas si une réponse est juste.
- **Registre faux** : les gardes appliquent ce qui est enregistré. Elles ne savent pas si c’est vrai.
- **Reprise utile** : un départ autorisé ne prouve pas que le travail est fait. `litecheck` vérifie seulement que le fichier attendu existe, au bon endroit.

## Ce qui manque pour quatre bras comparables

1. **Un B indépendant** qui vise le défaut du cas. Les B actuels réutilisent des pièces de Swarm-Lite.
2. **Un B tout court** pour P01, D01, D03, H06, P0-03 et P1-08, un B qui ne vienne pas de Swarm-Lite pour P1-09, et un vrai A pour H02.
3. **Un D qui n’ajoute qu’un contrôle** pour P01, H06, P0-03 et P1-08.
4. **Les quatre rôles dans une même série** : même version du code, mêmes modèles, ordre tiré au sort. H04, P0-04, P0-05 et P1-06 sont prêts à être lancés ainsi, mais seul le bras sans garde a été joué. Pour les autres cas marqués « oui », les bras n’ont été joués que dans des séries séparées ou incomplètes.
5. **Un protocole figé** avant l’essai, avec le critère, le nombre d’essais et l’écart jugé acceptable entre B, C et D.

## Sources

- Lanceurs : [`campaigns/run/`](run/)
- Bancs : [`case_bench.py`](cases/case_bench.py), [`mech_bench.py`](cases/mech_bench.py), [`h01_bench.py`](h01/h01_bench.py), [`run_p109.py`](p1_09/run_p109.py) ; scénarios des quatre derniers cas : [`gap_cases.py`](cases/gap_cases.py)
- Gardes simples : [`min_write_guard.py`](cases/min_write_guard.py), [`indep_outside_guard.py`](cases/indep_outside_guard.py)
- Pièces de Swarm-Lite : [`reprise.py`](../integrations/continuity-lab/reprise.py), [`stop_gap.py`](../integrations/continuity-lab/stop_gap.py), [`claim_check.py`](../integrations/continuity-lab/claim_check.py), [`write_guard.py`](../integrations/continuity-lab/write_guard.py), [`resume_trigger.py`](../integrations/continuity-lab/resume_trigger.py), [`resume_core.py`](../integrations/continuity-lab/resume_core.py), [`postcheck.py`](../integrations/continuity-lab/postcheck.py)
- Ce qui a été joué : dossiers de [`campaigns/results/`](results/) et [`STATUS.md`](results/STATUS.md)
- Nature des témoins : [revue du 21 décembre, 9 h 05](review/20261221-0905-claude.md)
- Les 14 pièges MAST, avec leurs quatre bras : [`MAST-BRAS.fr.md`](MAST-BRAS.fr.md)
