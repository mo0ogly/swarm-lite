---
name: anchorops
description: Diagnose ambiguous coordination in read-only mode. Use when an agent appears stopped, a ready task has no proven start, or a result is claimed without adequate evidence.
---

# AnchorOps

1. Set the scope: one incident, task, revision, expected result and applicable authority. Use a sanitized trace and omit unrelated data.
2. Read the timeline. Before generation, what context was available? Before execution, what action was proposed and what was allowed? After execution, what action, result and receipt were actually observed? If the turn was already stopped, look for a separate, evidenced trigger rather than crediting a hook with waking it.
3. Localize the first missing link. Compare at least one plausible alternative; e.g., a receipt may show a response without the requested change, and a late Stop cannot cause an earlier delivery. Do not combine branches or mix revisions.
4. Return **observed / inferred / undetermined**, the source behind each claim, and the smallest discriminating observation. A missing log is not proof of failure. Do not change files, dispatch work, trigger a hook, or retry an uncertain effect.

For a controlled synthetic JSONL trace, use the commands in [the evidence contract](../../docs/agent-contract.en.md). If the trace is ambiguous, preserve `unknown`; do not manufacture a record just to complete the chain. For authority and proposed next steps return to [reprise-mandat](../reprise-mandat/SKILL.md).

**Reference.** Inspired by the distinction between intervention point, signal, policy and operator in [AnchorOpt, Figure 1 and §3.1](https://arxiv.org/html/2612.25069v1). AnchorOps is a diagnostic skill, not the paper’s optimizer or an autoresume mechanism.
