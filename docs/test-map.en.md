# Tests, configurations and limits

[Français](test-map.fr.md) · [RETEX navigator](retex-lab.en.md) · [Research traceability](evidence.en.md) · [Qualification backlog: blockage and identity](retex-gaps.en.md)

This map separates reproducible local tests, a manually mediated cloud exercise, and historical observations. Counts refer to test methods or distinct demo checks, not independent hosts or scientific replications.

## Profiles and commands

| Profile | Configuration and effect | What is not shown |
| --- | --- | --- |
| Offline trace reader | Python 3.10+, standard library; controlled local JSONL file or stdin. No data writes or network. | No independent confirmation of claims, system integrity, or host compatibility. |
| Local control plane | Fresh local SQLite DB; synthetic schema-v1 DAG; explicit revision, approval and claim; completion records a reported receipt. | No worker launch, identity verification, authorization outside this DB, or exactly-once effect. |
| Passive hooks | Optional separate profile; use inactive project templates for Codex or Claude Code. Fixed trace/task/revision supplied by trusted configuration. Native mode silent; `--replay` gives diagnosis. | No native client acceptance proven, no new turn or mutation; tests are local subprocesses. |
| Continuity lab | Separate opt-in Linux profile with private canonical `SWARM_LITE_LAB_DIR`, mode 0700, fresh disposable ledger and synthetic inputs. CLI and local subprocesses only. | Not a sandbox, production install, login or restart test. Submit may update lab state; Stop may request another check only within an active turn. |
| APEX, reprise-mandat, AnchorOps | Playbooks for scope, acceptance evidence, authority and read-only diagnosis; not installed by cloning. | Playbook presence does not prove a client loaded it or enforced the steps. |

From the checkout root:

```sh
python -B -m unittest discover -s tests -v
python -B integrations/continuity-lab/run_tests.py
python -B examples/controlled_run.py
python -B examples/compare_interventions.py --json
```

Use the profile’s setup and isolation requirements. Never combine both hook profiles in a real project or pass actual sessions, logs or credentials. The shipped templates are examples, not enabled hooks. Consult the [passive adapter](../integrations/hooks/README.md) and [Linux lab](../integrations/continuity-lab/README.md).

### Flow

```mermaid
flowchart LR
  A["Synthetic inputs"] --> B["Trace reader · read-only"]
  A --> C["Control plane · local DB only"]
  A --> D["Optional passive replay"]
  A --> E["Separate Linux continuity lab"]
  B --> F["Observe level / abstain"]
  C --> G["Approve / claim / reported handoff"]
  D --> F
  E --> H["Same-turn request only"]
```

## Local checks and paired comparisons

The seven demo checks cover required approval, required dependency, wrong-revision refusal, one successful concurrent claim, claim not being completion, a receipt unlocking the dependent task, and an unknown outcome blocking replay and successors.

| Changed fact | Refused arm | Allowed arm |
| --- | --- | --- |
| Approval | No approval | Exact revision approved |
| Dependency receipt | A claimed but no receipt; B blocked | A receipt recorded; B ready |
| Uncertain prior claim | A marked unknown; no replay | A ready without uncertain prior claim |
| Requested revision | r2 requested while task is r1 | r1 requested |

These paired tests compare local state and claim decisions only; they do not measure throughput, accuracy, human effort, or model performance.

## Manually mediated two-worker exercise

Documented on December 16, 2026: two separate cloud workers received CLI-generated envelopes manually for a fictitious inventory. An initial B claim was refused before A’s receipt, and A’s wrong-revision return was refused. After the operator reviewed and recorded A’s correct-revision return, B could be claimed; both references were read back from the final local ledger. This is not a native client test, proof of cryptographic identity, or a test of wake-up or external business effects.

```mermaid
sequenceDiagram
participant H as Human operator
participant C as Local controller
participant A as Cloud worker A
participant B as Cloud worker B
H->>C: Claim B before A receipt
C-->>H: Refuse: dependency incomplete
H->>A: Manually pass A envelope
A-->>H: Submit result reference
H->>C: Wrong revision return
C-->>H: Refuse
H->>C: After review, record A receipt r1
H->>B: Manually pass B envelope
B-->>H: Submit review reference
H->>C: Record B receipt and inspect
```

## Historical case observations, not reenacted

- Public case: a build pause did not prohibit a separate review or source change; repeated checks did not identify that independent next step. A review arrived before Stop, so Stop was not its trigger.
- Historically reported diagnostics: AnchorOps distinguished a consumed reminder from a confirmed start and did not credit a result already received to a later hook. The reported in-turn call from reprise-mandat to AnchorOps is not automatic resumption.
- The reported explicit Dot acknowledgment shows delivery and a response to a message, not waking independently. Earlier synthetic bench results are not added to current counts. The paper’s learned controllers, held-out benchmark results and datasets were not reproduced.

### Sanitized RETEX capsules (historically documented only)

| Case | What was documented | What it does not establish |
| --- | --- | --- |
| R1: selector while compilation was on hold | Source review matched the intended selector. | Test not run; rejection behavior was not demonstrated. |
| R2: result before Stop | The result was received first. | Stop did not cause that delivery. |
| A/B: ready after last Stop | B became ready after the last Stop; no effect observed. | No independent launch or effect. |
| A/B: four concurrent Stops | One review prompt; no effect observed. | Deduplication of a prompt is not deduplication of work or effect. |
| A/B: lost response, existing receipt | Existing receipt was reconciled without replay. | The missing response alone would not have justified retrying. |
| A/B: uncertain effect | The reported verdict was indeterminate. | Neither success nor failure proved. |
| A/B: mandate revoked or revision stale | The historical check treated authorization or revision as invalid for the attempted step. | No inference about authorization of other tasks. |
| A/B: final human decision | Final decision stayed with the human. | No permission inferred from a pilot output. |
| Mock pilot: A ends, two attempts for B | One claim, one first synthetic action and one receipt. | No actual client restart or external exactly-once effect. |
| Mock pilot: revoked and uncertain | No replay under revoked authority or uncertain state. | No test against a real target. |
| Mock pilot: existing receipt, reservation uncertain | No replay; the receipt and reservation were kept distinct. | No independent proof of reservation or effect. |
| AnchorOps: B r7 versus receipt r6 | B r7 was ready; the consumed reminder and r6 receipt did not establish start/effect for r7. Diagnosis requested the first action and destination receipt for r7, with no change. | No r7 start, effect or autonomous resume proved. |

Nine historical comparison tests are a distinct set. The five earlier recipe runs cover 58 + 10 + 28 + 5 + 2 = 103 invocations; this is not a count of unique scenarios or tests to add to the current coverage. No historical capsule above was reenacted for this addendum.

### Public article: how to read the figures

A scoped hold (compilation) and the mandate determine what cannot run and what remains authorized. Check dependencies instead of assuming that an unrelated branch must wait. Separate the **expected test** from the **test actually selected**; source review of a selector is not a test execution. In the article the Rust test sequence was prepared only: nominal, refusal and return to nominal were planned, not observed. For a safe analogy, accept a fictitious catalogue card, reject a card with the wrong revision, then accept the corrected card. A short in-turn return and a longer handoff are separate paths. At Stop, observe what was already done and what is missing; a receiver’s receipt has its own place on the timeline. The baseline loop executes a task; the harness adds visible checkpoints and a handoff, not an automatic wake-up.

Historical r3: six initial failures were retained, followed by 50 checks in seven groups, including eight continuity checks; six files were installed and read back. The `pending --next` diagnostic can expose a turn without Stop, but has no resume command; external reconciliation was required. A separate reprise-agent series retained four initial read refusals and reported 42 named tests, including seven graph tests. The isolated HOME exercise covered Submit, Stop and a silent repeat, not a real restart. The historic shared configuration also listed SubagentStop; Claude had additional scoped PreToolUse/PostToolUse entries, not a generic barrier. This kit ships only two opt-in event examples. These counts describe different historical runs, not current CI, and must not be added to 9, 103 or the current suites or the contract examples.

## Portable RETEX regression commands

```sh
python -B -m unittest discover -s tests -p test_retex_regressions.py -v
```

The original portable inventory had 26 tests. Six added RETEX regressions are named below, for 32 portable tests before the blockage batch. The 57-test Linux lab, historical comparisons and historical recipe invocations are separate.

Each regression uses a fresh disposable ledger. It checks that an established receipt is neither replayed nor replaced; a revoked authorization cannot be reused before claim; uncertainty blocks a dependent branch but not an independently authorized one; an upstream receipt does not prove a final human decision or external effect; rereading an envelope creates no receipt and exposes no coordinator token; and a mismatched task or revision is refused without mutation before the matching receipt closes the tested revision. The tests do not simulate restarting a native client.

## CLI regressions and contract examples for blockage scenarios

```sh
python -B -m unittest discover -s tests -p 'test_retex_gap_*.py' -v
```

| File | Profile | Cases and scope |
| --- | --- | --- |
| [`test_retex_gap_cli.py`](../tests/test_retex_gap_cli.py) | 3 CLI regressions, disposable SQLite | P0-01: a fresh CLI sees B ready without launching it. P0-03: the controller refuses local revocation after claim, and refuses late completion or a new claim once the outcome is undetermined. No in-flight revocation or external effect is exercised. |
| [`test_retex_gap_contract.py`](../tests/test_retex_gap_contract.py) | 5 fictitious contract examples | P0-01 through P0-05: candidate after interruption, resource/capacity independence, stable identity and mandate, effect attribution, and witness privileges after restore. The policy functions belong to the fixture, not the controller. |

On December 17, 2026, all 8 focused methods, full discovery, the Linux lab and the original demo passed on cloud Linux with Python 3.12.16. Full discovery finds 40: **35 Swarm-Lite tests and 5 model examples**. The optional Linux lab (57) and demo comparisons (7) are separate. None of these runs proves native restart, authentication or business effect.

## Inventory by source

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
  A["Observed local coverage"] --> B["Swarm-Lite · 35"]
  A --> C["Continuity lab · 57"]
  A --> F["Fictitious contracts · 5"]
  A --> D["Demo checks · 7"]
  A --> E["Matched pairs · 4"]
```

Sources: [Swarm case report](https://swarm-agentic.com/articles/swarm-orchestration-harnais/en.html), [AnchorOpt v1 §3](https://arxiv.org/html/2612.25069v1), and the [research-to-test matrix](evidence.en.md).

### GitHub CI

The matrix runs the core tests and two examples on Ubuntu, macOS and Windows with Python 3.10 and 3.12. CI runs the continuity lab only on Linux/Python 3.12; it was also replayed locally on Linux/Python 3.10.22. Pull requests test the proposed head commit, not the simulated merge commit. After merging, the `main` trigger tests the actual merge commit. Check the [exact run](https://github.com/mo0ogly/swarm-lite/actions) before claiming platform validation.
