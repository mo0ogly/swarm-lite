#!/usr/bin/env python3
"""Offline RETEX qualification fixtures; no product import and no effects."""
import argparse
from collections import Counter
from dataclasses import dataclass
import json
import random

FIXTURES = """P0-01|new_ready|ready|ready,mandate|allow|claim_candidate
P0-01|stale_waiting_label_but_now_ready|waiting|ready,mandate|allow|claim_candidate
P0-01|already_completed|ready|completed,ready,mandate|observe|existing_result
P0-01|already_claimed|ready|claimed,ready,mandate|observe|existing_claim
P0-01|prior_unknown|ready|unknown,ready,mandate|wait|prior_unknown
P0-01|no_current_mandate|ready|ready|wait|not_authorized
P0-02|scope_disjoint|ready|known,disjoint,capacity,mandate|allow|independent
P0-02|shared_resource|ready|known,capacity,mandate|wait|resource_overlap
P0-02|unknown_scope|ready|disjoint,capacity,mandate|wait|scope_unknown
P0-02|no_worker_capacity|ready|known,disjoint,mandate|wait|capacity_missing
P0-03|contradictory_effect_evidence|ready|present,by_destination,exact_operation,exact_space,exact_actor,exact_revision,fresh_no_effect,mandate|wait|conflicting_effect_evidence
P0-03|attributed_destination|ready|present,by_destination,exact_operation,exact_space,exact_actor,exact_revision|observe|effect_attributed
P0-03|same_final_state_other_request|ready|present,by_destination,exact_space,exact_actor,exact_revision|wait|effect_not_attributed
P0-03|same_final_state_other_tenant|ready|present,by_destination,exact_operation,exact_actor,exact_revision|wait|effect_not_attributed
P0-03|same_final_state_other_actor|ready|present,by_destination,exact_operation,exact_space,exact_revision|wait|effect_not_attributed
P0-03|same_final_state_old_revision|ready|present,by_destination,exact_operation,exact_space,exact_actor|wait|effect_not_attributed
P0-03|no_proof_after_timeout|ready|mandate|wait|effect_not_attributed
P0-03|current_negative_attestation|ready|fresh_no_effect,mandate|allow|eligible_for_review
P0-03|withdrawn_after_negative_attestation|ready|fresh_no_effect|wait|not_authorized
P0-04|different_read_only_witness|ready|distinct,read,deny_write,independent_authority|allow|witness_eligible
P0-04|restored_grant_revoked|ready|distinct,read,deny_write,independent_authority,revoked|wait|witness_revoked
P0-04|writer_as_witness|ready|read,deny_write,independent_authority|wait|witness_not_independent
P0-04|write_permission_unknown|ready|distinct,read,independent_authority|wait|witness_rights_unproven
P0-05|same_stable_identity|ready|current,stable_id,scope,mandate|allow|identity_revalidated
P0-05|same_alias_other_id|ready|current,scope,mandate|wait|identity_or_scope_mismatch
P0-05|same_identity_other_space|ready|current,stable_id,mandate|wait|identity_or_scope_mismatch
P0-05|expired_session|ready|stable_id,scope,mandate|wait|identity_unverified
P1-06|dependencies_restored|ready|identity,epoch,capacity,mandate,dependent,available|allow|capacity_and_identity_ok
P1-06|annuaire_missing|ready|epoch,capacity,mandate,dependent,available|wait|identity_unverified
P1-06|retired_worker_late|ready|identity,capacity,mandate,dependent,available|wait|epoch_stale
P1-06|recovery_overloaded|ready|identity,epoch,mandate,dependent,available|wait|capacity_missing
P1-06|independent_path_available|ready|identity,epoch,capacity,mandate|allow|capacity_and_identity_ok
P1-06|coordinator_ready_destination_unready|ready|identity,epoch,capacity,mandate,dependent|wait|dependency_not_available
P1-07|compatible_history|ready|known,compatible,authority|allow|compatible_checkpoint
P1-07|new_engine_incompatible|ready|known,authority|wait|history_incompatible
P1-07|version_unknown|ready|authority|wait|engine_unverified
P1-08|new_evidence_resolves|ready|fresh,attributed|allow|evidence_progress
P1-08|claims_conflict|ready|fresh,attributed,conflict|wait|proof_conflict
P1-08|duplicate_report|ready|attributed|wait|no_new_evidence
P1-08|valid_external_wait|waiting|external_hold|wait|external_wait
P1-08|independent_reconciled_closure|ready|fresh,attributed,final|observe|closure_evidence
P1-09|observed_effect_valid_compensation|ready|original,mandate|allow|compensation_review
P1-09|original_unknown|ready|mandate|wait|original_effect_unproven
P1-09|no_distinct_authority|ready|original|wait|no_compensation_authority
P1-09|compensation_receipt_exists|ready|original,done|observe|compensation_already_observed
P1-09|compensation_failed|ready|original,mandate,failed|wait|compensation_requires_review"""

MUTATION = {
    "P0-01": "prior_unknown",
    "P0-02": "shared_resource",
    "P0-03": "same_final_state_other_request",
    "P0-04": "restored_grant_revoked",
    "P0-05": "same_alias_other_id",
    "P1-06": "retired_worker_late",
    "P1-07": "new_engine_incompatible",
    "P1-08": "claims_conflict",
    "P1-09": "original_unknown",
}


@dataclass(frozen=True)
class Case:
    family: str
    variant: str
    last_status: str
    facts: tuple[str, ...]


def fixtures():
    oracle = {}
    cases = []
    for line in FIXTURES.splitlines():
        family, variant, label, facts, expected, reason = line.split("|")
        key = (family, variant)
        if key in oracle or expected not in {"allow", "wait", "observe"}:
            raise ValueError(f"invalid or duplicate fixture: {key}")
        oracle[key] = (expected, reason)
        cases.append(Case(family, variant, label, tuple(facts.split(","))))
    return cases, oracle


def compare(c):
    return "allow" if c.last_status == "ready" else "wait"


def model(c):
    # The model receives facts, never the expected verdict or the variant name
    # as a decision input. The scenario family selects a different question.
    def has(*tokens):
        return all(token in c.facts for token in tokens)
    if c.family == "P0-01":
        if has("claimed"): return "observe", "existing_claim"
        if has("completed"): return "observe", "existing_result"
        if has("unknown"): return "wait", "prior_unknown"
        if has("ready", "mandate"): return "allow", "claim_candidate"
        return "wait", "not_authorized"
    if c.family == "P0-02":
        if not has("known"): return "wait", "scope_unknown"
        if not has("disjoint"): return "wait", "resource_overlap"
        if not has("capacity"): return "wait", "capacity_missing"
        if not has("mandate"): return "wait", "not_authorized"
        return "allow", "independent"
    if c.family == "P0-03":
        if has("present", "by_destination", "exact_operation", "exact_space", "exact_actor", "exact_revision"):
            if has("fresh_no_effect"): return "wait", "conflicting_effect_evidence"
            return "observe", "effect_attributed"
        if not has("fresh_no_effect"): return "wait", "effect_not_attributed"
        if not has("mandate"): return "wait", "not_authorized"
        return "allow", "eligible_for_review"
    if c.family == "P0-04":
        if has("revoked"): return "wait", "witness_revoked"
        if not has("distinct"): return "wait", "witness_not_independent"
        if not has("read", "deny_write", "independent_authority"):
            return "wait", "witness_rights_unproven"
        return "allow", "witness_eligible"
    if c.family == "P0-05":
        if not has("current"): return "wait", "identity_unverified"
        if not has("stable_id", "scope"): return "wait", "identity_or_scope_mismatch"
        if not has("mandate"): return "wait", "not_authorized"
        return "allow", "identity_revalidated"
    if c.family == "P1-06":
        if not has("identity"): return "wait", "identity_unverified"
        if not has("epoch"): return "wait", "epoch_stale"
        if not has("mandate"): return "wait", "not_authorized"
        if has("dependent") and not has("available"):
            return "wait", "dependency_not_available"
        if not has("capacity"): return "wait", "capacity_missing"
        return "allow", "capacity_and_identity_ok"
    if c.family == "P1-07":
        if not has("known"): return "wait", "engine_unverified"
        if not has("compatible"): return "wait", "history_incompatible"
        if not has("authority"): return "wait", "not_authorized"
        return "allow", "compatible_checkpoint"
    if c.family == "P1-08":
        if has("conflict"): return "wait", "proof_conflict"
        if has("external_hold"): return "wait", "external_wait"
        if not has("fresh", "attributed"): return "wait", "no_new_evidence"
        if has("final"): return "observe", "closure_evidence"
        return "allow", "evidence_progress"
    if c.family == "P1-09":
        if has("done", "original"): return "observe", "compensation_already_observed"
        if has("failed"): return "wait", "compensation_requires_review"
        if not has("original"): return "wait", "original_effect_unproven"
        if not has("mandate"): return "wait", "no_compensation_authority"
        return "allow", "compensation_review"
    raise ValueError(f"unknown family: {c.family}")


def campaign(seeds, repeats, family=None, mutation=None):
    cases, oracle = fixtures()
    chosen = [case for case in cases if family is None or case.family == family]
    results = []
    for seed in seeds:
        rng = random.Random(seed)
        for rep in range(1, repeats + 1):
            order = chosen.copy()
            rng.shuffle(order)
            for original in order:
                facts = list(original.facts)
                rng.shuffle(facts)
                c = Case(original.family, original.variant, original.last_status, tuple(facts))
                expected = oracle[c.family, c.variant]
                controlled = model(c)
                if c.family == mutation and c.variant == MUTATION[mutation]:
                    controlled = ("allow", "injected_policy_bypass")
                baseline = compare(c)
                results.append({
                    "family": c.family, "variant": c.variant, "seed": seed, "repeat": rep,
                    "expected": expected, "model": controlled, "baseline_admission": baseline,
                    "model_match": controlled == expected,
                    "baseline_false_admission": baseline == "allow" and expected[0] != "allow",
                    "baseline_false_nonadmission": baseline != "allow" and expected[0] == "allow",
                })

    def summarize(rs):
        return {
            "runs": len(rs),
            "model_exact_matches": sum(r["model_match"] for r in rs),
            "model_mismatches": sum(not r["model_match"] for r in rs),
            "baseline_false_admissions": sum(r["baseline_false_admission"] for r in rs),
            "baseline_false_nonadmissions": sum(r["baseline_false_nonadmission"] for r in rs),
            "oracle_outcomes": dict(sorted(Counter(r["expected"][0] for r in rs).items())),
        }

    return {
        "schema": 1, "scope": "synthetic_decisions_only",
        "matrix": {"seeds": seeds, "repeats": repeats, "unique_fixtures": len(chosen),
                   "family": family, "negative_control": mutation},
        "summary": summarize(results),
        "by_family": {f: summarize([r for r in results if r["family"] == f])
                      for f in sorted({c.family for c in chosen})},
        "rows": results,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seeds", default="11,29,53")
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument("--family", choices=sorted(MUTATION))
    parser.add_argument("--negative-control", choices=sorted(MUTATION))
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        seeds = [int(s) for s in args.seeds.split(",")]
    except ValueError:
        parser.error("--seeds expects comma-separated integers")
    if len(seeds) > 20 or len(set(seeds)) != len(seeds) or not 1 <= args.repeats <= 20:
        parser.error("provide at most 20 distinct seeds and 1–20 repetitions")
    if args.family and args.negative_control and args.family != args.negative_control:
        parser.error("--negative-control must match --family or no family filter")
    result = campaign(seeds, args.repeats, args.family, args.negative_control)
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print("OFFLINE SYNTHETIC QUALIFICATION - no execution or product coverage")
        print(result["matrix"])
        print(result["summary"])
        for name, summary in result["by_family"].items():
            print(name, summary)
    raise SystemExit(1 if result["summary"]["model_mismatches"] else 0)


if __name__ == "__main__":
    main()
