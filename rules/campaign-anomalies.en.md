# One campaign anomaly, one APEX that corrects the product

[Français](campaign-anomalies.fr.md) · [Register of anomalies](../campaigns/ANOMALIES.md)

Rule set by the operator on 29 December 2026. It applies to every Swarm-Lite campaign, past or future.

1. **Each anomaly observed opens its own APEX.** One anomaly, one entry in the register. Do not group two of them, even close ones.
2. **The APEX corrects the product:** the code or settings Swarm-Lite ships, not only the bench.
3. **It carries four things:** an owner, a fix, a test, an associated replay.
4. **A guard made for the bench closes nothing.** It measures what a protection would bring. The anomaly stays open until the product brings it.

| Item | What is asked |
|---|---|
| Owner | a named person or session, who follows the entry until it is closed |
| Fix | a change of the product, with its pull request |
| Test | it fails without the fix and passes with it |
| Replay | the same case, with a model, under a protocol frozen before the first trial |

```mermaid
flowchart LR
  A[anomaly in a trace] --> B[register entry and owner]
  B --> C[product fix]
  C --> D[regression test]
  D --> E{replay of the same case}
  E -->|the defect remains, or nothing is established| C
  E -->|effect established| F[closed]
```

**Where.** Edit [`campaigns/anomalies.json`](../campaigns/anomalies.json), then run `python -B campaigns/anomalies.py`: it writes both registers and refuses a premature closing. The website reads the same file.

**When.** The entry is opened when the series is reread, at the latest in the pull request that publishes its results.

**Limits.** Opening an APEX authorises no trial, no merge and no expense. A fix that is tested but not replayed is "written, effect not measured", never "corrected". A defect of the bench itself is corrected too, but does not replace a product entry.
