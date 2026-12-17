# Tests, configurations et limites

[English](test-map.en.md) · [Navigateur RETEX](retex-lab.fr.md) · [Traçabilité scientifique](evidence.fr.md) · [Scénarios à qualifier : blocages et identités](retex-gaps.fr.md)

Cette carte sépare les tests locaux reproductibles, un exercice cloud piloté à la main et les observations historiques. Les chiffres comptent des méthodes ou contrôles de démonstration distincts, pas des hôtes indépendants ni des réplications scientifiques.

## Profils et commandes

| Profil | Configuration et effet | Ce qui n’est pas montré |
| --- | --- | --- |
| Lecteur de traces | Python 3.10+, bibliothèque standard ; fichier JSONL local contrôlé ou entrée standard. Pas d’écriture de données ni de réseau. | Pas de confirmation indépendante des déclarations, d’intégrité du système ou de compatibilité des hôtes. |
| Contrôle local | Base SQLite locale neuve ; graphe fictif v1 ; révision, accord et prise en charge explicites ; la clôture consigne un reçu déclaré. | Pas de lancement d’intervenant, d’authentification, d’application des droits hors base ou d’effet exactement une fois. |
| Hooks passifs | Profil facultatif séparé ; gabarits de projet inactifs Codex ou Claude Code. Trace, tâche et révision choisies par configuration de confiance. Mode natif silencieux ; diagnostic via `--replay`. | Pas de validation en client natif, d’ouverture de tour ni de mutation ; tests par sous-processus locaux. |
| Banc de continuité | Profil Linux séparé, volontaire, avec `SWARM_LITE_LAB_DIR` canonique, privé, mode 0700, registre jetable et données fictives. CLI et sous-processus locaux. | Ni isolation forte, ni installation de production, ni login ou redémarrage réel. Submit peut écrire dans le banc ; Stop peut demander un contrôle dans le tour actif seulement. |
| APEX, reprise-mandat, AnchorOps | Méthodes pour le périmètre, la recette, l’autorité et le diagnostic en lecture seule ; pas installées par le clonage. | La présence des fichiers ne prouve ni le chargement ni l’application par un client. |

Depuis la racine du dépôt :

```sh
python -B -m unittest discover -s tests -v
python -B integrations/continuity-lab/run_tests.py
python -B examples/controlled_run.py
python -B examples/compare_interventions.py --json
```

Appliquer les conditions d’isolation du profil. Ne jamais combiner les deux profils de hook dans un projet réel ni fournir de sessions, journaux ou identifiants réels. Les gabarits livrés ne sont pas actifs. Voir [l’adaptateur passif](../integrations/hooks/README.md) et [le banc Linux](../integrations/continuity-lab/README.fr.md).

### Flux

```mermaid
flowchart LR
  A["Entrées fictives"] --> B["Lecteur · lecture seule"]
  A --> C["Contrôle · base locale uniquement"]
  A --> D["Rejeu passif facultatif"]
  A --> E["Banc de continuité Linux séparé"]
  B --> F["État observé ou abstention"]
  C --> G["Autoriser / réserver / remise déclarée"]
  D --> F
  E --> H["Demande dans le même tour seulement"]
```

## Contrôles locaux et comparaisons appariées

Les sept contrôles de démo couvrent l’accord requis, la dépendance requise, le refus de mauvaise révision, une seule prise concurrente admise, la différence prise/clôture, le déblocage de la tâche suivante par reçu et l’état incertain qui empêche relance et succession.

| Fait modifié | Variante refusée | Variante admise |
| --- | --- | --- |
| Accord | Pas d’accord | Révision exacte approuvée |
| Reçu de dépendance | A prise mais sans reçu ; B bloquée | Reçu A consigné ; B prête |
| Prise antérieure incertaine | A indéterminée ; aucun rejeu | A prête sans prise antérieure incertaine |
| Révision demandée | r2 demandée alors que la tâche est r1 | r1 demandée |

Ces essais comparent uniquement les états et décisions locales de prise en charge ; ils ne mesurent ni débit, ni précision, ni effort humain, ni performance de modèle.

## Exercice à deux intervenants cloud, piloté à la main

Documenté le 16 décembre 2026 : deux agents cloud distincts ont reçu manuellement des enveloppes produites par la CLI pour un inventaire fictif. La première demande sur B a été refusée avant le reçu A, et le retour A à la mauvaise révision a été refusé. Après revue et inscription du retour A à la bonne révision par l’opérateur, B est devenue réservable ; les deux références ont été relues dans le registre final. Ce n’est ni un essai en client natif, ni une preuve d’identité cryptographique, ni un essai de réveil ou d’effet métier externe.

```mermaid
sequenceDiagram
participant H as Opérateur humain
participant C as Contrôleur local
participant A as Agent cloud A
participant B as Agent cloud B
H->>C: Demander B avant le reçu A
C-->>H: Refus : dépendance incomplète
H->>A: Transmettre l’enveloppe A manuellement
A-->>H: Remettre une référence
H->>C: Retour à la mauvaise révision
C-->>H: Refus
H->>C: Après revue, consigner le reçu A r1
H->>B: Transmettre l’enveloppe B manuellement
B-->>H: Remettre la référence de revue
H->>C: Consigner le reçu B et relire le registre
```

## Observations historiques, non rejouées

- Cas public : la pause des compilations n’interdisait pas une revue ou modification du code indépendante ; les vérifications répétées n’ont pas identifié cette suite. Une revue a été reçue avant Stop, qui ne peut donc pas l’avoir déclenchée.
- Diagnostics rapportés historiquement : AnchorOps a distingué un rappel consommé d’un démarrage prouvé et n’a pas attribué un résultat déjà reçu à un hook ultérieur. L’appel rapporté de reprise-mandat à AnchorOps durant un tour n’est pas une reprise automatique.
- L’accusé Dot rapporté prouve une remise et une réponse à un message, pas un réveil indépendant. Les anciens bancs synthétiques ne sont pas ajoutés aux chiffres actuels. Le kit ne reproduit ni l’apprentissage des contrôleurs ni les résultats des bancs d’AnchorOpt.

### Cas RETEX expurgés (documentation historique uniquement)

| Cas | Observation documentée | Ce que cela n’établit pas |
| --- | --- | --- |
| R1 : filtre pendant la suspension des compilations | La lecture du code a confirmé que le filtre sélectionnait le cas prévu. | Test non exécuté ; refus non démontré. |
| R2 : remise avant Stop | Le résultat a été reçu en premier. | Stop n’a pas déclenché cette remise. |
| A/B : B prête après le dernier Stop | B est devenue prête après le dernier Stop ; aucun effet observé. | Ni démarrage indépendant ni effet. |
| A/B : quatre Stop simultanés | Une seule demande de revue ; aucun effet observé. | Dédoublonner une demande ne prouve pas l’unicité du travail ni de l’effet. |
| A/B : réponse perdue, reçu déjà présent | Rapprochement à partir du reçu existant sans rejouer. | La réponse perdue n’aurait pas suffi à justifier une relance. |
| A/B : effet incertain | Verdict historique indéterminé. | Ni succès ni échec prouvé. |
| A/B : mandat retiré ou révision périmée | Le contrôle historique ne les a pas considérés valides pour cette tentative. | Rien sur l’autorisation des autres tâches. |
| A/B : décision finale humaine | La décision finale est restée humaine. | Aucune autorisation déduite d’un résultat du pilote. |
| Pilote simulé : A finit, deux tentatives pour B | Une prise en charge, une première action fictive et un reçu. | Ni redémarrage en client réel ni effet externe exactement une fois. |
| Pilote simulé : retrait et incertitude | Pas de rejeu sous mandat retiré ou état incertain. | Aucun essai sur cible réelle. |
| Pilote simulé : reçu existant, réservation incertaine | Pas de rejeu ; reçu et réservation restent distincts. | Pas de preuve indépendante de réservation ou d’effet. |
| AnchorOps : B r7, reçu r6 | B r7 était prête ; le rappel consommé et le reçu r6 n’établissent ni démarrage ni effet r7. Le diagnostic a demandé la première action et le reçu destinataire r7, sans intervention. | Ni démarrage r7, ni effet, ni réveil autonome prouvé. |

Les neuf anciens tests comparatifs forment un ensemble distinct. Les cinq exécutions de recettes précédentes couvrent 58 + 10 + 28 + 5 + 2 = 103 invocations ; ce n’est ni un décompte de scénarios unique ni un total à ajouter à la couverture actuelle. Aucun cas historique ci-dessus n’a été rejoué pour cet addendum.

### Article public : comment lire les figures

La suspension ciblée des compilations et le mandat disent ce qui ne peut pas être exécuté et ce qui reste autorisé. Vérifier les dépendances plutôt que supposer qu’une branche sans lien doit attendre. Séparer **test attendu** et **test réellement sélectionné** ; relire un filtre dans le code n’est pas exécuter le test. Dans l’article, le scénario Rust a seulement été préparé : nominal, refus et retour au nominal sont prévus, pas observés. Pour un analogue sans impact, accepter une fiche catalogue fictive, refuser une fiche à la mauvaise révision, puis accepter la fiche corrigée. Le retour court corrige le filtre ; le retour long améliore la règle de préparation du lot suivant. Au Stop, observer ce qui a déjà eu lieu et ce qui manque ; le reçu du destinataire a sa propre place dans la chronologie. La boucle de base traite une tâche ; le harnais rend visibles les contrôles et la remise, pas un réveil automatique.

Historique r3 : six échecs initiaux ont été conservés, puis 50 contrôles ont été documentés en sept familles, dont huit de continuité ; six fichiers ont été installés et relus. Le diagnostic `pending --next` peut signaler un tour sans Stop, mais ne comporte pas de commande de reprise ; il fallait un rapprochement externe. Une autre série reprise-agents a conservé quatre refus de lecture initiaux et rapporté 42 tests nommés, dont sept de graphe. Le banc avec HOME isolé couvrait Submit, Stop et la répétition silencieuse, pas un redémarrage réel. La configuration commune historique listait aussi SubagentStop ; Claude avait des entrées PreToolUse/PostToolUse ciblées, pas une barrière générique. Ce kit ne livre que deux événements facultatifs en exemple. Ces chiffres décrivent des exécutions historiques distinctes, pas la CI actuelle ; ne pas les additionner aux 9, 103 ni aux suites actuelles ni aux exemples de contrat.

## Commandes de régression RETEX portable

```sh
python -B -m unittest discover -s tests -p test_retex_regressions.py -v
```

L’inventaire portable initial comptait 26 tests. Les six régressions RETEX ajoutées sont nommées ci-dessous : 32 tests portables avant le lot blocages. Les 57 tests du banc Linux, les comparaisons historiques et les invocations de recettes historiques restent séparés.

Chaque régression utilise un registre jetable neuf. Elle vérifie qu’un reçu établi n’est ni rejoué ni remplacé ; qu’une autorisation révoquée avant prise en charge n’est pas réutilisable ; que l’incertitude bloque la branche dépendante mais pas une branche indépendante déjà autorisée ; qu’un reçu amont n’établit ni décision humaine finale ni effet ; que relire une enveloppe ne crée pas de reçu et ne révèle pas le jeton du coordinateur ; qu’une remise hors tâche ou révision est refusée sans mutation avant que le reçu conforme ne clôture la révision testée. Ces essais ne simulent pas le redémarrage d’un client natif.

## Régressions CLI et modèles de contrat du lot blocages

```sh
python -B -m unittest discover -s tests -p 'test_retex_gap_*.py' -v
```

| Fichier | Profil | Cas et portée |
| --- | --- | --- |
| [`test_retex_gap_cli.py`](../tests/test_retex_gap_cli.py) | 3 régressions CLI, SQLite jetable | P0-01 : une nouvelle CLI voit B prête sans la lancer. P0-03 : le contrôleur refuse le retrait local après prise, et refuse clôture tardive/nouvelle prise quand l’état est indéterminé. Aucun retrait d’un droit en vol ni effet externe n’est exercé. |
| [`test_retex_gap_contract.py`](../tests/test_retex_gap_contract.py) | 5 exemples de contrat fictif | P0-01 à P0-05 : candidat après interruption, indépendance de ressources/capacité, identité stable et mandat, attribution de l’effet, droits du témoin après restauration. Les fonctions de politique sont dans le banc de test, pas dans le contrôleur. |

Le 17 décembre 2026, sur Linux cloud avec Python 3.12.16, les 8 méthodes ciblées, la découverte complète, le banc Linux et la démo d’origine ont réussi. La découverte complète en trouve 40 : **35 tests de Swarm-Lite et 5 exemples de modèle**. Le banc Linux optionnel (57) et les comparaisons de démo (7) sont séparés. Aucune de ces exécutions ne prouve redémarrage natif, authentification ou effet métier.

## Inventaire par source

### [`test_cli.py`](../tests/test_cli.py) (13)

- `test_file_validation`
- `test_every_prefix`
- `test_repeated_record`
- `test_competing_branches`
- `test_conflicting_repeat`
- `test_future_or_wrong_stage_parent`
- `test_cross_task_or_revision_parent`
- `test_strict_schema`
- `test_duplicate_keys_and_invalid_utf8`
- `test_limits`
- `test_input_errors_do_not_echo_file_name_or_records`
- `test_directory_refusal`
- `test_filtering_revision`

### [`test_controller.py`](../tests/test_controller.py) (8)

- `test_explicit_approval_dependency_revision_and_receipt`
- `test_revocation_logged_and_refused_after_claim`
- `test_unknown_does_not_retry_or_unlock_dependents`
- `test_concurrent_claim_and_persistence`
- `test_reject_invalid_plans_before_creating_database`
- `test_status_never_creates_and_errors_do_not_echo_secret_argument`
- `test_worker_envelope_and_structured_receipt`
- `test_worker_envelope_rejects_non_reference_manual_receipt`

### [`test_hooks.py`](../tests/test_hooks.py) (5)

- `test_native_silent_for_both_events`
- `test_replay_reports_selected_fixture_only`
- `test_stop_reentry_is_not_observed`
- `test_invalid_or_unrelated_payload_is_safe`
- `test_missing_trace_not_leaked`

### [`test_retex_regressions.py`](../tests/test_retex_regressions.py) (6)

- `test_completed_receipt_is_not_replayed_or_replaced`
- `test_revocation_removes_authority_for_unclaimed_task`
- `test_uncertain_branch_does_not_block_independent_authorized_work`
- `test_prepared_envelope_is_not_dispatch_or_receipt`
- `test_foreign_revision_receipt_does_not_close_claim`
- `test_upstream_receipt_does_not_imply_final_approval_or_effect`

### [`test_criteria.py`](../integrations/continuity-lab/test_criteria.py) (12)

- `test_missing_and_hooks`
- `test_return_requires_receipt`
- `test_no_wait_on_substituted_hold`
- `test_external_only_if_exact`
- `test_loss_or_revision_change`
- `test_malformed_or_foreign`
- `test_missing_successor`
- `test_orphan_candidate`
- `test_idle_turns_without_submit`
- `test_wait_drift_and_new_ready`
- `test_idle_wait_process_and_policy`
- `test_wait_is_not_completion`

### [`test_delegation.py`](../integrations/continuity-lab/test_delegation.py) (6)

- `test_interthread_once`
- `test_child_cannot_spend_parent`
- `test_scope_and_loop`
- `test_parent_context`
- `test_early_handback`
- `test_incomplete_schema_rolls_back`

### [`test_graph.py`](../integrations/continuity-lab/test_graph.py) (7)

- `test_graph_hook`
- `test_budget_uncertainty`
- `test_edge_contract`
- `test_independent_branch`
- `test_return_and_learning`
- `test_impact_and_transitive`
- `test_invalid_budget_and_claim`

### [`test_hook_timing.py`](../integrations/continuity-lab/test_hook_timing.py) (3)

- `test_submit_with_and_without_native_id_then_competing_stop`
- `test_native_entrypoint_ignores_external_opt_in`
- `test_begin_failure_and_rollback_are_distinguished`

### [`test_lab_isolation.py`](../integrations/continuity-lab/test_lab_isolation.py) (4)

- `test_bounded_strict_hook_input_no_mutation`
- `test_invalid_directory_permissions_or_ancestors`
- `test_sidecar_validation`
- `test_cli_bind_rejects_external_dangling_and_linked_files`

### [`test_pending.py`](../integrations/continuity-lab/test_pending.py) (5)

- `test_absence_does_not_create_register`
- `test_recovers_consumed_ready_without_writes`
- `test_corruption_and_incompatible_schema_fail`
- `test_wal_rejected_without_sidecars`
- `test_non_file_and_blank_session_fail`

### [`test_plan_check.py`](../integrations/continuity-lab/test_plan_check.py) (6)

- `test_wait_then_independent_action`
- `test_first_stop_and_submit_private`
- `test_no_decision_and_wrong_scope`
- `test_drift_withdrawal_and_unlisted`
- `test_invalid_inputs_and_recovery`
- `test_handoff_and_replacement`

### [`test_reprise.py`](../integrations/continuity-lab/test_reprise.py) (9)

- `test_build_hold_with_ready_independent_review`
- `test_stop_reports_outstanding_work_without_leaking_evidence`
- `test_duplicate_delivery_and_repeated_stop`
- `test_new_human_instruction_and_delayed_event`
- `test_prompt_supplies_reconciliation_without_a_task`
- `test_native_empty_scope_stop`
- `test_scope_and_loop`
- `test_concurrent_consumers_and_reopen`
- `test_absent_store_and_new_revision`

### [`test_wait_watch.py`](../integrations/continuity-lab/test_wait_watch.py) (5)

- `test_child_reaped`
- `test_hook_and_changed_receipt`
- `test_lost_and_changed`
- `test_replacement_and_loss`
- `test_binding_and_identity`

```mermaid
flowchart LR
  A["Couverture locale observée"] --> B["Swarm-Lite · 35"]
  A --> C["Banc de continuité · 57"]
  A --> F["Contrats fictifs · 5"]
  A --> D["Contrôles de démo · 7"]
  A --> E["Paires appariées · 4"]
```

Sources : [retour d’expérience Swarm](https://swarm-agentic.com/articles/swarm-orchestration-harnais/fr.html), [AnchorOpt v1 §3](https://arxiv.org/html/2612.25069v1) et [matrice recherche–essais](evidence.fr.md).

### CI GitHub

La matrice exécute les tests du cœur et les deux démonstrations sur Ubuntu, macOS et Windows avec Python 3.10 et 3.12. Le laboratoire de continuité tourne seulement sur le runner Linux/Python 3.12 dans la CI ; il a aussi été rejoué localement sous Linux/Python 3.10.22. Sur une PR, le workflow cible le commit de la branche proposé, pas le commit de fusion simulé. Après fusion, le déclencheur sur `main` teste le vrai commit de fusion. Vérifier le [run exact](https://github.com/mo0ogly/swarm-lite/actions) avant de déclarer une plateforme validée.
