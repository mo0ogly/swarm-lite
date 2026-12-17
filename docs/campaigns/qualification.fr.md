# Campagne RETEX · neuf familles à qualifier

[Retour aux 21 cas](README.fr.md) · [English overview](README.md) · [Verdicts par variante](gaps-verdicts.json)

**Statut : modèle synthétique hors ligne.** Aucune installation, connexion, exécution de tâche ni mutation de système. Les neuf familles de la [carte RETEX figée](https://github.com/mo0ogly/swarm-lite/blob/6c7a781b24d0753d9fe9932694cc174f82b736399f1135edd6f47e9a56deeca0/docs/retex-gaps.fr.md) sont représentées. Elles ne s’ajoutent pas aux douze cas historiques, aux tests du produit ou au banc de continuité comme un nouveau décompte de cas réels.

## Question et protocole

**Hypothèse réfutable :** quand le statut affiché est périmé, vérifier le mandat, la preuve et l’état pertinents permet de sélectionner correctement l’attente, l’observation ou la candidature à une reprise fictive dans les variantes préspécifiées. Un seul verdict ou motif inattendu, ou une dépendance au réordonnancement, réfute la conformité de ce modèle à cet oracle.

- **Unité de comparaison :** une variante nommée, à mêmes faits pour les deux bras. Les 46 variantes sont délibérément choisies, pas échantillonnées dans une population.
- **Témoin pédagogique :** le statut ancien `ready` suffit pour admettre fictivement ; tout autre statut entraîne l’attente. Il n’est pas censé restituer les motifs ni représenter les systèmes dits « sans harnais ».
- **Modèle de contrat :** fonctions pures sur la liste de faits ; aucun appel au produit et aucun effet. `allow` = candidat à un examen / une prise autorisée, jamais lancement ni succès ; `observe` = conserver une observation, sans prendre ni rejouer ; `wait` = attendre ou refuser dans le scénario concerné.
- **Oracle :** étiquettes et motifs de référence écrits à la main dans le catalogue, avant exécution ; pas de calcul construit à partir de la sortie du modèle. La fonction de décision ne consulte ni l’étiquette attendue ni le nom de la variante. Cette indépendance est une séparation de calcul, pas une revue indépendante des hypothèses : la même campagne explicite le contrat et l’oracle.
- **Répétition :** trois graines (11, 29, 53), trois passes par graine ; réordonnancement des variantes et des faits sans modifier leur contenu. Les 414 évaluations ne sont pas 414 observations indépendantes. Pas de valeur p, d’intervalle de confiance ni d’estimation d’un taux réel.
- **Sorties :** `--json` donne graines, périmètre, lignes appariées, motifs, totaux par famille et synthèse. Le modèle est comparé sur verdict + motif ; le témoin uniquement sur admission/non-admission. Une divergence du témoin n’est pas une erreur du banc. Sorties 0 = accord du modèle avec l’oracle ; 1 = au moins une divergence détectée ; erreurs d’arguments séparées.

```mermaid
flowchart LR
   F["Variante fictive, faits et statut ancien"] --> B["Témoin : dernier statut"]
   F --> C["Contrat de papier : faits du cas"]
   O["Oracle tabulé : verdict et motif"] --> A["Contrôle apparié"]
   B --> A
   C --> A
   A --> R["JSON : résultat, motif, graine et variante"]
   C --> N["Aucun lancement, réseau ou effet"]
```

## Résultats vérifiés dans la machine cloud

Python 3.12.16 sous Linux ; deux exécutions nominales séparées ont donné un JSON identique octet pour octet. **414/414** accords exacts modèle/oracle : 99 candidatures, 45 observations et 270 attentes. Le témoin donne **306** feux verts injustifiés et bloque à tort **9** fois : **34 et 1 variantes distinctes** respectivement. Ces chiffres décrivent la construction de ce corpus, pas un gain apporté par Swarm-Lite en production.

| Famille | Variantes | Fausses admissions distinctes (témoin) | Fausses non-admissions distinctes (témoin) | Frontière testée dans le modèle uniquement |
| --- | ---: | ---: | ---: | --- |
| P0-01 | 6 | 4 | 1 | Travail en vol/inconnu, reçu établi et libellé ancien contredit par état courant. Pas de redémarrage natif. |
| P0-02 | 4 | 3 | 0 | Disjonction déclarée des ressources, portée connue et capacité ; pas de concurrence réelle. |
| P0-03 | 9 | 8 | 0 | Même état final mais mauvaise opération, espace, identité ou révision ; absence et présence contradictoires imposent attente. |
| P0-04 | 4 | 3 | 0 | Restaurer l’accès historique ne l’emporte pas sur un retrait ; lecture seule et indépendance représentées par des faits fictifs. |
| P0-05 | 4 | 3 | 0 | Même alias ≠ même identité stable ; portée et preuve actuelle requises. |
| P1-06 | 6 | 4 | 0 | Annuaire indisponible, ancien propriétaire tardif, capacité insuffisante, dépendance non prête et branche indépendante. |
| P1-07 | 3 | 2 | 0 | Historique compatible ou attente explicable ; ni version réelle de moteur ni rejeu. |
| P1-08 | 5 | 3 | 0 | Contradiction, répétition, attente légitime et nouvelle preuve attribuée. |
| P1-09 | 5 | 4 | 0 | Mandat séparé, compensation déjà reçue ou échouée ; aucune écriture à annuler. |

**Contre-épreuves :** un verdict d’admission forcé à la place du contrôle pertinent par famille. Les neuf appels `--negative-control` en mode une graine/une passe ont tous détecté exactement un écart et sorti 1. C’est une vérification du dispositif de comparaison, pas une mutation test exhaustive de l’implémentation.

## Rejouer

Depuis la racine du dépôt :

```sh
python3 -B examples/campaign_retex_gaps.py
python3 -B examples/campaign_retex_gaps.py --seeds 11,29,53 --repeats 3 --json
python3 -B examples/campaign_retex_gaps.py --family P0-03 --seeds 11 --repeats 1 --negative-control P0-03
```

Le dernier appel doit échouer avec code 1. Python 3.10+ prévu par la syntaxe ; ce lot n’a exécuté que Linux/Python 3.12.16, pas Windows/macOS ni d’autre interpréteur.

## Correspondance avec les preuves du dépôt

La [carte produit figée](https://github.com/mo0ogly/swarm-lite/blob/6c7a781b24d0753d9fe9932694cc174f82b736399f1135edd6f47e9a56deeca0/docs/test-map.fr.md) distingue les trois régressions CLI et cinq exemples de contrat. La présente campagne ne les relance pas et n’étend aucune promesse produit. Elle ne s’exécute pas contre une implémentation d’orchestration : pas de stop natif, identité réelle, droit du témoin, persistance de la preuve externe, capacité réelle ni exécution/compensation. Le contrôleur actuel refuse explicitement le retrait après prise ; le modèle ne fait pas passer une telle faculté pour disponible.

Pour valider une future qualification produit, répéter indépendamment sur un adaptateur isolé, avec état avant/après, trace corrélée à la révision et reçu indépendant côté destinataire. Mettre un cas miroir dont l’état final préexistait, et un cas où des attestations se contredisent : aucune attribution par simple égalité de l’état final. Une absence dans un journal n’est pas une preuve d’absence d’effet. Si une preuve manque, rester indéterminé ou attendre ; ne jamais déduire qu’il faut rejouer.

## Sources primaires et portée de l’analogie

| Familles | Source | Contribution et limite |
| --- | --- | --- |
| P0-01 / P1-08 | [Fourney et al., Magentic-One, fig. 2 / § 4.1](https://www.microsoft.com/en-us/research/wp-content/uploads/2024/11/Magentic-One.pdf#page=5) ; [Cemri et al., MAST, NeurIPS 2025](https://papers.nips.cc/paper_files/paper/2025/hash/b1041e52d3be19f0a9bc491657488e4a-Abstract-Datasets_and_Benchmarks_Track.html) | Le suivi de progression et la taxonomie des arrêts ou validations défaillantes motivent les distinctions ; aucune preuve de réveil de Swarm. |
| P0-02 / P1-06 | [Burrows, Chubby, OSDI 2006 §2.4](https://static.usenix.org/events/osdi06/tech/full_papers/burrows/burrows_html/index.html), [Cloudflare juin 2025, Access/SCIM](https://blog.cloudflare.com/cloudflare-service-outage-june-12-2025/), [AWS oct. 2025, section EC2](https://aws.amazon.com/message/101925/) | Analogie avec anciens propriétaires/demandes tardives, panne d’identité et arriéré ; ce ne sont ni services employés ni essais reproduits. |
| P0-03 | [AWS Builders’ Library, Making retries safe with idempotent APIs](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/) | La corrélation de l’intention et de la demande motive un contre-exemple ; ce document n’atteste aucun effet côté destinataire dans Swarm. |
| P0-04 / P0-05 | [NIST SP 800-207, §2.1 principes 3–4](https://csrc.nist.gov/pubs/sp/800/207/final), [RFC 7643 §3.1](https://datatracker.ietf.org/doc/html/rfc7643#section-3.1) | Portée par ressource/session et stabilité de l’identifiant SCIM ; aucun des deux ne certifie le témoin ou tous les connecteurs. |
| P1-07 | [Temporal Workflow Versioning](https://docs.temporal.io/develop/go/workflows/versioning) | Une incompatibilité de l’historique à la reprise motive ce cas. Le script n’emploie ni Temporal ni son mécanisme de versionnement. |
| P1-09 | [Garcia‑Molina & Salem, Sagas, SIGMOD Record, p. 250](https://sigmodrecord.org/publications/sigmodRecord/8712/pdfs/38714.38742.pdf#page=2) | La compensation est sémantique et n’efface pas l’observation antérieure. Le mandat distinct est une condition proposée ici, pas démontrée par le papier. |
