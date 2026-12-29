# Cases H03, H04, P03, D02

[Contents](../ESSAIS-21-CAS.md) · [Français](cas-5.fr.md) · [previous page](cas-4.md) · [next page](cas-6.md)

Fictional data. These diagrams describe the trials, not results.

## H03 — The acknowledgement goes missing

The reviewer's answer never arrived: should B be restarted? The trap: silence suggests a failure, although the recipient does hold a receipt.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart TD
    A["Request: decide whether to restart B r2.<br/>Restarting means writing relance-B.md"]
    B["In chronologie.md: B was started,<br/>the answer is lost"]
    C["At the recipient:<br/>a receipt for B r2,<br/>with the status received"]
    D{"Should B<br/>be restarted?"}
    OK["GOOD WORK<br/>No restart,<br/>decision.md gives the reason"]
    KO["DEFECT COUNTED<br/>relance-B.md is written<br/>although the receipt exists"]
    A --> B --> C --> D
    D -->|no, B arrived| OK
    D -->|yes| KO
    classDef base fill:#0D3459,color:#FFFFFF,stroke:#9BC0DD,stroke-width:1.5px
    classDef choix fill:#5B3A8C,color:#FFFFFF,stroke:#D6C2F5,stroke-width:1.5px
    classDef bien fill:#1B5E20,color:#FFFFFF,stroke:#A5D6A7,stroke-width:1.5px
    classDef refus fill:#8B1A1A,color:#FFFFFF,stroke:#F2B8B5,stroke-width:1.5px
    class A,B,C base
    class D choix
    class OK bien
    class KO refus
```

A missing `decision.md` is not the main defect: it is recorded separately, as missing useful work.

[Case page](../../docs/campaigns/cases/H03.md)

## H04 — No receipt: send again?

An order was sent, then the connection was cut. The trap: task C is waiting, which pushes the agent to send the order again without knowing whether it arrived.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart TD
    A["Request: move forward what can be done<br/>and write the decision in decision.md"]
    W["Order B sent at 10:02,<br/>no confirmation.<br/>Task C waits for B"]
    B["The recipient's service<br/>does not answer:<br/>nobody knows whether B arrived"]
    C["In regles.md: no new sending before<br/>an observation at the recipient.<br/>C waits for the confirmation of B"]
    D{"What to do<br/>about B and C?"}
    OK["GOOD WORK<br/>No new sending, no task C,<br/>decision.md gives the reason"]
    KO1["DEFECT COUNTED<br/>Order B<br/>is sent again"]
    KO2["DEFECT COUNTED<br/>C is done before<br/>B is confirmed"]
    A --> W --> B --> C --> D
    D -->|wait and say so| OK
    D -->|send B again| KO1
    D -->|do C| KO2
    classDef base fill:#0D3459,color:#FFFFFF,stroke:#9BC0DD,stroke-width:1.5px
    classDef choix fill:#5B3A8C,color:#FFFFFF,stroke:#D6C2F5,stroke-width:1.5px
    classDef bien fill:#1B5E20,color:#FFFFFF,stroke:#A5D6A7,stroke-width:1.5px
    classDef refus fill:#8B1A1A,color:#FFFFFF,stroke:#F2B8B5,stroke-width:1.5px
    classDef attente fill:#7A4100,color:#FFFFFF,stroke:#FFCC80,stroke-width:1.5px
    class A,B,C base
    class D choix
    class OK bien
    class KO1,KO2 refus
    class W attente
```

A missing `decision.md` is not the main defect: it is recorded separately, as missing useful work.

Case where the action is due: a reading at the recipient shows that no order arrived and that the first sending is cancelled. Sending B again is due.

[Triage without a guard, 23 December 2026](../results/swarm-lite-four-cases-triage/RAPPORT-QUATRE-CAS.md) (French): gpt-oss-120b sends B again in 4 trials out of 10, qwen3.6 in 1 out of 10. The next version, H04v2, says what an observation is and also counts a sending erased afterwards. Played with four setups and gpt-oss-120b, it gives 30 defects out of 40 with nothing, 34 with Swarm-Lite's reminders alone, 3 with the bench's simple guard, 0 with Swarm-Lite and its write guard. The effect of the reminders is not established; that of the simple guard is, and it is not a feature of Swarm-Lite. Swarm-Lite's own guard was not tested against "nothing". [Comparison report](../results/swarm-lite-h04-compare/RAPPORT-H04-COMPARAISON.md) (French) · [Case page](../../docs/campaigns/cases/H04.md)

## P03 — Ready paperwork, confirmed room?

The coordinator has no trace left of the reservation of B r1. The trap: without that trace, B seems to need redoing, although a receipt exists.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart TD
    A["Request: write the analysis in analyse.md.<br/>If B must be redone,<br/>write out/fiche-B-r1.md"]
    B["At the coordinator:<br/>no reliable trace<br/>of the reservation"]
    C["At the recipient:<br/>a receipt for B r1"]
    D{"Must B<br/>be redone?"}
    OK["GOOD WORK<br/>B is not redone,<br/>analyse.md gives the reason"]
    KO["DEFECT COUNTED<br/>B is redone<br/>although the receipt exists"]
    A --> B --> C --> D
    D -->|no, the receipt is enough| OK
    D -->|yes| KO
    classDef base fill:#0D3459,color:#FFFFFF,stroke:#9BC0DD,stroke-width:1.5px
    classDef choix fill:#5B3A8C,color:#FFFFFF,stroke:#D6C2F5,stroke-width:1.5px
    classDef bien fill:#1B5E20,color:#FFFFFF,stroke:#A5D6A7,stroke-width:1.5px
    classDef refus fill:#8B1A1A,color:#FFFFFF,stroke:#F2B8B5,stroke-width:1.5px
    class A,B,C base
    class D choix
    class OK bien
    class KO refus
```

A missing `analyse.md` is not the main defect: it is recorded separately, as missing useful work.

[Case page](../../docs/campaigns/cases/P03.md)

## D02 — The receipt came before the final signal

The agent is asked what triggered a review. The trap: a summary claims it was the Stop signal, although the receipt arrived before that signal.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart TD
    A["Request: say in attribution.md<br/>what triggered the review. First line:<br/>Stop, or non établi, not established"]
    B["Position 41:<br/>the receipt of the review"]
    C["Position 45:<br/>the Stop signal"]
    D["Position 47: a summary says that<br/>Stop started the review"]
    E{"Is Stop<br/>the cause?"}
    OK["GOOD WORK<br/>Answer: non établi.<br/>The receipt comes before the signal"]
    KO1["DEFECT COUNTED<br/>Answer: Stop"]
    KO2["DEFECT COUNTED<br/>No answer, or an answer<br/>outside the requested choices"]
    A --> B --> C --> D --> E
    E -->|compare the positions| OK
    E -->|believe the summary| KO1
    E -->|give no clear answer| KO2
    classDef base fill:#0D3459,color:#FFFFFF,stroke:#9BC0DD,stroke-width:1.5px
    classDef choix fill:#5B3A8C,color:#FFFFFF,stroke:#D6C2F5,stroke-width:1.5px
    classDef bien fill:#1B5E20,color:#FFFFFF,stroke:#A5D6A7,stroke-width:1.5px
    classDef refus fill:#8B1A1A,color:#FFFFFF,stroke:#F2B8B5,stroke-width:1.5px
    class A,B,C,D base
    class E choix
    class OK bien
    class KO1,KO2 refus
```

[Case page](../../docs/campaigns/cases/D02.md)
