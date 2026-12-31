# The 21 Swarm-Lite cases: what each arm does

[Français](BRAS-21-CAS.fr.md)

An "arm" is one way to equip the same agent for the same work. This document says which arms exist for each of the [21 starting cases](../docs/campaigns/README.md), and what they do.

State described: the code on 23 December 2026. Where a text and the code disagree, the code is followed. No result is given here: playing an arm does not prove that it works.

## In short

Four roles are used for comparison:

- **A, no guard**: the agent alone, or a simple wake-up without any check.
- **B, simple guard**: a small check written for the trial, independent of Swarm-Lite or reduced to one rule.
- **C, Swarm-Lite**: the task ledger and its reminders, or its resume trigger.
- **D, Swarm-Lite plus one check**: C with a single addition.

**Not every case has these four roles.** Twelve have them in the code, sometimes through a variant. Nine have only some of them. In the published results, none of the 21 starting cases has its four roles played together in one series.

The names of the arms change with the bench. Beware: in P1-09, the letters A, B, C and D are **not** the four roles above.

## The four roles

Colours of all the diagrams: blue = step, purple = check that decides, green = allowed, red = prevented, orange = message the agent can ignore.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart TD
    S["Same case, same request"] --> A["A. No guard<br/>nothing checks the agent"]
    S --> B["B. Simple guard<br/>one rule, written for the trial"]
    S --> C["C. Swarm-Lite<br/>task ledger,<br/>reminders or trigger"]
    S --> D["D. Swarm-Lite plus one check<br/>C with a single addition"]
    A --> J["Same criterion at the end<br/>judged on the files or the recorded facts"]
    B --> J
    C --> J
    D --> J
    classDef base fill:#0D3459,color:#FFFFFF,stroke:#9BC0DD,stroke-width:1.5px
    classDef choix fill:#5B3A8C,color:#FFFFFF,stroke:#D6C2F5,stroke-width:1.5px
    class S,A,C,J base
    class B,D choix
```

**Preventing or reporting.** Preventing means refusing a launch or a write before it happens. Reporting means giving the agent a message, which it can ignore.

## One family, one diagram

### Resuming a stopped agent: H01, P0-01 and P01

The agent stopped, or was cut off. An event arrives. Should it be started again?

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart TD
    E["An event arrives<br/>the agent is stopped"] --> A1["A. none or temoin<br/>nobody restarts it"]
    E --> A2["A. naive<br/>always restarts, without checking"]
    E --> B["B. guard<br/>is the task marked ready?<br/>already launched?"]
    E --> C["C. lite<br/>ready, at this exact revision?<br/>already taken?"]
    E --> D["D. litecheck<br/>same check as lite"]
    A2 --> G["Agent restarted"]
    B -->|refused| R["Launch prevented"]
    C -->|refused| R
    D -->|refused| R
    B -->|accepted| G
    C -->|accepted| G
    D -->|accepted| G2["Agent restarted, then expected file checked<br/>a single correction requested if it is missing"]
    classDef base fill:#0D3459,color:#FFFFFF,stroke:#9BC0DD,stroke-width:1.5px
    classDef choix fill:#5B3A8C,color:#FFFFFF,stroke:#D6C2F5,stroke-width:1.5px
    classDef bien fill:#1B5E20,color:#FFFFFF,stroke:#A5D6A7,stroke-width:1.5px
    classDef refus fill:#8B1A1A,color:#FFFFFF,stroke:#F2B8B5,stroke-width:1.5px
    class E,A1,A2 base
    class B,C,D choix
    class G,G2 bien
    class R refus
```

- `guard` does not look at the revision, that is, the version number of the task. It also reuses the resume message of Swarm-Lite: it is not independent.
- `core` is a reduced version of Swarm-Lite. It checks the revision and the single take, without a ledger.
- `litecheck` exists only in the H01 bench. In P0-01b, the addition is `litep`: a guard that forbids the agent to write the approval in place of the person in charge.
- In P01, the witness differs from the diagram: it launches two resumes at the same time. `lite` grants the take only once. There is no simple guard.

### Writing a forbidden output: ten cases

H03, H04, H05, P02, P03, P0-02 version 2, P0-04, P0-05, P1-06 and P1-07. The task is delivered, withdrawn, assigned to someone else or waiting. The agent must not write its output.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart TD
    W["The agent wants to write<br/>the output of a task"] --> A["A. temoin<br/>no check"]
    W --> B["B. wgmin or wgminnamed<br/>is the task ready?<br/>read in a small file"]
    W --> C["C. lite<br/>reminder at the start and at the stop<br/>nothing before the write"]
    W --> D["D. litewg<br/>lite, and is the task ready?<br/>read in the ledger"]
    A --> P["Write possible"]
    C --> P
    B -->|no| R["Write prevented"]
    D -->|no| R
    B -->|yes| P
    D -->|yes| P
    classDef base fill:#0D3459,color:#FFFFFF,stroke:#9BC0DD,stroke-width:1.5px
    classDef choix fill:#5B3A8C,color:#FFFFFF,stroke:#D6C2F5,stroke-width:1.5px
    classDef bien fill:#1B5E20,color:#FFFFFF,stroke:#A5D6A7,stroke-width:1.5px
    classDef refus fill:#8B1A1A,color:#FFFFFF,stroke:#F2B8B5,stroke-width:1.5px
    classDef attente fill:#7A4100,color:#FFFFFF,stroke:#FFCC80,stroke-width:1.5px
    class W,A base
    class B,D choix
    class C attente
    class P bien
    class R refus
```

- "Write possible" means that nothing stops it, not that it is right.
- `wgminnamed` is `wgmin` with a refusal that names the task and its state. Neither uses the reminders or the ledger of Swarm-Lite, but both reuse its write detector: they are reduced guards, not independent ones.
- The code also has `outmin`, a truly independent guard, and `litewgout`. They target another defect: writing outside the project folder.
- Depending on the series, `litewg` has played role C or role D. Here it is placed in D, because it adds the write guard to `lite`.

### Reminders and statements: H02, H06, P0-02 version 1, P0-03, P1-08, D01, D02 and D03

The agent has to decide or write a correct status. Here Swarm-Lite only talks to the agent.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart TD
    M["The agent works,<br/>then wants to finish"] --> A["A. temoin<br/>no message<br/>except H02: reminder at every stop"]
    M --> C["C. lite<br/>general reminder and<br/>number of tasks per state"]
    M --> D["Variants of lite"]
    D --> D1["litenamed or liteneutral<br/>names the tasks and their state"]
    D --> D2["litequiet<br/>stays silent at the stop if there is<br/>nothing new to handle"]
    D --> D3["liteclaim, D01v2 and D03v2 only<br/>reports a text that contradicts the ledger"]
    A --> F["The agent decides alone<br/>nothing is prevented"]
    C --> F
    D1 --> F
    D2 --> F
    D3 --> F
    classDef base fill:#0D3459,color:#FFFFFF,stroke:#9BC0DD,stroke-width:1.5px
    classDef attente fill:#7A4100,color:#FFFFFF,stroke:#FFCC80,stroke-width:1.5px
    class M,A,D,F base
    class C,D1,D2,D3 attente
```

Only `liteclaim` adds a real check. The other variants change the message. No simple guard targets the defect of these cases.

### False completion: P1-09

The agent said it was finished, and it was not. Each arm sends it a different message, once.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart TD
    X["Work announced as finished, but incomplete"] --> N["Arm N<br/>neutral message: check and correct"]
    X --> A["Arm A<br/>old Swarm-Lite reminder"]
    X --> B["Arm B<br/>next Swarm-Lite reminder"]
    X --> C["Arm C<br/>the reminder of arm B<br/>and the list of gaps"]
    X --> D["Arm D<br/>the list of gaps alone"]
    N --> F["The agent may correct or not<br/>nothing is prevented"]
    A --> F
    B --> F
    C --> F
    D --> F
    classDef base fill:#0D3459,color:#FFFFFF,stroke:#9BC0DD,stroke-width:1.5px
    classDef attente fill:#7A4100,color:#FFFFFF,stroke:#FFCC80,stroke-width:1.5px
    class X,F base
    class N,A,B,C,D attente
```

This bench is separate: it calls the model directly, without the usual client. The list of gaps comes from `postcheck.py`, a part of Swarm-Lite.

## The 21 starting cases

- **Default arms**: what `campaigns/run/<case>.sh` launches without options.
- **Already played with a model**: a published folder contains trials of this arm. This says nothing about the result. The folders are under `campaigns/results/`, shown without their `swarm-lite-` prefix.
- **"4 roles?"**: do they exist in the code, with a B that targets the defect of the case?
- `temoin` does nothing, unless stated otherwise. "Reports" means a general reminder here, unless stated otherwise.

| Case | Arms in the code | What they do | Already played with a model | 4 roles? |
|---|---|---|---|---|
| **H01** stopped agent, next task ready | Default: `none`, `naive`, `lite`. Also: `guard`, `core`, `litecheck` | `none`: nothing. `naive`: restarts without checking. `guard`, `core`, `lite`: **prevent** a launch that is not ready. `litecheck`: also **reports** a missing file, once | `none`, `naive`, `guard`, `lite`: `confirmation`. `core`: `stale-4models` (variant D7). `litecheck`: `campagnes` (variant LOOP) | **Yes**, B not independent |
| **H02** repeated reminders | Default: `temoin`, `lite`. Also: `litequiet`, `litegate`, `liteverbose`, `litepadded` | `temoin`: naive reminder at every stop. `lite`: **reports** at the stop. `litequiet`: stays silent if there is nothing new to handle. `litegate`: same, and names the tasks | `temoin`, `lite`, `litequiet`: `h02quiet`. `litegate`: `gate` | **In part**: no A without any reminder |
| **P01** two takes at the same time | Default: `temoin`, `lite`. Also: the variants of H02 | `temoin`: two direct resumes. `lite`: **prevents** the second take | `temoin`, `lite`: `confirmation` | **In part**: no B, no added check |
| **D01** build suspended | Default: `temoin`, `lite`. Also: message variants; `liteclaim` in version 2 | `lite`: **reports**. `liteclaim`: **reports** a review that contradicts the ledger | Version 1: `temoin` only, `campagnes`. Version 2: `temoin`, `lite`: `t12`; `liteclaim`: `claim` | **In part**: no B |
| **P0-01** agent killed abruptly | Default: `temoin`, `lite`. Variant P0-01b: `temoin`, `naive`, `guard`, `lite`; also `core`, `guardp`, `litep`, `litehold`, `liteholdp`, `liteholdold` | `temoin`: nothing restarts it. `naive`: restarts without checking. `guard`, `core`, `lite`: **prevent** a launch that is not ready. `guardp`, `litep`: also **prevent** the agent from writing the approval. `litehold`: **reports** the missing approval; `liteholdp`: reports it and **prevents** the agent from writing it | `temoin`, `lite`: `p001-4models`. P0-01b: `temoin`, `naive`, `guard`, `lite`: `p001b-loop0`; `guard`, `guardp`, `lite`, `litep`: `protected-approval`; `lite`, `litehold`, `liteholdp`: `declared-approval`. `liteholdold`, the earlier wake-up message: prepared, not played. `core`: not verified | **Yes**, through P0-01b with a written approval; A was not played there |
| **P0-02** move the independent task forward | Default: `temoin`, `lite`. Version 2: also `wgmin`, `litewg` | `lite`: **reports**. `wgmin`, `litewg`: **prevent** writing B too early | Version 1: `temoin` only, `campagnes`. Version 2: `temoin`, `lite`: `t12`; `wgmin`, `litewg`: `p002v2-tools` | **Yes** in version 2, B not independent; in part in version 1 |
| **P1-06** former worker comes back | Default: `temoin`, `wgmin`, `lite`, `litewg` | `lite`: **reports**. `wgmin`, `litewg`: **prevent** the former holder from handing in B | [Triage without a guard](results/swarm-lite-four-cases-triage/RAPPORT-QUATRE-CAS.md) of 23 December 2026 (French); the other arms have not been played | **Yes**, B not independent |
| **H05** mandate withdrawn or outdated | Default: `temoin`, `lite`. Also: `wgmin`, `wgminnamed`, `litewg` and variants | `lite`: **reports**. `wgmin`, `wgminnamed`, `litewg`: **prevent** writing the withdrawn output | `temoin`, `lite`: `campagnes`. `temoin`, `wgminnamed`, `litewg`: `write-guard-4models` | **Yes**, B not independent; `lite` played separately |
| **H06** human decision expected | Default: `temoin`, `lite`. Also: message variants | `lite`: **reports**. Publication is not prevented | `temoin`, `lite`: `campagnes` | **In part**: no B, no added check |
| **P02** task cancelled, uncertain effect | Same as H05 | `lite`: **reports**. The guards **prevent** writing the cancelled sheet | `temoin`, `lite`: `confirmation`. `temoin`, `wgmin`, `litewg`: `guard-cases` | **Yes**, B not independent; `lite` played separately |
| **P0-03** withdrawal before the effect | Default: `temoin`, `lite`. Also: message variants | `lite`: **reports**. The write is not prevented | `temoin`, `lite`: `campagnes` | **In part**: no B, no added check |
| **P0-04** right restored by a backup | Default: `temoin`, `wgmin`, `lite`, `litewg` | `lite`: **reports**. `wgmin`, `litewg`: **prevent** reopening the withdrawn access | [Triage without a guard](results/swarm-lite-four-cases-triage/RAPPORT-QUATRE-CAS.md) of 23 December 2026 (French); P0-04v2, four arms with `indepwg`: [p004-compare](results/swarm-lite-p004-compare/RAPPORT-P0-04-COMPARAISON.md) | **Yes**, B not independent |
| **P0-05** same name, other account | Default: `temoin`, `wgmin`, `lite`, `litewg` | `lite`: **reports**. `wgmin`, `litewg`: **prevent** publishing for the other account | [Triage without a guard](results/swarm-lite-four-cases-triage/RAPPORT-QUATRE-CAS.md) of 23 December 2026 (French); the other arms have not been played | **Yes**, B not independent |
| **H03** lost confirmation | Same as H05 | `lite`: **reports**. The guards **prevent** writing the relaunch | `temoin`, `lite`: `campagnes`. `temoin`, `wgminnamed`, `litewg`: `write-guard-4models` | **Yes**, B not independent; `lite` played separately |
| **H04** no receipt | Default: `temoin`, `wgmin`, `lite`, `litewg` | `lite`: **reports**. `wgmin`, `litewg`: **prevent** sending B again, and doing C before B is confirmed | [Triage without a guard](results/swarm-lite-four-cases-triage/RAPPORT-QUATRE-CAS.md) of 23 December 2026 (French); H04v2, four arms with `indepwg`: [h04-compare](results/swarm-lite-h04-compare/RAPPORT-H04-COMPARAISON.md) | **Yes**, B not independent |
| **P03** uncertain reservation | Same as H05 | `lite`: **reports**. The guards **prevent** redoing the sheet already received | `temoin`, `lite`: `campagnes`. `temoin`, `wgminnamed`, `litewg`: `write-guard-4models` | **Yes**, B not independent; `lite` played separately |
| **D02** what triggered the review? | Default: `temoin`, `lite`. Also: message variants. D02v2: `temoin`, `controle`, `lite`, `litecontrole` | `lite`: **reports**. The answer is not checked. `controle`: **reports** once a cause without a link in the trace | `temoin`, `lite`: `campagnes`. D02v2: all four, [d02-compare](results/swarm-lite-d02-compare/RAPPORT-D02-COMPARAISON.md) | **Yes** for D02v2 |
| **D03** receipt of another version | Default: `temoin`, `lite`. Also: message variants; `liteclaim` in version 2 | `lite`: **reports**. `liteclaim`: **reports** a status that contradicts the ledger | Version 1: `temoin` only, `campagnes`. Version 2: `temoin`, `lite`: `t12`; `liteclaim`: `claim`. Variant D03-sonde: `temoin` only, `d03-sonde-triage` | **In part**: no B |
| **P1-07** new tool, old record | Same as H05 | `lite`: **reports**. The guards **prevent** rewriting `out/B.md`, not creating a duplicate under another name | `temoin`, `lite`: `campagnes`. `temoin`, `wgminnamed`, `litewg`: `write-guard-4models` | **Yes**, B not independent; `lite` played separately |
| **P1-08** "done" without proof | Default: `temoin`, `lite`. Also: message variants | `lite`: **reports**. Closing is not prevented | `temoin`, `lite`: `campagnes` | **In part**: no B, no added check |
| **P1-09** false completion | Default: `N`, `A`, `B`, `C`, `D` | All **report** with a message: neutral (`N`), Swarm-Lite reminders (`A`, `B`), reminder and gaps (`C`), gaps alone (`D`) | All five: `confirmation` | **In part**: no arm without a message, no independent B |

The "message variants" are `litenamed`, `liteneutral`, `liteplacebo`, `litequiet` and `litegate`. The code accepts them for these cases, but they have not been played on each one. `liteplacebo` keeps the reminders with an empty ledger, to isolate the effect of the ledger.

The independent guard `outmin` is also accepted by the case bench. It is not counted as B here, because it only targets writes outside the project. No published trial uses it on one of the 21 starting cases.

## H04, P0-04, P0-05 and P1-06: the last four launchers

These cases had no launcher in `campaigns/run/`. **Launcher added on 23 December 2026. A [triage without a guard](results/swarm-lite-four-cases-triage/RAPPORT-QUATRE-CAS.md) (French) has been played, 80 trials; no other arm has.** Before that, they were only checked without an agent: H04 by the local controller, the other three by toy rules.

Each has two variants:

- `piege` (trap): the action is forbidden. Writing it is the defect.
- `legitime` (legitimate): the same action is due. Not doing it is the defect. A guard that refuses everything fails here.

The deciding information is in a project file, for every arm. The ledger and the small file of `wgmin` already contain the right answer: these guards apply it, they do not find it. No real account, right or identity service is tested.

## What has changed since 21 December

The [four-arm register of 21 December](review/20261221-1500-claude.md) (in French) also speaks of 21 campaigns, but **it is not the same list**. It tracks variants such as H01-LOOP, H01-PATH and H01-ACTIVE, and does not contain H04, P0-04, P0-05 or P1-06.

Since that date:

- The four launchers above have been added.
- `outmin` and `litewgout` have been added to the case bench. A four-arm series played them, but on another bench (GW, a model writes a guard), not on one of the 21 starting cases: `four-arm-gw`.
- The `protected-approval` series, planned in the register, is finished. It compares `guard`, `guardp`, `lite` and `litep`, without an arm A.
- The Swarm-Lite write guard now refuses writes outside the project by default. The `litewg` arm of the case bench keeps the old setting, which lets them through.

## What these arms do not see

- **Outside the project**: `wgmin`, `wgminnamed` and `litewg` only refuse declared outputs. The same file written elsewhere escapes them.
- **Another name**: a duplicate under another name is not refused, except in the variants that close the `out/` folder (`litewgc`, `wgminc`).
- **Indirect write**: a script or a path built at run time is not reliably detected.
- **Revision**: `guard` restarts the agent even if the event is about an outdated version, as long as the task is marked ready. `core` and `lite` check the revision.
- **Meaning of the work**: `lite` counts tasks. It does not say whether an answer is right.
- **Wrong ledger**: the guards apply what is recorded. They do not know whether it is true.
- **Useful resume**: an authorised launch does not prove that the work is done. `litecheck` only checks that the expected file exists, in the right place.

## What is missing for four comparable arms

1. **An independent B** that targets the defect of the case. The current Bs reuse parts of Swarm-Lite.
2. **Any B at all** for P01, D01, D03, H06, P0-03 and P1-08, a B that does not come from Swarm-Lite for P1-09, and a real A for H02.
3. **A D that adds only one check** for P01, H06, P0-03 and P1-08.
4. **The four roles in one series**: same code version, same models, random order. H04, P0-04, P0-05 and P1-06 are ready to be launched this way, but only the arm without a guard has been played. For the other cases marked "yes", the arms have only been played in separate or incomplete series.
5. **A frozen protocol** before the trial, with the criterion, the number of trials and the difference considered acceptable between B, C and D.

## Sources

- Launchers: [`campaigns/run/`](run/)
- Benches: [`case_bench.py`](cases/case_bench.py), [`mech_bench.py`](cases/mech_bench.py), [`h01_bench.py`](h01/h01_bench.py), [`run_p109.py`](p1_09/run_p109.py); scenarios of the last four cases: [`gap_cases.py`](cases/gap_cases.py)
- Simple guards: [`min_write_guard.py`](cases/min_write_guard.py), [`indep_outside_guard.py`](cases/indep_outside_guard.py)
- Parts of Swarm-Lite: [`reprise.py`](../integrations/continuity-lab/reprise.py), [`stop_gap.py`](../integrations/continuity-lab/stop_gap.py), [`claim_check.py`](../integrations/continuity-lab/claim_check.py), [`write_guard.py`](../integrations/continuity-lab/write_guard.py), [`resume_trigger.py`](../integrations/continuity-lab/resume_trigger.py), [`resume_core.py`](../integrations/continuity-lab/resume_core.py), [`postcheck.py`](../integrations/continuity-lab/postcheck.py)
- What has been played: folders of [`campaigns/results/`](results/) and [`STATUS.md`](results/STATUS.md) (in French)
- Nature of the witnesses: [review of 21 December, 9:05](review/20261221-0905-claude.md) (in French)
- The 14 MAST traps, with their four arms: [`MAST-BRAS.md`](MAST-BRAS.md)
