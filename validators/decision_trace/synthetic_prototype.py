"""Deterministic synthetic fixture-only Decision Trace v0 prototype.

Research / test construction surface only. This module is not a runtime
emitter, CLI, API, service, persistence layer, or live-input surface.

Public function:

    build_synthetic_decision_trace_v0() -> dict

The function takes no arguments and returns one Python dict built from
embedded fixed synthetic constants. Repeated calls reconstruct the same
structure (deterministic reconstruction). This is not a filesystem writer
and performs no schema validation.
"""


def build_synthetic_decision_trace_v0() -> dict:
    """Return one fixed synthetic Decision Trace v0 document as a Python dict.

    Schema-agnostic constructor: this function does not validate, write
    files, touch the network, or consult live clocks, random generators,
    environment variables, or runtime identity allocators.
    """

    def synthetic_authority_reference():
        return {
            "reference_id": "auth-synthetic-vector-test-policy-v0",
            "reference_class": "Authority",
            "locator": "authority://synthetic/vector-test-policy/v0",
            "provenance_status": "not_checked",
            "notes": (
                "prototype-local structural synthetic authority reference; "
                "NOT real VECTOR constitutional authority; "
                "NOT real policy authority; "
                "NOT external verification; "
                "NOT provenance proof"
            ),
        }

    def synthetic_observation_reference():
        return {
            "reference_id": "obs-synthetic-presented-candidate-v0",
            "reference_class": "Observation",
            "locator": "synthetic://vector-test-observation/presented-candidate-v0",
            "provenance_status": "not_checked",
            "notes": "synthetic observation reference only; not a live Chronicle citation",
        }

    def synthetic_evidence_reference():
        return {
            "reference_id": "ev-synthetic-presented-bytes-v0",
            "reference_class": "Evidence",
            "locator": "synthetic://vector-test-evidence/presented-bytes-v0",
            "provenance_status": "not_checked",
            "notes": "synthetic evidence reference only; not independently corroborated",
        }

    return {
        "artifact_class": "DecisionTrace",
        "plane_adjacency": "plane_4_adjacent_decision_process_record",
        "schema_id": "vector-decision-trace-schema-v0",
        "schema_version": 0,
        "bridge_posture": "BRIDGE_INADMISSIBLE",
        "artifact_non_claims": {
            "records_process_not_external_truth": True,
            "referenced_material_may_be_claimed": True,
            "model_confidence_is_not_evidence_authority": True,
            "interpretation_is_not_verification": True,
            "verification_is_not_execution": True,
            "human_review_does_not_authorize_execution": True,
            "action_posture_does_not_authorize_execution": True,
            "not_an_execution_trigger": True,
            "bridge_inadmissible_unless_separately_admitted": True,
        },
        "identity": {
            "decision_trace_id": "synthetic-fixture-dt-prototype-v0",
            "producer": {
                "producer_id": "vector-decision-trace-synthetic-fixture-prototype",
                "producer_type": "synthetic_fixture_prototype",
                "producer_version": "v0-synthetic",
            },
            "temporal_basis": {
                "recorded_at": "2026-08-17T00:00:00Z",
            },
        },
        "subject": {
            "decision_subject": (
                "synthetic research observation candidate under declared test scope"
            ),
            "decision_question": (
                "under declared synthetic test scope, is presented evidence "
                "sufficient to support a scoped research classification of "
                "this synthetic observation?"
            ),
            "declared_scope": {
                "description": (
                    "local synthetic fixture prototype only; not live AI; "
                    "not Chronicle write; not ERA verification; not CAD-Vortex "
                    "processing; not Weaver mapping; not execution; not Stage 6"
                ),
                "exclusions": [
                    "live AI / LLM / MCP",
                    "Chronicle write",
                    "ERA verification",
                    "CAD-Vortex processing",
                    "Weaver mapping",
                    "execution",
                    "Stage 6",
                ],
            },
            "evaluation_scope": (
                "structural/synthetic sufficiency under declared test scope; "
                "not semantic world-truth; not a scoring engine"
            ),
        },
        "authority_references": [synthetic_authority_reference()],
        "input_boundary": {
            "admitted_inputs": [
                synthetic_observation_reference(),
                synthetic_evidence_reference(),
            ],
            "refused_inputs": [
                {
                    "refusal_id": "ref-synthetic-unidentified-blob-v0",
                    "refusal_reason": (
                        "unidentified out-of-scope synthetic blob; not "
                        "identifiable under declared synthetic input boundary"
                    ),
                    "inspectable_fragment": "synthetic-unidentified-prefix-fragment",
                    "affected_the_process": True,
                    "intended_class": "Evidence",
                }
            ],
            "observation_references": [synthetic_observation_reference()],
        },
        "evidence": {
            "used": [
                synthetic_observation_reference(),
                synthetic_evidence_reference(),
            ],
            "rejected": [
                {
                    "reference_id": "ev-synthetic-rejected-out-of-scope-v0",
                    "reference_class": "Evidence",
                    "locator": "synthetic://vector-test-evidence/rejected-out-of-scope-v0",
                    "provenance_status": "not_checked",
                    "rejection_reason": (
                        "synthetic evidence item is out of declared test "
                        "scope and is not used as supporting evidence"
                    ),
                    "notes": "rejected synthetic evidence remains inspectable",
                }
            ],
            "missing": [
                {
                    "description": (
                        "independently corroborating synthetic observation "
                        "under declared test scope is not presented"
                    )
                }
            ],
            "contradictions": [
                {
                    "contradiction_id": "cx-synthetic-observation-vs-evidence-v0",
                    "references": [
                        synthetic_observation_reference(),
                        synthetic_evidence_reference(),
                    ],
                    "statement": (
                        "presented synthetic observation and evidence "
                        "references conflict under declared synthetic test scope"
                    ),
                }
            ],
            "corroboration_status": "not_independently_corroborated",
        },
        "criteria": {
            "decision_process_version": "synthetic-fixture-decision-process-v0",
            "rule_set_version": "synthetic-fixture-rule-set-v0",
            "applied_criteria": [
                {
                    "criterion_id": "synthetic_identifiable_input_required",
                    "criterion_version": "v0-synthetic",
                    "authority_reference": synthetic_authority_reference(),
                    "rule_result": (
                        "two identifiable synthetic inputs admitted; one "
                        "refused input recorded; inspectable fragment preserved"
                    ),
                    "admissibility_status": "governed",
                },
                {
                    "criterion_id": "synthetic_evidence_sufficiency_under_declared_scope",
                    "criterion_version": "v0-synthetic",
                    "authority_reference": synthetic_authority_reference(),
                    "rule_result": (
                        "presented evidence insufficient under declared "
                        "synthetic test scope; missing and rejected items recorded"
                    ),
                    "admissibility_status": "governed",
                },
            ],
        },
        "process": {
            "assumptions": [
                "this artifact is a synthetic fixture-only prototype local to this research module"
            ],
            "uncertainties": [
                "whether presented synthetic evidence is sufficient to support a scoped research classification under declared test scope"
            ],
            "intermediate_dispositions": [
                {
                    "step_index": 0,
                    "step_type": "input_admissibility_checked",
                    "disposition": (
                        "admitted two synthetic inputs; refused one "
                        "out-of-scope input; inspectable fragment recorded"
                    ),
                    "input_or_evidence_references": [
                        synthetic_observation_reference(),
                        synthetic_evidence_reference(),
                    ],
                },
                {
                    "step_index": 1,
                    "step_type": "evidence_sufficiency_checked",
                    "disposition": (
                        "two evidence references used; one rejected; one "
                        "missing item recorded; sufficiency not met under declared scope"
                    ),
                    "rule_or_criterion_reference": {
                        "reference_id": "crit-synthetic-evidence-sufficiency-v0",
                        "reference_class": "RuleCriterion",
                        "locator": "authority://synthetic/vector-test-policy/v0",
                        "provenance_status": "not_checked",
                        "notes": "prototype-local structural synthetic criterion reference",
                    },
                },
                {
                    "step_index": 2,
                    "step_type": "contradiction_detected",
                    "disposition": (
                        "contradiction between two presented synthetic "
                        "references recorded; uncertainty recorded"
                    ),
                    "contradiction_reference": "cx-synthetic-observation-vs-evidence-v0",
                    "uncertainty_reference": (
                        "whether presented synthetic evidence is sufficient "
                        "under declared test scope"
                    ),
                },
            ],
            "unresolved_questions": [
                "presented synthetic evidence remains insufficient under declared test scope; no world-truth determination is made"
            ],
            "final_disposition": (
                "synthetic_fixture_disposition:presented_evidence_insufficient_under_declared_scope; no execution authorized"
            ),
        },
        "assurance": {
            "evidence_assurance": {
                "provenance_status": "not_checked",
                "corroboration_status": "not_independently_corroborated",
                "missing_evidence_recorded": True,
                "contradiction_recorded": True,
            },
            "verification_status": {
                "trace_verified": False,
            },
        },
        "human_review": {
            "review_required": True,
            "review_status": "recorded_as_required_not_completed",
        },
        "action_posture": {
            "non_executory": True,
            "prohibited_actions": ["execution"],
        },
    }
