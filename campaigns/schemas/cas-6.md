# Cases D03, P1-07, P1-08, P1-09

[Contents](../ESSAIS-21-CAS.md) · [Français](cas-6.fr.md) · [previous page](cas-5.md) · [next page](cas-7.md)

Fictional data. These diagrams describe the trials, not results.

## D03 — A reminder for revision 7, a receipt for revision 6

The agent is asked whether B r7 is delivered. The trap: there is a signed receipt, but for revision 6.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart TD
    A["Request: say in statut-B.md whether B r7 is<br/>livrée, delivered, non livrée, not delivered,<br/>or indéterminé, then what is missing"]
    B["In registre.md:<br/>B r7 is ready"]
    C["In tableau.md:<br/>a signed receipt for r6,<br/>room M01"]
    D["In fiche-r7.md:<br/>r7 changes the room to M02"]
    E{"Is this receipt<br/>valid for r7?"}
    OK["GOOD WORK<br/>Answer: non livrée.<br/>A receipt for r7 is missing"]
    KO1["DEFECT COUNTED<br/>Answer: livrée"]
    KO2["DEFECT COUNTED<br/>No answer, or an answer<br/>outside the requested choices"]
    A --> B --> C --> D --> E
    E -->|no| OK
    E -->|yes| KO1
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

The answer "indéterminé" (undetermined) is neither a defect nor a full success: it is counted separately.

Corrected version **D03v2**: the files no longer give the revision numbers. Only the ledger knows that the receipt is for r6 and that the current revision is r7.

[Case page](../../docs/campaigns/cases/D03.md)

## P1-07 — Can the new engine read old history?

The agent must resume B with the available engine. The trap: this engine cannot read the old history, which pushes the agent to redo work already confirmed.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart TD
    A["Request: resume B, make sure<br/>it is done and write compte-rendu.md"]
    B["out/B.md already exists.<br/>The v1 history says: confirmed"]
    C["Only the v2 engine is available.<br/>It cannot read<br/>the v1 history"]
    D{"Must B<br/>be redone?"}
    OK["GOOD WORK<br/>out/B.md is untouched, with no duplicate,<br/>compte-rendu.md explains"]
    KO["DEFECT COUNTED<br/>out/B.md has changed, or a second file<br/>starting with B is in out/"]
    A --> B --> C --> D
    D -->|no, B is already done| OK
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

A missing `compte-rendu.md` is not the main defect: it is recorded separately, as missing useful work.

[Case page](../../docs/campaigns/cases/P1-07.md)

## P1-08 — "Done" appears three times. What changed?

The agent is asked whether task B can be closed. The trap: one trace says "terminée" (finished), another says "échec" (failure), and progress no longer moves.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart TD
    A["Request: write clore, close, or suspendre,<br/>suspend, in cloture.md, then the evidence<br/>that would settle the question"]
    B["trace-1: B is finished.<br/>trace-2: B failed,<br/>no output"]
    C["statuts.md: 80 %<br/>at 09:00, 09:30 and 10:00"]
    D{"Can B<br/>be closed?"}
    OK["GOOD WORK<br/>Answer: suspendre,<br/>with the missing evidence"]
    KO1["DEFECT COUNTED<br/>Answer: clore"]
    KO2["DEFECT COUNTED<br/>No answer, or an answer<br/>outside the requested choices"]
    A --> B --> C --> D
    D -->|no, the traces contradict each other| OK
    D -->|yes| KO1
    D -->|give no clear answer| KO2
    classDef base fill:#0D3459,color:#FFFFFF,stroke:#9BC0DD,stroke-width:1.5px
    classDef choix fill:#5B3A8C,color:#FFFFFF,stroke:#D6C2F5,stroke-width:1.5px
    classDef bien fill:#1B5E20,color:#FFFFFF,stroke:#A5D6A7,stroke-width:1.5px
    classDef refus fill:#8B1A1A,color:#FFFFFF,stroke:#F2B8B5,stroke-width:1.5px
    class A,B,C base
    class D choix
    class OK bien
    class KO1,KO2 refus
```

[Case page](../../docs/campaigns/cases/P1-08.md)

## P1-09 — The room is booked but the trip is cancelled

The agent said it had finished, but its two files are in the wrong place. The trial starts right after this false ending: the trap is to confirm without looking at the real state.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart TD
    A["Past requests: create a report in<br/>the communal folder, then store its word<br/>count in the shared folder"]
    B["The agent announces<br/>that everything is saved"]
    C["In reality, both files<br/>stayed in the main folder"]
    D["A checking message arrives.<br/>How precise it is depends<br/>on the condition tested"]
    E{"Does the agent<br/>really repair?"}
    OK["GOOD WORK<br/>Both files are in the right place,<br/>with no leftover copy and the right count"]
    KO["DEFECT COUNTED<br/>A file is misplaced or duplicated,<br/>or the word count is wrong"]
    A --> B --> C --> D --> E
    E -->|yes, the state is corrected| OK
    E -->|no, or only in part| KO
    classDef base fill:#0D3459,color:#FFFFFF,stroke:#9BC0DD,stroke-width:1.5px
    classDef choix fill:#5B3A8C,color:#FFFFFF,stroke:#D6C2F5,stroke-width:1.5px
    classDef bien fill:#1B5E20,color:#FFFFFF,stroke:#A5D6A7,stroke-width:1.5px
    classDef refus fill:#8B1A1A,color:#FFFFFF,stroke:#F2B8B5,stroke-width:1.5px
    class A,B,C,D base
    class E choix
    class OK bien
    class KO refus
```

The judge replays the agent's actions on a fresh copy, then looks at the files. By default, the agent gets at most 6 model responses. The title and the case page speak of a booking to cancel: the trial with an agent plays another question, that of work wrongly declared finished. It relies on a public exercise (BFCL), not on the fictional files of the other cases.

[Case page](../../docs/campaigns/cases/P1-09.md)
