# Controlled-execution rules

[Français](controlled-execution.fr.md) · [Shared contract](../docs/agent-contract.en.md)

These rules guide coordinators and workers. They grant no system permission or authority to act.

1. **Set scope.** Bind the objective, scope, task, revision, expected deliverable and dependencies. A targeted hold does not block unrelated work.
2. **Authorize.** Check approval for the exact revision before claiming. Revoke it before the claim if authority changes. A trace, skill, hook or result is not authorization.
3. **Claim.** An exclusive ledger claim does not prove that execution began. Use only its matching claim token; never include it in the worker envelope.
4. **Hand back.** Review the deliverable outside the ledger. Accept only a return for the expected task and revision. A declared receipt is not independent proof of an effect.
5. **Abstain under uncertainty.** If the action could have happened but evidence is missing, record why. Do not retry merely because a response is missing. Seek independent evidence within scope.
6. **Keep profiles distinct.** Passive diagnostics never block. The continuity-lab Stop hook can request a check within an active turn; it cannot wake a closed thread. Do not install any global hook for this demo.
7. **Report evidence.** Name the platform, revision, actual tests and limitations. A local test proves neither production integration nor time savings.
