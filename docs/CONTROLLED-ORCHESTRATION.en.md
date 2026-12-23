# Controlled orchestration without automatic dispatch

[Français](CONTROLLED-ORCHESTRATION.fr.md)

Controlled orchestration is not merely reading an agent’s explanations. It records prerequisites, requires an explicit approval for the exact task revision, lets one operator or worker claim the task, and records a reported handoff against the active claim. The control plane coordinates these decisions. It does not choose a model, call an API, launch a worker, or restart a conversation. In the demo, the presenter performs the work by hand, using only fake data.

## Start with two tasks

Use a fictitious catalogue: **A**, prepare one short candidate description; **B**, review the description against a simple rubric and hand the verdict back. B depends on delivery of A. Approval for A does not transfer to B. An approved B still waits if A is not delivered; a delivered A does not authorize B.

| Stage | What the control plane can report | What it cannot infer |
|---|---|---|
| Blocked | Which prerequisite or approval is missing | Who should approve or whether to bypass the prerequisite |
| Authorized and ready | The dependency and exact-revision approval requirements are met | That work started |
| Claimed | One claimant owns this revision locally; another claim must not create another winner | That the claimant is executing, or that an external action occurred exactly once |
| Result observed separately | The presenter or an independent source can show the artifact | This state is not a separate command or transition in the controller |
| Delivered | The claimant supplied a receipt when completing the revision | That the real-world effect occurred or that a third party independently authenticated the receipt |

An approval binds only the task and revision it covers; do not reuse it for revised work. An unresolved claim stays visible. Reconcile *what actually happened* before abandoning work or retrying an uncertain effect. Do not equate any successful return from the CLI with external execution.

## Two explicit boundaries instead of a blind retry

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart LR
  P["Versioned plan"] --> D{"Dependency receipts present?"}
  D -->|No| W["Blocked: name the missing receipts"]
  D -->|Yes| R{"Approval active?"}
  R -->|No| H["Wait for authorization"]
  R -->|Yes| C["Exclusive SQLite claim"]
  C --> T["Token-free envelope"]
  T --> X["Operator selects the worker"]
  X --> Q{"Artifact and return check out?"}
  Q -->|Yes| A["Accept exact task and revision"]
  Q -->|No| U["Unknown: do not replay"]
  A --> N["Recheck downstream dependencies"]
  classDef base fill:#0D3459,color:#FFFFFF,stroke:#9BC0DD,stroke-width:1.5px
  classDef choix fill:#5B3A8C,color:#FFFFFF,stroke:#D6C2F5,stroke-width:1.5px
  classDef bien fill:#1B5E20,color:#FFFFFF,stroke:#A5D6A7,stroke-width:1.5px
  classDef attente fill:#7A4100,color:#FFFFFF,stroke:#FFCC80,stroke-width:1.5px
  class P,C,T,X,N base
  class D,R,Q choix
  class A bien
  class W,H,U attente
```

The controller prevents a duplicate **claim in its ledger**. That does not let it infer that an action started or that an effect occurred.

## Six-minute conference walkthrough

1. **0:00–0:45 — Dependency and authority.** Show A → B. Inspect B before the demo starts. Ask: “If I approve B now, can it start?” Demonstrate that it still waits for A.
2. **0:45–2:00 — Deliver A.** Approve and claim A for the exact revision. As the presenter, write a synthetic description by hand. Show the artifact separately while B is still waiting. Complete A with the synthetic receipt, then inspect B again.
3. **2:00–3:30 — Claim B once.** Claim the ready revision of B from one operator, then try the same revision from a second process. The second attempt must not create another claimant. Neither claim launches a model or writes to a business system.
4. **3:30–4:45 — Result and receipt are different.** Review the fictitious description by hand. Show the observed result separately from the reported handoff. Complete B with a synthetic receipt for the same revision. Ask what additional observation would establish that a real target actually changed.
5. **4:45–6:00 — Failure and fallback.** If the record is incomplete or contradictory, stop and say what is missing. Compare lifecycle state with the [offline trace analyzer](agent-contract.en.md): observed action is not independent proof, a host acknowledgment is not automatic resumption, and a hook cannot be credited with an event that preceded it. If the demo cannot run, use the same timeline on paper; label it illustrative, not a passed runtime test.

## Portability and scope

The contract is provider-agnostic: operators can demonstrate it without a model, cloud account or installed host hook. Porting a host’s signals requires an explicit adapter and separate tests. A follow-up lab may examine external, opt-in hooks for richer observations; that is not part of this demo. Neither the local record nor this guide certifies process isolation, identity, authorization enforcement on another system, or automatic recovery.

## Commands

From the repository root, run the self-checking offline demo. It uses a temporary database and synthetic values:

```sh
python -B examples/controlled_run.py
```

For a manual walkthrough, start from the [shipped plan](../examples/controlled.plan.json) or save this minimal plan as `demo-plan.json` in a controlled local directory. Replace `demo.sqlite3` below with the path to a fresh local demo database.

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

Use the tokens from the successful claim JSON in place of `TOKEN_A` and `TOKEN_B`. The first claim of B is refused because A is pending; the last claim of B is refused because B is already claimed. Refusals exit 2. Run the demonstration one line at a time; the intentional refusals would interrupt a script set to exit on errors. The `--by` label is not authenticated. `complete` records a receipt supplied by the token holder, not evidence that an external recipient or system did anything. Keep real claim tokens out of logs.

Alternate actions (separate scenarios, not part of the successful path above): revoke before claiming; report an unclear outcome instead of marking completion.

```sh
python -m swarm_lite.controller --db demo.sqlite3 revoke a --revision 1 --by demo-human
python -m swarm_lite.controller --db demo.sqlite3 unknown a --revision 1 --token TOKEN_A --reason "no-independent-observation"
```

An `unknown` task stays closed until someone observes the destination. Then record the observation; `--evidence` is an opaque reference, stored in the approval log and not verified:

```sh
python -m swarm_lite.controller --db demo.sqlite3 reconcile a --revision 1 --outcome no_effect --evidence OBS-1 --by demo-human
```

`no_effect` makes the approved task claimable again; the old claim token stays dead. `effect` completes it with that reference and unlocks its dependents. If the observation is ambiguous, leave the task `unknown`. Make sure that the first worker has stopped: the ledger cannot recall a late external effect.

The optional native continuity lab is separate at `integrations/continuity-lab`; it is not installed or called by these commands.


## Connect a real worker without sharing the ledger

After a valid claim, generate the worker envelope below. It contains the objective, expected delivery and upstream receipt references, but **no token**. Send it deliberately to an already authorized worker through the intended channel. Ask for the artifact separately and for the exact JSON response.

```sh
python -m swarm_lite.controller --db demo.sqlite3 prepare a --revision 1 --token TOKEN_A
python -m swarm_lite.controller --db demo.sqlite3 accept a --revision 1 --token TOKEN_A --result result-a.json
```

`result-a.json`:

```json
{"schema":1,"task":"a","revision":1,"deliverable":"fixture-a-received"}
```

Review the deliverable outside the ledger before `accept`. The reference is opaque; the CLI does not open it. Keep the token and database with the coordinator; argv and database storage assume a trusted local machine and operators. Do not give the worker private project state or the claim token. If the return is absent or uncertain, read `status` and use `unknown` when you cannot establish what happened; do not retry by default.

Run `python -B examples/compare_interventions.py` to vary one fact at a time in a synthetic plan. This is a local decision test, not a scientific replication. See the [source-to-evidence matrix](evidence.en.md).
