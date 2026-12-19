# Campagne HIST-01 : que prouve vraiment le journal quand un agent s’arrête ?

[Retour aux 21 cas](README.fr.md) · [English overview](README.md)

**Question.** Quand une tâche devient prête, est-il correct de la relancer, d’attendre ou de demander une preuve ? La campagne reprend les douze cas historiques sous forme de contrôles ciblés hors ligne. Elle ne reconstitue pas les journaux historiques, le client, le modèle ou le moteur d’origine. Elle ne réitère pas les gestes potentiellement effectués dans un service.

**Version.** Base du produit : [Swarm-Lite, commit `6c7a781b`](https://github.com/mo0ogly/swarm-lite/commit/6c7a781b24d0753d9fe9932694cc174f82b736399f1135edd6f47e9a56deeca0). Le runner et le rapport sont ajoutés à cette base. La [sortie JSON](historical-retex.json) contient les empreintes des fichiers exécutés, les commandes de tests par sélection et les décisions observées. Les logiciels sont cités à leur version exacte, selon le principe de spécificité de [Smith et al.](https://doi.org/10.7717/peerj-cs.86).

## Protocole reproductible

Depuis la racine du dépôt contenant ces fichiers :

```sh
python3 -B examples/campaign_retex_historical.py --repeats 3 --seed 1721 --require-linux-lab > historical-run.json
```

Sous Linux, le banc optionnel utilise un système de fichiers de travail distinct de la racine, `/dev/shm` par défaut. Sans ce profil, omettre `--require-linux-lab` : H02 et D01 seront signalés **non exécutés**, pas réussis. Le pilote de campagne est vérifié sous Linux avec Python 3.12.16 ; les autres systèmes ne sont pas qualifiés pour cette commande. La campagne ouvre des bases jetables, aucun client natif ni compte et aucun réseau. Les cas changent d’ordre avec la graine mais les entrées ne changent pas : trois passages d’un même banc ne sont pas trois systèmes ou études indépendantes. Les tests de concurrence engagent plusieurs demandes locales ; le gagnant éventuel n’a pas d’identité métier. Retour 1 si un contrôle exercé échoue, si le comparatif sort de ses valeurs attendues, ou si le profil Linux requis manque.

Le test de non-régression utilise les assertions repérées par les sélecteurs dans la sortie. Le **comparatif produit** exécute en plus le scénario public `examples/retex_campaign.py` : les deux bras traitent la même tâche et le même indice initial ; le bras sans registre ne lit qu’une étiquette « prête », le bras Swarm-Lite relit mandat/révision/état dans SQLite. Le bras témoin ne réserve rien : sa sortie indique ce qu’il **aurait** fait. L’oracle spécifie les décisions attendues par scénario. Cette comparaison montre l’intérêt d’une vérification précise contre ce témoin volontairement faible, pas une supériorité sur tous les moteurs. Ne pas additionner ces sept tests de comparaison aux douze cas historiques, aux régressions du dépôt ou aux campagnes précédentes.

```mermaid
flowchart LR
  A["Coordinateur fictif : mandat, révision, dépendances"] --> C["Contrôleur Python : relit SQLite"]
  T["Étiquette prête conservée"] --> C
  T --> B["Témoin : croit l’étiquette seule"]
  C --> D["Prise locale ou refus motivé (pas de départ)"]
  B --> E["Prise hypothétique ou attente"]
  D --> O["Comparer à l’oracle ; conserver les divergences"]
  E --> O
  H["Événement Stop synthétique"] --> L["Profil Linux séparé : reprise.py demande une revue au plus une fois"]
  F["Traces de reçu et de Stop"] --> M["Modèle de chronologie, pas AnchorOps exécuté"]
  L --> O
  M --> O
```

La **skill principale** (`reprise-mandat`) décrit ce que le coordinateur doit examiner (mandat, dépendances, reçu à la bonne révision). Une **skill de debug** telle qu’AnchorOps explique une anomalie en lecture seule. Elles ne s’exécutent pas dans cette campagne. Le **hook** est le point d’appel lors d’un événement ; ici H02 et D01 passent par le banc expérimental, et non par l’adaptateur passif facultatif ou un véritable client Codex/Claude. Le **script** applique et enregistre le contrôle local ; la **règle** sous-jacente peut être décrite par la décision ou l’oracle. Aucun résultat n’est attribué à un modèle de langage, faute d’en exécuter un.

## Relecture des douze cas

| Cas et situation fictive | Contre-épreuve et observation attendue | Ce que le résultat ne permet pas de dire |
| --- | --- | --- |
| [H01](../retex-hooks.fr.md#case-h01) · La relecture B devient prête après remise d’A, sans nouvelle sollicitation. | CLI fraîche : le statut « prête » ne change ni état ni registre ; une prise explicite marche, la suivante est refusée sans mutation. | Proxy du contraste prêt/démarré : pas de vrai Stop ni de réveil. |
| [H02](../retex-hooks.fr.md#case-h02) · Plusieurs notifications Stop identiques arrivent ensemble. | Dans chacun des deux profils de la fixture (avec/sans identifiant de tour), huit appels connus donnent une demande de revue et sept sorties vides. Un collecteur sans dédoublonnage compterait les huit arrivées ; ce n’est pas un nombre d’actions. | Linux seulement ; ne prouve ni travail unique ni effet extérieur. Ne prétend pas refaire les quatre callbacks historiques. |
| [H03](../retex-hooks.fr.md#case-h03) · Une réponse est perdue, mais le reçu existant est conservé. | Prise, clôture redondante et tentative de remplacement du reçu sont refusées ; état et référence restent stables. | Pas de panne de réseau ou de rapprochement avec un destinataire réel. |
| [H04](../retex-hooks.fr.md#case-h04) · L’effet a peut-être eu lieu et le reçu manque. | A devient indéterminée ; nouvelle prise, clôture tardive et prise du dépendant B sont refusées et ne changent pas l’état. Le contrôle observe aussi B bloquée. | Ne démontre pas qu’un effet externe a ou n’a pas eu lieu ; ne force pas l’état inconnu à « échec ». |
| [H05](../retex-hooks.fr.md#case-h05) · Le mandat a été retiré ou la demande ne correspond plus à la bonne révision. | Prise d’une tâche révoquée refusée ; le scénario de révision distingue prérequis, accord explicite et clôture de révision exacte. | Le retrait avant prise ne prouve pas une révocation pendant une action réelle. |
| [H06](../retex-hooks.fr.md#case-h06) · Une revue est livrée, mais reste à approuver. | Après deux reçus, la tâche finale et son reçu sont toujours en attente ; seule une approbation explicite rend la dernière tâche prête, sans la clôturer. | Pas de signature humaine authentifiée, de publication ni de validation d’effet externe. |
| [P01](../retex-pilot.fr.md#case-p01) · Plusieurs candidats veulent reprendre le même travail. | Sur huit prises concurrentes, une seule réussit ; une réinitialisation ne gomme pas l’état. | Une prise exclusive n’est pas un premier geste du travailleur. |
| [P02](../retex-pilot.fr.md#case-p02) · Travail annulé ou état antérieur incertain. | Retrait avant prise et incertitude bloquent chacun la prise ; la tâche indépendante autorisée peut se terminer. Le retrait après prise est explicitement refusé. | Mécanismes séparés, pas de test d’autorisation en vol ni d’indépendance d’une ressource physique. |
| [P03](../retex-pilot.fr.md#case-p03) · Un reçu existe, mais on ignore qui a pris le travail. | Contrôles adjacents : une enveloppe ne livre rien, la réception locale structurée exige le jeton/la tâche/la révision, et un doublon est rejeté. | Le reçu sans attribution de prise **n’est pas rapproché** par le produit. C’est une lacune, pas un cas résolu par ces tests. |
| [D01](../retex-analysis.fr.md#case-d01) · La compilation est suspendue ; la revue indépendante peut-elle continuer ? | Banc Linux : suspendre l’une ne bloque pas la revue indépendante admissible ; pas de verdict d’exécution d’un test de compilation. | Ne rejoue pas le filtre Rust historique. La sélection statique de la bonne version n’est pas l’exécution du test. |
| [D02](../retex-analysis.fr.md#case-d02) · Le destinataire a reçu la fiche avant Stop. | Cinq contre-exemples de chronologie : même révision et ordre commun excluent ce Stop si reçu antérieur ; ordre inverse ne suffit pas à prouver la cause ; révision différente, ordre non comparable ou ordre égal empêchent de conclure. Le témoin de proximité accuse Stop dans les cinq cas. | Seulement un modèle explicite d’analyse des traces. Aucune exécution d’AnchorOps, attribution au véritable auteur, ou probabilité de causalité. |
| [D03](../retex-analysis.fr.md#case-d03) · Un rappel est consommé pour r7, le seul reçu concerne r6. | Contrôles adjacents : refus sans mutation d’un reçu à la mauvaise révision et synthèse JSONL à la révision exacte. | Le consommateur de rappel et la chaîne première action r7/effet ne sont pas rejoués. |

Chaque entrée est une **contribution à l’examen du cas**, pas une preuve de correction complète. Les tests exacts invoqués apparaissent dans le JSON. Les régressions P03, D01 et D03 sont des contrôles adjacents ; D02 est un modèle, H01 un contrôle de disponibilité sans déclencheur natif. H02 sépare la demande de revue de l’action, conformément à la distinction entre intervention et contrôle décrit dans [AnchorOpt, fig. 1 et §3](https://arxiv.org/abs/2612.25069v1). L’ordre du cas D02 s’interprète avec la relation causale de [Lamport](https://doi.org/10.1145/359545.359563) : un ordre vérifié peut réfuter une attribution rétroactive, mais le seul voisinage ne prouve pas la cause.

## Résultat et suites

Les **trois passages** donnent les mêmes verdicts ; consulter le JSON pour les observations. Dans chacun des passages, le comparatif du registre donne **une prise et six refus**. Le témoin « étiquette prête » aurait admis quatre des six demandes refusées (mauvaise révision, mandat retiré, tentative antérieure indéterminée, reçu déjà enregistré). Les trois autres décisions concordent ; la comparaison n’a pas déclenché de véritable action. Pour D02 seul, le modèle respecte les cinq oracles, dont trois cas où l’ordre n’est pas établi ; le témoin naïf invente une cause cinq fois. Ces cinq résultats sont un exercice de logique des preuves, pas une estimation du taux d’erreur réel d’un modèle ou d’un agent.

**Journal d’anomalie du banc.** Au premier passage complet, le collecteur classait D01 en échec dans les trois répétitions, malgré `Ran 1 test`, `OK` et un code de retour 0 du test de D01. La sortie détaillée de ce cas était sur deux lignes à cause du texte de documentation du test et ne correspondait pas au motif du collecteur. Le collecteur vérifie désormais trois conditions indépendantes de cette mise en page : code de sortie nul, cardinalité attendue et verdict exactement `OK` (sans test ignoré). Le test de D01, sa fixture et son résultat attendu n’ont pas changé. Cet incident du banc ne révèle aucune régression d’orchestration ni nouvelle fonctionnalité.

Les tests ne montrent **ni reprise native après arrêt, ni effet métier, ni droits d’un compte réel, ni attribution à un produit ou modèle d’IA, ni répétabilité inter-équipes**. Pour aller plus loin il faudrait mesurer séparément l’événement, la première action à la bonne révision et la réception indépendante, tester le rapprochement des reçus non attribués, et contrôler le comportement d’un client isolé sur données factices. Un client simulé ne suffit pas à certifier le client réel.
