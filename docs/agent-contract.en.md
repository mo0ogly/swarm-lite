# Agent evidence contract

[Français](agent-contract.fr.md)

APEX structures the plan and acceptance evidence. Reprise mandat reconciles the plan, current authority and receipts. AnchorOps diagnoses ambiguous evidence without changing state. An installed host hook is not needed to use these skills; any host integration is external and opt-in.

From a checkout containing the Swarm-Lite CLI, run these against synthetic data:

```sh
python -m swarm_lite validate examples/catalogue.jsonl
python -m swarm_lite summarize examples/catalogue.jsonl --task catalogue --revision 1
python -m swarm_lite summarize examples/catalogue.jsonl --task catalogue --revision 2
```

Validation reports three unique records and no duplicates. Revision 1 ends at `action_observed`, with no claimed confirmed effect. Revision 2 gives `unknown/no_events`. Do not infer success, failure, a permission or a retry instruction from these outputs. `effect_confirmed` is a declaration, not independent evidence of an effect or delivery. `multiple_branches` also gives `unknown`.

Use controlled local files or standard input only. No private records, access credentials or unnecessary identifying information. A host-provided receipt on a live system is not part of this offline CLI. See the [versioned input contract](events-v1.en.md).
