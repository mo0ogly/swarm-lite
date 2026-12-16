---
name: reprise-mandat
description: Reconcile plan, mandate, and receipts when reviewing whether work is ready, blocked, underway, or delivered. Use after interruptions, handoffs, or ambiguous progress reports.
---

# Reprise mandat

1. **Read the latest decision first.** Identify the task/revision, requester, authorized actor, allowed action and target, constraints, validity, and any pause, revocation or required human gate. If any required fact is missing, label authority indeterminate. A plan, owner assignment, stale approval or available tool is not authority.
2. **Reconcile the current state.** Check prerequisites, current attempt and receiver. Distinguish ready, action observed, reported effect and verified delivery. Do not mark as blocked an independent branch without evidence of a dependency.
3. **Use evidence before proposing a next step.** For a controlled local synthetic trace, use the [CLI evidence contract](../../docs/agent-contract.en.md). If a reminder was consumed but the start is unclear, stop and consult [AnchorOps](../anchorops/SKILL.md) without writing anything. When a previous attempt is uncertain, reconcile before proposing any retry.
4. **Report or hand off.** State task/revision, authority status, last supported observation, exact missing proof, and one proposed next step or explicit wait reason. Keep the receiver’s acknowledgment separate from the external effect. Preserve the plan’s acceptance criteria and required human gates.

Optional host hooks are external integration points, not installed or required by this skill. A hook belongs to the event that invokes it; a callback during an active turn does not prove a stopped turn was resumed. The offline CLI never mutates a ledger, places a reminder, or contacts a recipient.
