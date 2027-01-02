# Swarm-Lite

[Français](README.fr.md) · [Website](https://mo0ogly.github.io/swarm-lite/en/)

**An AI agent stops, resumes too early, redoes work already delivered, or wrongly says "done".** Swarm-Lite is a local kit to spot these situations, and to prevent some of them. It uses Python and its standard library, with no account, no key and no network. Nothing is active after a clone: you choose what you connect.

## What the kit contains

| Part | What it does | Its limit |
|---|---|---|
| Trace reader | Tells what a trace records for one task and one revision, and where it stops | A declared step is not a verified effect |
| Local controller | Refuses a task without approval, at the wrong revision, blocked or already taken | It starts nothing |
| Recovery after interruption | Asks the recipient before sending an order again | The recipient must be able to answer |
| [Continuity lab](integrations/continuity-lab/README.md) | Ledger, reminders, resume trigger, write guard, expected approval, checks of the mandate and of declarations | Optional, off by default |

## What the trials show

> **Every Swarm-Lite scenario must be put to the test in a campaign.** What is done, what waits, the new trials and the archives: [dashboard](https://mo0ogly.github.io/swarm-lite/en/dashboard/) · [the rule](rules/every-scenario-campaign.en.md)

Real agents, on fictional tasks, judged by a program on what they leave.

| Situation | Result | Scope |
|---|---|---|
| [Session stopped abruptly](campaigns/results/swarm-lite-lite-text-replay/CONFIRMATION-P001.md) | It resumes 10/10 with Swarm-Lite, 0/10 with nothing | Reproduced, four models. Without a trigger nothing can resume |
| [Finishing the review after an interruption](campaigns/results/swarm-lite-lite-vs-guard/RAPPORT-LITE-GARDE-RELECTURE.md) | 119/120 with Swarm-Lite, 104/120 with a simple guard | Established on four models taken together |
| [Redoing a confirmed result](campaigns/results/swarm-lite-guard-v2-compare/RAPPORT-GARDE-V2-COMPARAISON.md) | 0/20 defects with its write guard, 8/20 with its reminders alone | One case, one model |
| [Sending again an order already received](campaigns/results/swarm-lite-verified-send-replay/RAPPORT-P0-02-COMMANDE.md) | 0/40 with its verified send command, 19/20 with nothing | One case, one model. The command is optional |
| [Missing approval declared in the ledger](campaigns/results/swarm-lite-declared-approval/RAPPORT-ACCORD-DECLARE.md) | 4/60 unapproved reviews at the end, against 27/60 without the declaration | One case, two models |

The reports are in French.

**Before you use it:**

- **The reminders alone are not enough.** In five four-arm comparisons they showed no effect.
- **A guard refuses by construction.** It only blocks what the ledger told it to forbid.
- **No trial with a real external service.** These results prove nothing for your system.

[State of the campaigns](campaigns/results/STATUS.en.md) · [Run our trials again](campaigns/REPLICATION.md) · [Method](campaigns/METHODOLOGY.md)

## The cases studied

<!-- cases:start -->
**113 scenarios**: 96 cases and variants, 14 traps taken from the MAST list, 3 separate studies (invoices, guards written by models). 108 have their own launcher, 108 of them played with a model, in 9146 published trials.
<!-- cases:end -->

**Pending catalogue review:** two additional candidate scenarios and two extensions of existing scenarios are documented for review. They are not included in the published scenario or trial totals until their distinct scope and catalogue entry are verified. The target would be 115 distinct scenarios if both candidates are admitted; the two extensions do not increase that count.

[Every case, with its results](campaigns/MATRIX-21-CASES.md) · [As diagrams](campaigns/ESSAIS-21-CAS.md) · [The MAST traps](campaigns/MAST-ESSAIS.md)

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

[Architecture: Swarm and Swarm-Lite](docs/orchestration.en.md)

## Run the RETEX campaign

Python 3.10+ and its standard library are enough. From the repository root:

```sh
sh scripts/demo-retex.sh
```

macOS: `./scripts/demo-retex.command`. Windows (PowerShell): `& ".\scripts\demo-retex.ps1"`.

Expect seven synthetic comparisons. The two arms agree in three cases and differ in four. The actual controller makes six refusals without changing the persisted state. Both arms are checked against the expected outcomes. No worker starts, and this is not a benchmark of models or research prototypes.

[RETEX navigator](docs/retex-lab.en.md) · [Campaign manual](docs/retex-campaign.en.md) · [Replicate our model campaigns](campaigns/REPLICATION.md) · [Installation](INSTALL.md) · [Architecture and conference demo](docs/orchestration.en.md)

Go further: [controlled coordination](docs/CONTROLLED-ORCHESTRATION.en.md) · [passive hooks](integrations/hooks/README.md) · [agent](AGENTS.md) and [Claude](CLAUDE.md) instructions.

## APEX workshop: portable coordination example

For readers who want to try the method on a new computer, the public [documentary workshop (ZIP, English, R2)](docs/atelier-documentaire-apex/Kit-atelier-documentaire-APEX-EN-r2.zip) is a standalone exercise with fictional notes and a shared record. The [French ZIP](docs/atelier-documentaire-apex/Kit-atelier-documentaire-APEX-FR-r2.zip) is available too.

The exercise illustrates how to distinguish a deposited message, a declared reading, a response for the correct revision, and a human decision. It does not configure or connect AI accounts or launch agents. See the [coordination field report](https://mo0ogly.github.io/swarm-lite/en/docs/docs/retex-coordination-modeles/) for the context and limits of the experiments.

A portable R4 candidate adds a bilingual guide and local setup scripts for Linux, Windows and macOS, with a check of the initial document copies. It has been tested on Linux only; native Windows/macOS installation and live cross-model communication remain unverified. R4 is not yet a public download.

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

See the [versioned v1 input contract](docs/events-v1.en.md) or its [French counterpart](docs/events-v1.md). The summary contract distinguishes the observed stage, unknown reason, counts, duplicates and the meaning of the evidence. No installed hooks, agent sessions, signed receipts or external system state are inspected.

## What has been tested

The local CLI and synthetic suite are intended to cover the four evidence levels, invalid input, identical and conflicting duplicates, missing parents, and independent branches without borrowing evidence. A Linux cloud run is not proof of Windows/macOS compatibility. The [GitHub Actions matrix](https://github.com/mo0ogly/swarm-lite/actions) runs CLI tests on Ubuntu, macOS and Windows with Python 3.10 and 3.12. Check the run for your commit; it is not evidence of SDK integration or a real agent conversation. Only one workflow publishes anything: the [website](rules/website.en.md). See [release readiness](docs/release-readiness.md).

## Rights and support

The offline CLI and optional diagnostic adapters use public-safe code and synthetic examples. The native Swarm harness and private registers are not included. The source is available under the [PolyForm Noncommercial License 1.0.0](LICENSE). The license sets out the permitted noncommercial uses. It is not an OSI-approved open-source license. See [contributing](CONTRIBUTING.md), [security reporting](SECURITY.md) and the [changelog](CHANGELOG.md).
