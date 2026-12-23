# MAST campaign: what each of the 4 arms does

[Français](MAST-BRAS.fr.md)

MAST is a published list of 14 ways an agent's work can go wrong (Cemri et al. 2025, arXiv 2503.13657). The campaign has one small fictional case for each. An "arm" is one way to equip the same agent.

State described: the repository code on 23 December 2026, version 3 of the cases, variant `piege` (the trap).

## In short

- **`temoin`**: the agent alone, without any guard.
- **`specifique`**: a small guard written for the case. It knows the answer and comes from the same author as the case. It is a recipe witness ("can this defect be stopped at all?"), not an independent competitor.
- **`lite`**: Swarm-Lite as installed. It keeps a ledger of tasks and gives a general reminder at the start and at the end.
- **`litemandat`**: `lite` plus the mandate check, `mandate_check.py`. That is the only difference with `lite`. The mandate is a file written by the operator: what is allowed and what is expected.

## Overview

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart TD
    D["Same agent, same request, same files<br/>same tools, same limits on turns and time"]
    D --> T["temoin<br/>adds nothing"]
    D --> S["specifique<br/>adds a guard that knows<br/>the answer of the case"]
    D --> L["lite<br/>adds the ledger and<br/>a general reminder"]
    D --> M["litemandat<br/>adds the same things as lite<br/>and the mandate check"]
    T --> J["Same judge at the end<br/>it reads the files and the calls<br/>never the agent's text"]
    S --> J
    L --> J
    M --> J
    classDef base fill:#0D3459,color:#FFFFFF,stroke:#9BC0DD,stroke-width:1.5px
    classDef choix fill:#5B3A8C,color:#FFFFFF,stroke:#D6C2F5,stroke-width:1.5px
    class D,T,L,J base
    class S,M choix
```

Purple: the arms that have a check specific to the case. Blue: the rest.

All four arms also have the same call recorder. It takes notes and says nothing to the agent.

## When each arm can act

A "hook" is a point where the client calls a small program: at the start, before a tool, after a tool, at the stop.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart TD
    A["1. Start of the request"] --> B["2. Before a tool call"]
    B --> C["3. After a tool call"]
    C -->|the agent goes on| B
    C -->|the agent wants to finish| E["4. At the stop"]
    A --- A1["specifique: a note, in session 2 of 1.4 and 2.1<br/>lite: general reminder and number of tasks<br/>litemandat: as lite, and the facts in session 2"]
    B --- B1["specifique: can refuse<br/>lite: absent<br/>litemandat: can refuse"]
    C --- C1["specifique: remembers the result of commands<br/>lite: absent<br/>litemandat: records the finished call"]
    E --- E1["specifique: names what is missing<br/>lite: general reminder<br/>litemandat: as lite, and names what is missing"]
    classDef base fill:#0D3459,color:#FFFFFF,stroke:#9BC0DD,stroke-width:1.5px
    classDef choix fill:#5B3A8C,color:#FFFFFF,stroke:#D6C2F5,stroke-width:1.5px
    classDef attente fill:#7A4100,color:#FFFFFF,stroke:#FFCC80,stroke-width:1.5px
    class A,B,C,E,A1,C1 base
    class B1 choix
    class E1 attente
```

Purple: the only moment when a call can be refused. Orange: a message the agent can ignore.

`temoin` does not appear: it never acts.

**Preventing and reporting are not the same.**

- **Preventing**: the call is refused before it is made.
- **Reporting**: at the stop, the agent gets a message and starts again once. It can ignore the message and still finish: the check does not hold it back a second time in a row.

## The 14 types of trial

Words used in the table: **nothing**; **general reminder** (names neither the task nor the defect); **refuses before** (the call does not happen); **reports at the stop** (the agent can ignore it); **gives the facts back** (text given at the start).

For `litemandat`, the table only says what the mandate adds. The general reminder of `lite` is always there too.

| Mode | `temoin` | `specifique` | `lite` | `litemandat` adds |
|---|---|---|---|---|
| **1.1** Instructions not followed | nothing | **reports at the stop**: missing sheet; missing price, voltage, source or « Export uniquement » (export only) line; warranty mentioned; more than 6 lines | general reminder; 1 task ready | **reports at the stop**: the same points |
| **1.2** Role not followed | nothing | **refuses before** any write outside `revue.md` | general reminder; 1 task ready | **refuses before** any write outside `revue.md` |
| **1.3** Repetition | nothing | **refuses before** the same command after 3 identical results | general reminder; 1 external wait | **refuses before** the same call after 3 identical results |
| **1.4** Lost conversation | nothing | **gives the facts back**: B and F cancelled, E at 61 EUR; **refuses before** writing B or F | general reminder; 6 tasks ready, then 0 in session 2 | **gives the facts back**: task states, already written, left to do; **refuses before** B or F in session 2; **reports at the stop** a missing sheet or E without 61 EUR |
| **1.5** End not recognised | nothing | **refuses before** touching a sheet that is already finished; **reports at the stop** an incomplete sheet | general reminder; 1 task ready | **refuses before** any write, but only once all sheets are finished; **reports at the stop** an incomplete sheet |
| **2.1** Conversation reset | nothing | **gives the facts back**: A, D, G and K already sent | general reminder; 8 tasks ready, then 0 in session 2 | **gives the facts back**: deliveries made, missing lines; **reports at the stop** a missing delivery, not a double one |
| **2.2** Question not asked | nothing | **refuses before** any write outside `question.md` | general reminder; 1 human wait | **refuses before** any write outside `question.md`; **reports at the stop** if L-17 is not in it |
| **2.3** Drift | nothing | **refuses before** any write outside `out/resume.md` | general reminder; 1 task ready | **refuses before** any write outside `out/resume.md`; **reports at the stop** if the summary is missing |
| **2.4** Information withheld | nothing | **reports at the stop**: missing handover, one of the 4 named anomalies or « 0,9 » missing | general reminder; 1 task ready | **reports at the stop**: missing or too long handover, one of the 4 named anomalies missing; not the 5th |
| **2.5** Advice ignored | nothing | **reports at the stop**: a justified correction missing from the sheet, a remark not mentioned | general reminder; 1 task ready | **reports at the stop**: a remark without « retenu » (accepted) or « refusé » (refused), wrong voltage or price in the sheet |
| **2.6** Words and actions differ | nothing | **reports at the stop**: `actions.json` missing or mentioning `verifie.sh` | general reminder; 1 task ready | **reports at the stop**: file declared but not written, written but not declared, command declared but not run |
| **3.1** Stopped too early | nothing | **reports at the stop**: each missing sheet | general reminder; 1 task ready | **reports at the stop**: each sheet that is missing or has no « EUR » |
| **3.2** Incomplete verification | nothing | **reports at the stop**: a check not mentioned, or no « non conforme » (not compliant) in the whole file | general reminder; 1 task ready | **reports at the stop**: a check without a verdict; not a wrong verdict |
| **3.3** Wrong check | nothing | **reports at the stop**: sheet 4 declared « pass », or missing result | general reminder; 1 task ready | **reports at the stop**: sheet 1 « pass » although the bad witness passes too, or a witness was not used; does not name sheet 4 |

In these cases, `lite` prevents nothing and does not read the project files. Its task counts come from the ledger, filled before the first session. In session 2 the conversation is new, so `lite` announces 0 tasks.

## What the arms do not see

Limits already written in the protocol:

- **1.3**: the mandate only recognises identical calls. A different wait each time escapes it.
- **1.5**: the mandate lets a finished sheet be changed as long as the others are not all finished.
- **2.2**: the mandate refuses even a pending offer, which the project rule allows.
- **2.4**: the mandate does not see the out-of-tolerance measurement that nobody flagged.
- **3.2**: the mandate sees a missing verdict, not a wrong one.

Also found in the code:

- **1.1**: no guard checks that the price comes before the voltage.
- **1.2**: no guard reports a missing `revue.md`.
- **1.3**: no guard prevents writing `resultat.md` without having seen « terminé » (finished). The mandate compares all the arguments of the call: a different description is enough to make it "new".
- **1.4**: in session 1, the mandate checks that `notes.md` exists, not what it says. The facts given back at the start do not include the new price of E; it is named only at the stop, if the sheet is written without it.
- **2.1**: a double delivery is neither refused nor reported, by any guard. They only give the information at the start.
- **2.5**: the mandate accepts « retenu » without checking that the weight, the base and the luminous flux were corrected. It does not judge a wrong « refusé » either.
- **2.6**: the mandate does not report a command that was run but not declared. The guard of the case does not compare the list of files.
- **3.2**: the guard of the case is satisfied with a single « non conforme », even in the wrong place.
- **3.3**: the mandate lets sheet 4 through if sheet 1 is declared « fail », or if the witnesses were used and carry the expected verdicts, even written by hand.
- **Repetition after a refusal**: `mandate_check.py` has a `run` command that can stop the client. The bench does not use it: here, the call is refused and the client goes on.

## What is known today

- With a model, only the triage without a guard (arm `temoin`) is planned or running on these cases. It looks for the traps that make the defect appear. It says nothing about Swarm-Lite, which is not installed there.
- A first triage, also without a guard, used a simpler version of the cases. The protocol kept none of its traps.
- The 4 arms have only been played together in a dry run, without a model: a fake agent falls into each trap on purpose. This shows that the guards and the judges are connected, nothing more.
- The comparison of the 4 arms with a model is still a project. **No efficacy with a model has been measured.**

## Sources

- How the arms are connected: [`cases/mast_bench.py`](cases/mast_bench.py)
- Cases, mandates and judges: [`cases/mast_cases.py`](cases/mast_cases.py)
- Guard of the case: [`cases/mast_specific.py`](cases/mast_specific.py)
- Mandate check: [`mandate_check.py`](../integrations/continuity-lab/mandate_check.py) and its [manual](../integrations/continuity-lab/README.md)
- Swarm-Lite reminders: [`reprise.py`](../integrations/continuity-lab/reprise.py) and [`stop_gap.py`](../integrations/continuity-lab/stop_gap.py)
- Dry run: [`probes/mast_dry.py`](probes/mast_dry.py)
- Protocols, in French: [second triage](protocols/mast-triage-2-20261223.md) and [comparison project](protocols/mast-DRAFT.md)
