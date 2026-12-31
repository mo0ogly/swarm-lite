# Swarm-Lite — evaluation method for the 21 cases

[Back to the 21 cases](README.md) · [Français](methodology.fr.md) · [Historical campaign (FR)](historical-retex.fr.md) · [Qualification campaign (FR)](qualification.fr.md)

> **Historical scope.** This snapshot covers 12 documented cases and nine families requiring qualification. For later campaigns, see the [campaign methodology](../../campaigns/METHODOLOGY.md).

**Purpose.** Evaluate what Swarm-Lite, the lightweight development kit, can anticipate, prevent or diagnose in an orchestration workflow. Keep retrospective entries, synthetic scenarios, test runs and independent incidents distinct. The corpus contains **12 documented historical cases and nine families that still need qualification**, not 21 validated fixes or an exhaustive inventory. Source code is available under PolyForm Noncommercial 1.0.0. The [reference snapshot](https://github.com/mo0ogly/swarm-lite/commit/6c7a781b24d0753d9fe9932694cc174f82b736399f1135edd6f47e9a56deeca0) and its [frozen test map (FR)](https://github.com/mo0ogly/swarm-lite/blob/6c7a781b24d0753d9fe9932694cc174f82b736399f1135edd6f47e9a56deeca0/docs/test-map.fr.md) distinguish 35 product tests, five synthetic contracts, 57 Linux lab tests and seven demo checks. The four pairs are case comparisons, not four extra independent tests. The [reference CI run](https://github.com/mo0ogly/swarm-lite/actions/runs/49989866476) is infrastructure for offline repetition, not independent validation or proof of an external effect. This page proposes a method; results are in the two campaign reports.

## Three questions and six familiar situations

1. **Can work resume?** A build is paused, but source review is still possible. When a task becomes ready, separate local resumption, a reminder and the first action actually observed. [Magentic-One](https://arxiv.org/abs/2411.04468), §4.1, illustrates a coordinator that maintains the plan and chooses who takes over. It does not show that Swarm can restart a stopped thread or that these pauses are a model problem. For an original worker who returns late, [Chubby](https://research.google/pubs/the-chubby-lock-service-for-loosely-coupled-distributed-systems/), §2.4, motivates checking a generation number at the receiving end. This is neither a shipped feature nor a guarantee if the receiver does not check it.
2. **Is the action still authorized?** An approval covered Monday's document, not Tuesday's. A matching display name or a restored copy does not confer authority. [NIST SP 800-207](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-207.pdf), §§2–3, distinguishes identity, policy decision and enforcement. A refusal in a test database does not prove that the policy is enforced on a live service. After a claim, the kit does not revoke an effect already in flight.
3. **What actually happened?** “Sent”, “received” and “applied” make different claims. An external effect needs observation independent of the tool that requested it. A receipt that already exists cannot have been caused by a later Stop event. [Lamport](https://lamport.org/pubs/time-clocks.pdf) motivates causal links over comparing timestamps on different machines. [PROV-DM](https://www.w3.org/TR/prov-dm/) describes provenance relationships without authenticating them. The [Sagas](https://www.cs.princeton.edu/techreports/1987/070.pdf) model illustrates explicit compensation after a later step fails, not erasure of the past. Swarm-Lite does not trigger compensation.

[MAST, NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/b1041e52d3be19f0a9bc491657488e4a-Abstract-Datasets_and_Benchmarks_Track.html) offers a comparison across specification, misalignment and verification/termination. Its categories are not the same as ours and do not validate any control in this kit.

## Which component does what?

A *rule* is a written instruction; it actually prevents an action only when the action passes through a mechanism that enforces the rule. A *skill* is a procedure an assistant can consult: APEX structures the plan and scope, reprise-mandat reviews what remains permissible given the mandate and evidence, and AnchorOps provides read-only diagnosis. A *hook* is a point where a host event can call code such as a Python script, not a source of authority or a scheduler. Scripts perform deterministic checks within their limited scope. [AnchorOpt v1](https://arxiv.org/abs/2612.25069v1), Sun et al., §3, combines a point of intervention, a signal, a policy and an operator. Its BFCL Agent Memory and AppWorld results do not test AnchorOps or the 21 cases. AnchorOps is a separate diagnostic method, not a reimplementation.

```mermaid
flowchart LR
  H["Human · defines result and approval"] --> C["Coordinator · reviews plan and decides next step"]
  R["Project rules"] -. "guide" .-> C
  A["APEX · scopes plan and criteria"] -. "guides" .-> C
  M["reprise-mandat · checks authority, state and receipt"] -. "guides" .-> C
  M -. "ambiguous incident" .-> D["AnchorOps · read-only diagnosis"]
  W["Host · start or end event"] --> K["Optional hook · call point"]
  K --> P["Python · passive profile or separate lab"]
  P --> T["Observed trace, refusal or bounded signal"]
  D -. "examines" .-> T
  C --> L["Local controller · approval, claim, declared receipt"]
  L --> T
  T -. "informs without restarting" .-> C
  E["Effect outside the kit"] -. "requires independent evidence" .-> C
```

**Compatibility.** The offline CLI uses Python 3.10+ and its standard library; it calls no language model. The test map covers Ubuntu, macOS and Windows with two Python versions. The two passive Codex and Claude Code hook examples are tested by local replay, not validated in native clients. The separate Linux continuity lab uses a disposable ledger and signals only within an active turn. Cloning the repo installs no skills. Do not infer support for another client or model from these checks.

## Case index: the independent observation each case needs

| ID | Main question | Evidence to document, not a result |
|---|---|---|
| H01 | Resume | B ready after the last Stop; distinguish readiness from a first action |
| H02 | Resume | Four signals; count requests, claims and effects separately |
| P01 | Resume | Two simultaneous claims; local exclusivity, not a business effect |
| D01 | Resume | Independent review despite a paused build; do not report a test run |
| P0-01 | Resume | No Stop; establish a first action or elapsed limit without a false success |
| P0-02 | Resume | No graph dependency, but a reserved shared resource |
| P1-06 | Resume | Original worker returns after reassignment; only one generation eligible |
| H05 | Authority | Revocation before claim and stale revision; separate post-claim interval |
| H06 | Authority | Valid intermediate receipt, no final approval |
| P02 | Authority | Revoked authority calls for refusal; an unknown effect calls for abstention |
| P0-03 | Authority | Withdrawal in flight and unattributable effect; neither blind replay nor false retroactive refusal |
| P0-04 | Authority | Restored old state; independent evidence and current authority |
| P0-05 | Authority | Same display name, different stable identity or workspace |
| H03 | Evidence | Lost acknowledgement; preserve the same canonical receipt without re-execution |
| H04 | Evidence | Unknown effect; neither blindly resume nor release dependent work |
| P03 | Evidence | Valid-looking declared receipt without an independent observation of the external state |
| D02 | Evidence | Receipt causally precedes Stop; reject the reversed explanation |
| D03 | Evidence | Current reminder consumed, receipt tied to an earlier revision |
| P1-07 | Evidence | Old trace with a new reader; reject unsupported schema without implicit migration |
| P1-08 | Evidence | Progress claims conflict with state; keep it unknown and seek corroboration |
| P1-09 | Evidence | Partial effect; authorize and verify compensation separately |

## Proposed protocol for a future independent study

These are recommendations. The two campaigns described here exercise local decisions and synthetic contracts. They do not measure elapsed time, compare language models, or demonstrate a statistical gain.

- Use one Markdown file per campaign and a stable index. Define the manifest before execution: commit, fixture and oracle fingerprints, Python and OS versions, command, preconditions, variants, seeds, thresholds and claim level. Archive sanitized results and exclusion counts without tokens, real accounts or private logs. Label findings as historical, validated on the offline product, paper model/fixture, or not evaluated.
- **A** is an explicit comparator (for example, “ready ⇒ claim locally”), not a human agent or a competing product. **B** is the exact product control or an identified simulator. Pair states and permutations across arms, randomize arm order and keep timing controlled. Repeat independent episodes rather than lines from one log; use barriers or an injected clock for concurrent orders. One possible starting point is 30 episodes per stochastic pair to detect large differences, all bounded permutations for deterministic cases, and a validation batch on cases not used for tuning.
- Set an oracle beforehand from independent facts: fixture mandate, causal trace or receipt from a simulated destination. Do not let the product generate its own oracle. Include an allowed case and a refusal for each control, including false refusals. In a disposable copy, invert an expected result or disable the control to check whether the test spots the mismatch. Distinguish justified progress from safety achieved by blocking everything.
- Report false admissions, false refusals, correctly unknown outcomes, time to diagnosis and, when observable, the exact effect. Publish A/B discordances and denominators. For a prespecified comparison, consider exact McNemar or episode-level paired bootstrap intervals. Group dependent samples rather than inflating the sample size. Zero failures is not zero risk: after zero in 30 independent episodes under one setup, the approximate one-sided 95% upper bound is 9.5%. That does not apply to 30 identical replays. The 21 exploratory entries do not justify 21 superiority claims; confirm separately or adjust for multiple comparisons.
- For any attribution to a language model, start with **model and route unverified** for old traces. A UI badge, quota entry or assistant text cannot prove the model actually served, let alone the cause. A future benign, separately authorized study should record the provider's returned model identifier, version and route if exposed, host, simulated permissions, parameters and seed where available, initial prompt, input envelope and run ID. Hold host and policy constant on the same corpus before crossing control-on and control-off; blind evaluators to the arms. No paid invocation or GPT‑6.3 Astra conclusion is part of this document.

## Six candidate improvements, in priority order

1. **First-action receipt**, distinct from plan/readiness, delivery and effect. Verify that a signal alone cannot produce it.
2. **Missing-evidence card** for the coordinator: state, reason, expected object, who or what can attest it, and limit. Measure misrouting and time to diagnosis.
3. **Matched mandate test:** alter only what distinguishes a permissible request from a different revision or identity. Similar wording does not confer approval.
4. **Separate simulated evidence source:** compare ledger alone with independent observation, keep the claimant from writing to the witness channel and check false positives.
5. **Metamorphic cases and combined loss:** reorder the trace and exercise duplicates, stale receipts and consecutive failures. An unrelated order must not yield success.
6. **Dated compatibility map** for every test and profile: label as replayed, tested in a native client, or not evaluated; reproduce without changing a live system.

CI can repeat stable isolated checks. Integration with a real host needs its own protocol; running a check in CI does not make field observations independent.
