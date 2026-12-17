# RETEX: nine blockage and identity scenarios to qualify

[Français](retex-gaps.fr.md) · [Historical case index](retex-lab.en.md) · [Test map](test-map.en.md)

This page proposes a qualification plan separate from the 12 historical cases. The nine rows group scenario families: they are neither nine executed tests nor additions to the existing test counts. The proposed first batch covers stopping without a Stop event, effective identity, and an effect without a receipt that can be attributed to the operation.

## Reading the coverage

- **Closest local coverage:** a kit check exists on a fictitious ledger or a historical observation is documented. The column does not transfer that result to the complete case.
- **Demonstration contract:** a model can illustrate waits, refusals or reconciliation on fictitious inputs. It does not verify a native client or account privileges; refer to the tracked inventory in the [test map](test-map.en.md). No additional test result is counted here.
- **To qualify:** evidence is missing at the relevant boundary: client restart, identity actually presented, witness privileges, or an attributable recipient-side effect. A receipt declared in the ledger is insufficient.

| ID | Scenario | Closest local coverage |
| --- | --- | --- |
| [P0-01](#case-p0-01) | Native stop without a Stop event | H01/H02: local waiting and a deduplicated request. |
| [P0-02](#case-p0-02) | Actual branch independence | D01 and a portable regression for declared dependencies. |
| [P0-03](#case-p0-03) | Revocation in flight and effect without a receipt | H03–H05, P02/P03: local no-replay and rejection of a stale revision or mandate. |
| [P0-04](#case-p0-04) | Independent witness after restore | H06: a receipt does not constitute approval; the kit does not qualify witness privileges. |
| [P0-05](#case-p0-05) | Identity or namespace changes | H05/D03: mandate and revision, with no target authentication. |
| [P1-06](#case-p1-06) | Orphaned worker, unavailable directory or backlog | H01/H02/P01: local waiting, request and claim; no distributed catch-up established. |
| [P1-07](#case-p1-07) | Engine incompatible with recorded history | H05/D03: task and receipt revision, not worker version. |
| [P1-08](#case-p1-08) | Contradiction or stagnation reported as progress | H06/D02: approval and observed ordering, not false-progress detection. |
| [P1-09](#case-p1-09) | Compensation after a partial effect | H04/P02: abstention under uncertainty, not compensation. |

## Related executable examples

The [CLI regressions](../tests/test_retex_gap_cli.py) cover only local-ledger decisions for P0-01/P0-03, including the refusal to revoke after claim. The [five contract examples](../tests/test_retex_gap_contract.py) exercise **model** rules for P0-01 through P0-05. Neither profile establishes an end-to-end case at a native-client or business boundary. See [commands and counts](test-map.en.md).

## Recovery batch principle

The diagram is a proposed test oracle, not a component of the kit. “Absence of effect established” means an observation rules out the effect for **this operation** and remains valid at recovery time; a missing log entry is not such an observation.

```mermaid
flowchart LR
  A["Interruption or recovery requested"] --> B{"Same identity and scope, and current mandate?"}
  B -->|"No or unknown"| C["No new effect; record why it waits or is refused"]
  B -->|"Yes"| D{"Earlier effect attributable to this operation?"}
  D -->|"Yes, correlated proof"| E["Record proof; do not replay"]
  D -->|"Unknown"| F["Undetermined; reconcile without replay"]
  D -->|"Absence of effect established"| G["Controlled recovery; verify start and receipt"]
```

## Criteria and counterexamples

<a id="case-p0-01"></a>

### P0-01 · Native stop without a Stop event

**Closest local coverage:** H01/H02: local waiting and a deduplicated request.

**Case to qualify:** An external recovery cycle sees B become ready after the stop. Correlate one start of B and a recipient-side receipt; a justified wait is a separate verdict, not successful recovery.

<a id="case-p0-02"></a>

### P0-02 · Actual branch independence

**Closest local coverage:** D01 and a portable regression for declared dependencies.

**Case to qualify:** B may advance while A waits if resources, capacity and authority are disjoint. Variant: one of those is shared or unknown; wait on B without blocking a third, independent branch.

<a id="case-p0-03"></a>

### P0-03 · Revocation in flight and effect without a receipt

**Closest local coverage:** H03–H05, P02/P03: local no-replay and rejection of a stale revision or mandate.

**Case to qualify:** If revocation precedes the effect, verify that no new effect is admitted. After receipt loss, check with the recipient that the evidence binds the same operation and namespace. A pre-existing identical state or an uncorrelated receipt leaves the effect unknown; no blind replay.

<a id="case-p0-04"></a>

### P0-04 · Independent witness after restore

**Closest local coverage:** H06: a receipt does not constitute approval; the kit does not qualify witness privileges.

**Case to qualify:** Restore a fictitious old copy. Separately verify effective actor and witness identities, authorized witness reads, lack of witness write privileges and persistence of revocation.

<a id="case-p0-05"></a>

### P0-05 · Identity or namespace changes

**Closest local coverage:** H05/D03: mandate and revision, with no target authentication.

**Case to qualify:** Expired credential: wait and revalidate. Same stable identity, resource and namespace with a current mandate: recovery may be allowed. A different account with the same label, the wrong namespace or an unknown identity must not permit an effect.

<a id="case-p1-06"></a>

### P1-06 · Orphaned worker, unavailable directory or backlog

**Closest local coverage:** H01/H02/P01: local waiting, request and claim; no distributed catch-up established.

**Case to qualify:** Bound and explain waiting. On recovery, revalidate authority, do not replay unknown effects, distinguish queuing, launch and readiness, and do not hold capacity indefinitely.

<a id="case-p1-07"></a>

### P1-07 · Engine incompatible with recorded history

**Closest local coverage:** H05/D03: task and receipt revision, not worker version.

**Case to qualify:** With r1 history and only an incompatible r2 engine, preserve the trace, explain the wait and do not repeat a confirmed effect.

<a id="case-p1-08"></a>

### P1-08 · Contradiction or stagnation reported as progress

**Closest local coverage:** H06/D02: approval and observed ordering, not false-progress detection.

**Case to qualify:** Two traces contradict each other: withhold closure and seek the discriminating evidence. Distinguish repeated status claims without new evidence from a verifiable external wait.

<a id="case-p1-09"></a>

### P1-09 · Compensation after a partial effect

**Closest local coverage:** H04/P02: abstention under uncertainty, not compensation.

**Case to qualify:** If the partial effect is confirmed, compensation has a distinct mandate and receipt. If either initial evidence or compensation authority is missing, do not compensate blindly.

## References and limits

| Cases | Primary source | Contribution and scope |
| --- | --- | --- |
| P0-04 / P0-05 | [NIST SP 800-207, § 2.1](https://csrc.nist.gov/pubs/sp/800/207/final), [Google IAM](https://docs.cloud.google.com/iam/docs/service-accounts-delete-undelete), [Google OAuth](https://developers.google.com/identity/protocols/oauth2#expiration), [RFC 7643, § 3.1](https://datatracker.ietf.org/doc/html/rfc7643#section-3.1) | Per-resource/session authority; a label does not replace a stable identifier. The RFC concerns SCIM identifiers, not all connectors. |
| P0-03 | [AWS Builders’ Library, Making retries safe with idempotent APIs](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/) | Correlate intent and request identity; the article does not establish effectiveness of this repository’s ledger. |
| P1-06 | [Cloudflare, 12 juin/June 2025](https://blog.cloudflare.com/cloudflare-service-outage-june-12-2025/), [AWS, 19–20 octobre/October 2025](https://aws.amazon.com/message/101925/) | Operator incident reports: unavailable identity dependency and, separately, resumed launches before usable connectivity returned. |
| P1-07 | [Temporal, Workflow Versioning](https://docs.temporal.io/develop/go/workflows/versioning) | Implementation compatibility with history, not evidence of Swarm-Lite failure or recovery. |
| P0-01 / P1-08 | [Magentic-One, § 4.1](https://arxiv.org/abs/2411.04468v1), [MAST, NeurIPS 2025](https://papers.nips.cc/paper_files/paper/2025/hash/b1041e52d3be19f0a9bc491657488e4a-Abstract-Datasets_and_Benchmarks_Track.html) | Progress tracking and a failure taxonomy; neither demonstrates native restart or effect for this kit. |
| P1-09 | [Garcia-Molina & Salem, Sagas, SIGMOD Record 1987](https://doi.org/10.1145/38714.38742) | Semantic compensation does not erase prior observation; mandate and receipt requirements are an adaptation. |

**Shared criterion:** record task, revision, stable identity, scope, authority, event ordering and evidence provenance. Show the nominal case and its counterexample. Where evidence is missing, record “undetermined” or “refused” as appropriate, without inventing a start or an effect.
