# Swarm-Lite

[Français](README.fr.md) · [Website](https://mo0ogly.github.io/swarm-lite/en/)

The trace reader in Swarm-Lite reads a local JSON Lines trace to answer a narrow question: **what has actually been recorded for this task and revision, and where does the record stop?** It keeps acceptance, decision, observed action and claimed confirmation of effect separate. It does not take actions, schedule work, grant permissions, connect to a network, or resume a stopped conversation.

## From Swarm to Swarm-Lite

**Swarm** is the original agent coordination project behind this kit. Its [published field report](https://www.linkedin.com/pulse/jai-confi%25C3%25A9-la-coordination-%25C3%25A0-une-ia-pourquoi-est-ce-encore-pizzi-ftgde/) describes a practical problem: a task can be ready and authorized without having started, and a handoff receipt does not prove that the intended result took effect.

**Swarm-Lite** packages two parts you can run offline: a trace reader and a local SQLite controller for checking dependencies, authorization for an exact revision, and whether a task can be claimed once. The demo runs manually on fictitious data. It does not run Swarm's original harness, start agents, resume stopped threads, or independently verify external effects.

The diagram shows the [continuity lab](integrations/continuity-lab/README.md), a separate and optional module: nothing in it is active after a clone. Its ledger is distinct from the controller's. The trace reader and the controller use no hooks.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart TD
  A["Agent in an active turn"] --> H["Optional hooks<br/>off by default"]
  O["Operator or event source<br/>records a decision"] --> L["Lab SQLite ledger<br/>task, revision, state"]
  L --> H
  H -->|end of turn| S["Stop reminder<br/>within the same turn"]
  S --> A
  H -->|write| G{"Optional write guard<br/>is this output’s task ready?"}
  G -->|Yes| W["Write allowed"]
  G -->|No| N["Write refused"]
  L --> R{"Optional resume trigger<br/>ready, exact revision, never claimed?"}
  R -->|Yes| F["Same stopped thread resumed<br/>once per claim"]
  R -->|No| X["No launch"]
  F --> A
  classDef base fill:#0D3459,color:#FFFFFF,stroke:#9BC0DD,stroke-width:1.5px
  classDef choix fill:#5B3A8C,color:#FFFFFF,stroke:#D6C2F5,stroke-width:1.5px
  classDef bien fill:#1B5E20,color:#FFFFFF,stroke:#A5D6A7,stroke-width:1.5px
  classDef refus fill:#8B1A1A,color:#FFFFFF,stroke:#F2B8B5,stroke-width:1.5px
  classDef attente fill:#7A4100,color:#FFFFFF,stroke:#FFCC80,stroke-width:1.5px
  class O,L,A,S base
  class G,R choix
  class W,F bien
  class N,X refus
  class H attente
```

[Architecture: Swarm and Swarm-Lite](docs/orchestration.en.md) · [12 documented cases](docs/retex-lab.en.md) · [9 scenario families still to qualify](docs/retex-gaps.en.md)

## Run the RETEX campaign

Python 3.10+ and its standard library are enough. From the repository root:

```sh
sh scripts/demo-retex.sh
```

macOS: `./scripts/demo-retex.command`. Windows (PowerShell): `& ".\scripts\demo-retex.ps1"`.

Expect seven synthetic comparisons. The two arms agree in three cases and differ in four. The actual controller makes six refusals without changing the persisted state. Both arms are checked against the expected outcomes. No worker starts, and this is not a benchmark of models or research prototypes.

[RETEX navigator](docs/retex-lab.en.md) · [Campaign manual](docs/retex-campaign.en.md) · [Replicate our model campaigns](campaigns/REPLICATION.md) · [Installation](INSTALL.md) · [Architecture and conference demo](docs/orchestration.en.md)

Go further: [controlled coordination](docs/CONTROLLED-ORCHESTRATION.en.md) · [passive hooks](integrations/hooks/README.md) · [agent](AGENTS.md) and [Claude](CLAUDE.md) instructions.

## Run locally

Use Python 3.10 or later. No package installation, account, API key or third-party dependency is needed. From the repository root:

```sh
python -m swarm_lite validate examples/catalogue.jsonl
python -m swarm_lite summarize examples/catalogue.jsonl --task catalogue --revision 1
python -m unittest discover -s tests -v
```

If your system names the interpreter `python3`, use that instead. The CLI accepts a controlled local regular file or standard input (`-`); run it only against stable, sanitized data.

## Read the result

In the fictitious example, a catalogue update was accepted and decided, and its action was observed. The output has `"state": "action_observed"` and `"effect_confirmed": 0` in the counts. It does **not** show that the catalogue actually changed. Even a recorded `effect_confirmed` is a claim by the source, not independent proof. A missing trace or competing branches produce `unknown`, with a reason; the CLI does not choose the most optimistic branch. Exit code 0 means structurally valid input, not a successful business outcome. Exit code 2 rejects invalid input, with no partial result.

See the [versioned v1 input contract](docs/events-v1.md) and its [English reference](docs/events-v1.en.md). The summary contract distinguishes the observed stage, unknown reason, counts, duplicates and the meaning of the evidence. No installed hooks, agent sessions, signed receipts or external system state are inspected.

## What has been tested

The local CLI and synthetic suite are intended to cover the four evidence levels, invalid input, identical and conflicting duplicates, missing parents, and independent branches without borrowing evidence. A Linux cloud run is not proof of Windows/macOS compatibility. The [GitHub Actions matrix](https://github.com/mo0ogly/swarm-lite/actions) runs CLI tests on Ubuntu, macOS and Windows with Python 3.10 and 3.12. Check the run for your commit; it is not evidence of SDK integration or a real agent conversation. Only one workflow publishes anything: the [website](rules/website.en.md). See [release readiness](docs/release-readiness.md).

## Rights and support

The offline CLI and optional diagnostic adapters use public-safe code and synthetic examples. The native Swarm harness and private registers are not included. The source is available under the [PolyForm Noncommercial License 1.0.0](LICENSE). The license sets out the permitted noncommercial uses. It is not an OSI-approved open-source license. See [contributing](CONTRIBUTING.md), [security reporting](SECURITY.md) and the [changelog](CHANGELOG.md).
