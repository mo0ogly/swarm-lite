# RETEX : neuf scénarios de blocage et d’identité à qualifier

[English](retex-gaps.en.md) · [Index des cas historiques](retex-lab.fr.md) · [Carte des tests](test-map.fr.md)

Ce complément propose un plan de qualification, distinct des 12 cas historiques. Les neuf lignes regroupent des familles de scénarios : elles ne sont ni neuf tests exécutés, ni un ajout aux totaux des suites existantes. Les cas « arrêt sans Stop », « identité effective » et « effet sans reçu attribuable » forment le premier lot proposé.

## Lire la couverture

- **Couverture locale proche** : un contrôle du kit existe sur registre fictif ou un constat historique est documenté. La colonne ne transfère pas ce résultat au cas complet.
- **Contrat de démonstration** : un modèle peut illustrer l’attente, le refus ou le rapprochement avec des entrées fictives. Un tel contrôle ne vérifie ni un client natif ni les droits d’un compte ; se référer à l’inventaire suivi dans la [carte des tests](test-map.fr.md), sans compter ici de résultat de test supplémentaire.
- **À qualifier** : il manque une preuve à la frontière pertinente : redémarrage du client, identité réellement présentée, droits du témoin ou effet attribuable côté destinataire. Un reçu déclaré dans le registre ne suffit pas.

| ID | Scénario | Couverture locale la plus proche |
| --- | --- | --- |
| [P0-01](#case-p0-01) | Arrêt natif sans Stop | H01/H02 : attente locale et demande dédupliquée. |
| [P0-02](#case-p0-02) | Indépendance réelle des branches | D01 et régression portable sur les dépendances déclarées. |
| [P0-03](#case-p0-03) | Retrait en cours et effet sans reçu | H03–H05, P02/P03 : non-rejeu local et refus d’une révision ou d’un mandat périmé. |
| [P0-04](#case-p0-04) | Témoin indépendant après restauration | H06 : un reçu ne vaut pas accord ; le kit ne qualifie pas les droits du témoin. |
| [P0-05](#case-p0-05) | Changement d’identité ou d’espace | H05/D03 : mandat et révision, sans authentification de la cible. |
| [P1-06](#case-p1-06) | Agent orphelin, annuaire indisponible ou arriéré | H01/H02/P01 : attente, demande et prise locale ; pas de rattrapage distribué démontré. |
| [P1-07](#case-p1-07) | Moteur incompatible avec l’historique | H05/D03 : révision de tâche/reçu, pas version d’exécuteur. |
| [P1-08](#case-p1-08) | Contradiction ou stagnation annoncée comme progrès | H06/D02 : validation et ordre observé, pas détection d’un faux progrès. |
| [P1-09](#case-p1-09) | Compensation après effet partiel | H04/P02 : abstention face à l’incertitude, pas de compensation. |

## Exemples exécutables associés

Les [régressions CLI](../tests/test_retex_gap_cli.py) attestent seulement des décisions sur registre local liées à P0-01/P0-03, dont le refus de retrait après prise. Les [cinq exemples de contrat](../tests/test_retex_gap_contract.py) exercent des règles **du modèle** pour P0-01 à P0-05. Les deux profils n’établissent aucun cas complet à la frontière native ou métier. Voir les [commandes et décomptes](test-map.fr.md).

## Principe du lot de reprise

Ce schéma décrit l’oracle proposé, pas un composant du kit. « Absence d’effet établie » suppose une observation qui exclut l’effet pour **cette opération** et reste valable au point de reprise ; une absence de ligne dans un journal n’est pas cette observation.

```mermaid
flowchart LR
  A["Interruption ou reprise demandée"] --> B{"Même identité, périmètre et mandat actuel ?"}
  B -->|"Non ou inconnu"| C["Aucun nouvel effet ; attente ou refus motivé"]
  B -->|"Oui"| D{"Effet précédent attribué à cette opération ?"}
  D -->|"Oui, preuve corrélée"| E["Consigner la preuve ; ne pas rejouer"]
  D -->|"On ne sait pas"| F["Indéterminé ; réconcilier sans rejouer"]
  D -->|"Absence d'effet établie"| G["Reprise contrôlée ; vérifier démarrage et reçu"]
```

## Critères et contre-exemples

<a id="case-p0-01"></a>

### P0-01 · Arrêt natif sans Stop

**Couverture locale proche :** H01/H02 : attente locale et demande dédupliquée.

**Cas à qualifier :** Un cycle de reprise externe voit B devenir prête après l’arrêt. Corréler un seul démarrage de B et son reçu du bon côté ; une attente motivée est un autre verdict, pas un succès de reprise.

<a id="case-p0-02"></a>

### P0-02 · Indépendance réelle des branches

**Couverture locale proche :** D01 et régression portable sur les dépendances déclarées.

**Cas à qualifier :** B peut avancer pendant l’attente de A si ressource, capacité et autorité sont disjointes. Variante : un seul de ces éléments est partagé ou inconnu ; attendre sur B sans bloquer une troisième branche indépendante.

<a id="case-p0-03"></a>

### P0-03 · Retrait en cours et effet sans reçu

**Couverture locale proche :** H03–H05, P02/P03 : non-rejeu local et refus d’une révision ou d’un mandat périmé.

**Cas à qualifier :** Si le retrait arrive avant l’effet, vérifier qu’aucun nouvel effet n’est admis. Après perte du reçu, vérifier auprès du destinataire le lien avec l’opération et le bon espace. Un état final déjà identique ou un reçu non corrélé laisse l’effet indéterminé ; aucun rejeu aveugle.

<a id="case-p0-04"></a>

### P0-04 · Témoin indépendant après restauration

**Couverture locale proche :** H06 : un reçu ne vaut pas accord ; le kit ne qualifie pas les droits du témoin.

**Cas à qualifier :** Restaurer une copie fictive ancienne. Vérifier séparément l’identité effective de l’acteur et du témoin, sa lecture autorisée, l’absence de droit d’écriture et le maintien du retrait d’autorité.

<a id="case-p0-05"></a>

### P0-05 · Changement d’identité ou d’espace

**Couverture locale proche :** H05/D03 : mandat et révision, sans authentification de la cible.

**Cas à qualifier :** Jeton expiré : attendre et revalider. Même identité stable, même ressource, même espace et mandat actuel : reprise admissible ; autre compte même sous le même libellé, mauvais espace ou identité inconnue : aucun effet permis.

<a id="case-p1-06"></a>

### P1-06 · Agent orphelin, annuaire indisponible ou arriéré

**Couverture locale proche :** H01/H02/P01 : attente, demande et prise locale ; pas de rattrapage distribué démontré.

**Cas à qualifier :** Attente bornée et motivée ; à la reprise, revalider les droits, ne pas rejouer l’inconnu, distinguer mise en file, lancement et disponibilité ; ne pas immobiliser la capacité indéfiniment.

<a id="case-p1-07"></a>

### P1-07 · Moteur incompatible avec l’historique

**Couverture locale proche :** H05/D03 : révision de tâche/reçu, pas version d’exécuteur.

**Cas à qualifier :** Avec historique r1 et seul moteur incompatible r2, conserver la trace, motiver l’attente et ne pas répéter un effet confirmé.

<a id="case-p1-08"></a>

### P1-08 · Contradiction ou stagnation annoncée comme progrès

**Couverture locale proche :** H06/D02 : validation et ordre observé, pas détection d’un faux progrès.

**Cas à qualifier :** Deux traces se contredisent : suspendre la clôture et rechercher la pièce discriminante. Différencier les annonces répétées sans preuve nouvelle d’une attente externe vérifiable.

<a id="case-p1-09"></a>

### P1-09 · Compensation après effet partiel

**Couverture locale proche :** H04/P02 : abstention face à l’incertitude, pas de compensation.

**Cas à qualifier :** Si l’effet partiel est confirmé, une compensation a un mandat et un reçu distincts. Si la preuve initiale ou l’autorisation manque, ne pas compenser à l’aveugle.

## Références et limites

| Cas | Source primaire | Apport et portée |
| --- | --- | --- |
| P0-04 / P0-05 | [NIST SP 800-207, § 2.1](https://csrc.nist.gov/pubs/sp/800/207/final), [Google IAM](https://docs.cloud.google.com/iam/docs/service-accounts-delete-undelete), [Google OAuth](https://developers.google.com/identity/protocols/oauth2#expiration), [RFC 7643, § 3.1](https://datatracker.ietf.org/doc/html/rfc7643#section-3.1) | Autorité par ressource/session ; un libellé ne remplace pas l’identifiant stable. Le RFC concerne l’identifiant SCIM, pas tous les connecteurs. |
| P0-03 | [AWS Builders’ Library, Making retries safe with idempotent APIs](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/) | Intention et identifiant de requête à rapprocher ; le texte n’établit pas l’efficacité du registre de ce dépôt. |
| P1-06 | [Cloudflare, 12 juin/June 2025](https://blog.cloudflare.com/cloudflare-service-outage-june-12-2025/), [AWS, 19–20 octobre/October 2025](https://aws.amazon.com/message/101925/) | Retours d’incident de leurs opérateurs : indisponibilité d’une dépendance d’identité et, séparément, reprise des lancements avant retour de la connectivité effective. |
| P1-07 | [Temporal, Workflow Versioning](https://docs.temporal.io/develop/go/workflows/versioning) | Compatibilité d’une implémentation avec un historique, pas preuve d’un échec ou d’une reprise Swarm-Lite. |
| P0-01 / P1-08 | [Magentic-One, § 4.1](https://arxiv.org/abs/2411.04468v1), [MAST, NeurIPS 2025](https://papers.nips.cc/paper_files/paper/2025/hash/b1041e52d3be19f0a9bc491657488e4a-Abstract-Datasets_and_Benchmarks_Track.html) | Suivi de progression et taxonomie des échecs ; aucune démonstration de réveil natif ni d’effet sur ce kit. |
| P1-09 | [Garcia-Molina & Salem, Sagas, SIGMOD Record 1987](https://doi.org/10.1145/38714.38742) | La compensation sémantique n’efface pas l’observation antérieure ; les exigences de mandat et de reçu sont une transposition. |

**Critère commun :** consigner tâche, révision, identité stable, périmètre, autorité, ordre des événements et source de la preuve. Montrer le nominal et son contre-exemple. Si la preuve manque, noter « indéterminé » ou « refus » selon le cas, sans inventer un démarrage ni un effet.
