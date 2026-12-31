# JSONL v1 contract

[Français](events-v1.md)

One UTF‑8 JSON object per line; no blank lines. Required and exclusive fields:
- `schema`: integer 1, not a boolean.
- `id`, `task`: opaque IDs, 1–64 ASCII letters, digits, dot, hyphen or underscore, starting with a letter or digit.
- `revision`: positive integer, up to 2³¹ − 1.
- `kind`: `event_accepted`, `decision_recorded`, `action_observed`, or `effect_confirmed`.
- `parent`: null for `event_accepted`; otherwise the ID of an earlier record of the immediately previous kind for the same task and revision.

Limit: 10,000 lines of at most 16,384 bytes each, including the line ending. No real names, instructions to execute, business or personal data. Identical repeated records with the same ID are counted as duplicates; conflicting reuse of the same ID is rejected. Distinct IDs are never merged. Input order is declaration order, not a verified timestamp. Evidence from one branch cannot support another. Multiple branches for the selected task and revision yield `unknown` with reason `multiple_branches`.

`validate` returns `valid`, `unique_events` and `duplicates_input`. `summarize` returns the selected `task` and `revision`, `state` (kind or `unknown`), `unknown_reason` (`null`, `no_events` or `multiple_branches`), per-kind `counts`, `duplicates_input` for the whole input, and `meaning: declared_records_only_not_independent_verification`.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart TD
  I["Local file or stdin"] --> V{"Does every line follow the contract?"}
  V -->|No| X["Exit 2: no partial result"]
  V -->|Yes| S["summarize<br/>keeps the requested task and revision"]
  S --> N{"How many branch ends?"}
  N -->|None| Z["unknown<br/>reason no_events"]
  N -->|One| K["state = kind of the last event<br/>a claim, not proof of an effect"]
  N -->|Several| M["unknown<br/>reason multiple_branches"]
  classDef base fill:#0D3459,color:#FFFFFF,stroke:#9BC0DD,stroke-width:1.5px
  classDef choix fill:#5B3A8C,color:#FFFFFF,stroke:#D6C2F5,stroke-width:1.5px
  classDef bien fill:#1B5E20,color:#FFFFFF,stroke:#A5D6A7,stroke-width:1.5px
  classDef refus fill:#8B1A1A,color:#FFFFFF,stroke:#F2B8B5,stroke-width:1.5px
  classDef attente fill:#7A4100,color:#FFFFFF,stroke:#FFCC80,stroke-width:1.5px
  class I,S base
  class V,N choix
  class K bien
  class X refus
  class Z,M attente
```

`effect_confirmed` is a source claim. The CLI does not verify signatures, attestations, source identity, or actual effects. Exit 0 means structurally valid input. Missing evidence is neither a rejection of the underlying task nor an instruction to retry. Exit 2 means invalid, unreadable or unavailable input, with no partial result. Record-validation errors do not echo input data. The CLI reader does not contact the network or write a log. Use a controlled, stable regular file or stdin. Do not rely on the reader for storage isolation or integrity or hand it a network-mounted volume or directory writable by untrusted parties.

Do not pass secrets as CLI arguments: the argument parser may echo an invalid argument in diagnostics. Record-validation errors do not echo JSONL content.
