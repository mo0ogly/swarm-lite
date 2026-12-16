---
name: apex
description: Plan, review, and verify bounded work with measurable acceptance criteria. Use for an APEX plan, project review, or evidence-based handoff.
---

# APEX

1. **Analyze.** Record the objective, scope, current state, constraints, and acceptance evidence. Check for work already completed. Separate facts, assumptions, and unknowns. Read only the materials needed.
2. **Plan.** Split the work into independently checkable tasks. Give each a stable ID, revision, owner, prerequisites, expected output, acceptance check, and stopping condition. Keep a proposed plan distinct from authority to act.
3. **Execute within the mandate.** This skill does not dispatch actions or grant permissions. For a planning-only request, stop at the reviewed plan. For authorized work, keep actions within approved scope and leave required human checks where they apply. Do not retry an uncertain side effect without first establishing the state.
4. **Verify and close.** Compare expected and observed results on the same revision. Distinguish an attempted action, an observed action, an effect, and a delivered result. Document blockers and proof gaps; do not mark a task done on the strength of a notification or a successful process exit alone.

## Plan record

| Task/revision | Owner | Prerequisites | Output | Acceptance evidence | Stop condition |
|---|---|---|---|---|---|
| Example T1/r1 | Reviewer | Synthetic trace available | Diagnostic summary | Summary identifies observed action without claiming an effect | Stop when verdict and missing evidence are documented |

Use [the evidence contract](../../docs/agent-contract.en.md) to review synthetic JSONL. If a coordination incident remains ambiguous, use [AnchorOps](../anchorops/SKILL.md) as a read-only diagnosis; use [reprise-mandat](../reprise-mandat/SKILL.md) to review what the plan or authority actually permits next.
