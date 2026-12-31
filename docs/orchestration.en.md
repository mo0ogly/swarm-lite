# A ready task has not necessarily run
**Swarm-Lite · Architecture and demonstration · Draft for January 2027**

The problem I was trying to solve: when an already authorized task becomes ready, it should start once, or I should be able to explain why it is waiting. The AnchorOpt approach helped me analyze anomalies. It did not give me a production scheduler. Swarm-Lite provides two bounded components: a trace reader and a local coordination controller. Neither one launches an agent on its own.

[Français](orchestration.fr.md) · [Installation](../INSTALL.md) · [LinkedIn article](https://www.linkedin.com/pulse/jai-confi%25C3%25A9-la-coordination-%25C3%25A0-une-ia-pourquoi-est-ce-encore-pizzi-ftgde/)

## From workflow to orchestration

A workflow describes how one task moves forward: start with an objective, read the inputs, produce a result, and check it. Orchestration adds questions across tasks and agents: which dependencies have been met? Who may act, within what scope, and until when? Who receives the result? What evidence justifies moving on? Tool selection can already orchestrate calls; here, orchestration means coordinating work and responsibilities.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart LR
  subgraph W["Workflow · within one task"]
    A["Objective"] --> B["Steps"] --> C["Checked result"]
  end
  subgraph O["Orchestration · across tasks"]
    D["Dependencies and mandate"] --> E["Who can take over?"] --> F["Handoff and evidence"] --> G["Proceed, wait, or escalate"]
  end
  C -.->|result to hand over| F
  classDef base fill:#0D3459,color:#FFFFFF,stroke:#9BC0DD,stroke-width:1.5px
  classDef choix fill:#5B3A8C,color:#FFFFFF,stroke:#D6C2F5,stroke-width:1.5px
  classDef bien fill:#1B5E20,color:#FFFFFF,stroke:#A5D6A7,stroke-width:1.5px
  class A,B,D,F,G base
  class E choix
  class C bien
```

## What the Swarm case exposed

In the article, a build was paused, but source review and test preparation could continue. Five status checks did not advance the fix. The human nudge provided neither new permission nor technical information. The key distinction was a true prerequisite versus waiting by habit.

The review separated **the expected test** from **the test the command selected** at the same revision. Reading the source showed that the original command targeted a different case. Correct preparation is not execution: later, check the original case, rejection of the changed case, and recovery with the original inputs to rule out unconditional rejection. The immediate fix changes the filter; the retrospective changes the evidence required in the next batch. Measure human follow-up time separately from harness maintenance time; one case does not establish a general saving.

## Two different things: the Swarm harness and Swarm-Lite

The [Swarm case study](https://swarm-agentic.com/articles/swarm-orchestration-harnais/en.html) describes a harness around an active turn: the client signals `Stop`, a Python program reads an SQLite ledger, and the coordinator reconciles tasks, revisions and received results. A skill is a guide an agent can consult. The `reprise-mandat` orchestration skill can consult `AnchorOps` when the trace is insufficient to explain an incident. AnchorOps provides read-only diagnosis. A mandate describes who may do what, where, and when: readiness and capability are not authorization.

In [AnchorOpt, §3.1 and Fig. 1](https://arxiv.org/html/2612.25069v1), an anchor specifies the place of intervention together with a signal, policy and operator. A **hook** is a way to invoke code at an event; **the hook and its handler** can together serve an anchor-like role. The words are not synonyms: a hook alone does not establish that the signal is relevant or that the policy is effective. The authors experiment with optimizing controls around existing loops. AnchorOps is the name of our diagnostic method, not the authors’ optimizer.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart LR
  subgraph S["Swarm · case-study context"]
    A["Active turn / Stop event"] --> B["Python check / ledger"]
    B --> C["Coordinator · assignment review"]
    C -.->|ambiguous trace| D["AnchorOps · diagnosis"]
  end
  subgraph L["Swarm-Lite · standalone demo"]
    E["Synthetic JSONL file"] --> F["Offline validation and summary"]
    F --> G["What is recorded / what is missing"]
  end
  classDef base fill:#0D3459,color:#FFFFFF,stroke:#9BC0DD,stroke-width:1.5px
  classDef attente fill:#7A4100,color:#FFFFFF,stroke:#FFCC80,stroke-width:1.5px
  class A,B,C,E,F,G base
  class D attente
```

Take a messaging example: if Swarm acknowledges a Dot message, that receipt shows the message reached the recipient and got a response. It does not show that a turn wakes without a prompt, that a ready task starts exactly once, or that it has an external effect. In the public case study, a review result arrived before `Stop`; that hook could not have caused the review. A hook that is not invoked after a thread closes cannot wake that thread by itself.

## An evidence ladder, not a confidence score

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart LR
  A["Event accepted"] --> B["Decision recorded"] --> C["Action observed"] --> D["Effect reported as confirmed"]
  C -.->|not enough| E["Independently verified external effect"]
  D -.->|also not enough| E
  classDef base fill:#0D3459,color:#FFFFFF,stroke:#9BC0DD,stroke-width:1.5px
  classDef attente fill:#7A4100,color:#FFFFFF,stroke:#FFCC80,stroke-width:1.5px
  class A,B,C,D base
  class E attente
```

The first four boxes are structured claims, not authenticity attestations. Parent IDs tie steps to the same task and revision. If the selected trace is missing or branches, the summary returns `unknown` rather than choosing an answer. It authenticates nobody, does not query any host or target, does not verify signatures, and makes no authorization decisions.

## Demo (6 minutes, no account or LLM)

This standalone walkthrough can be used in a talk or workshop. It assumes neither a confirmed presentation slot nor access to an operational Swarm environment.

1. **0:00–1:00.** Ask: “The output says an action was observed. Did the catalogue change?” Use the synthetic file only.
2. **1:00–2:30.** Run commands one and two. Show three unique events, then `state: action_observed` and `effect_confirmed: 0`. The structure is valid; the effect is not established.
3. **2:30–3:30.** Run the third command. A different revision gives `unknown` for `no_events`. Absence of evidence is neither failure nor success.
4. **3:30–5:00.** Sketch two competing branches of the same revision. Ask if evidence from one can fill the gap in the other. It cannot: multiple branches produce `unknown` for `multiple_branches`. An actual effect check would independently consult the authorized source of truth.
5. **5:00–6:00.** Return to the Dot receipt: what is missing to show that work resumed without human intervention? A resume event tied to the first useful action and the result for the same task, with any manual trigger identified separately.

```sh
python -m swarm_lite validate examples/catalogue.jsonl
python -m swarm_lite summarize examples/catalogue.jsonl --task catalogue --revision 1
python -m swarm_lite summarize examples/catalogue.jsonl --task catalogue --revision 2
```

**Takeaway.** Swarm-Lite is neither the Swarm harness nor an autonomous agent. The local demo checks interpretation of synthetic traces, not a real host integration or a stopped conversation restarting. The useful next step is to say exactly what evidence is missing.

## From diagnosis to controlled orchestration

See the [controlled orchestration guide](CONTROLLED-ORCHESTRATION.en.md) for a separate, manually operated control plane. The offline trace analyzer remains read-only. The control plane records dependencies, exact-revision approval, exclusive claim, result and receipt; it does not dispatch work. The guide includes a synthetic conference walkthrough.
