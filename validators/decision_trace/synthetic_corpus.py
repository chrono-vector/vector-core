"""Deterministic synthetic multi-scenario Decision Trace v0 corpus.

Research / test construction surface only. This module is not a runtime
emitter, CLI, API, service, persistence layer, live-input surface,
parameterized constructor, factory, or dispatcher.

Public functions:

    build_synthetic_corpus_sufficient_trace_v0() -> dict
    build_synthetic_corpus_insufficient_trace_v0() -> dict
    build_synthetic_corpus_conflict_trace_v0() -> dict
    build_synthetic_corpus_refusal_review_trace_v0() -> dict

Each function takes no arguments and returns one Python dict built from
embedded fixed synthetic constants. Repeated calls reconstruct the same
structure (deterministic reconstruction). This is not a filesystem writer
and performs no schema validation.
"""

_FIXED_RECORDED_AT = "2026-08-17T00:00:00Z"
_SYNTHETIC_AUTHORITY_LOCATOR = "authority://synthetic/vector-test-policy/v0"


def _synthetic_authority_reference():
    return {
        "reference_id": "auth-synthetic-vector-test-policy-v0",
        "reference_class": "Authority",
        "locator": _SYNTHETIC_AUTHORITY_LOCATOR,
        "provenance_status": "not_checked",
        "notes": (
            "prototype-local structural synthetic authority reference; "
            "NOT real VECTOR constitutional authority; "
            "NOT real policy authority; "
            "NOT external verification; "
            "NOT provenance proof"
        ),
    }


def _artifact_non_claims():
    return {
        "records_process_not_external_truth": True,
        "referenced_material_may_be_claimed": True,
        "model_confidence_is_not_evidence_authority": True,
        "interpretation_is_not_verification": True,
        "verification_is_not_execution": True,
        "human_review_does_not_authorize_execution": True,
        "action_posture_does_not_authorize_execution": True,
        "not_an_execution_trigger": True,
        "bridge_inadmissible_unless_separately_admitted": True,
    }


def _non_executory_action_posture():
    return {
        "non_executory": True,
        "prohibited_actions": ["execution"],
    }


def _synthetic_corpus_producer():
    return {
        "producer_id": "vector-decision-trace-synthetic-corpus",
        "producer_type": "synthetic_corpus_fixture",
        "producer_version": "v0-synthetic",
    }


def _declared_scope_exclusions():
    return [
        "live AI / LLM / MCP",
        "Chronicle write",
        "ERA verification",
        "CAD-Vortex processing",
        "Weaver mapping",
        "execution",
        "Stage 6",
    ]


def build_synthetic_corpus_sufficient_trace_v0() -> dict:
    """Return the sufficient synthetic corpus Decision Trace v0 document.

    Fixture-local internal consistency only. This is not approval,
    verification, external-world truth, or execution authorization.
    """

    def observation():
        return {
            "reference_id": "obs-synthetic-corpus-sufficient-observation-v0",
            "reference_class": "Observation",
            "locator": "synthetic://vector-test-observation/corpus-sufficient-v0",
            "provenance_status": "not_checked",
            "notes": "synthetic observation reference only; not a live Chronicle citation",
        }

    def evidence():
        return {
            "reference_id": "ev-synthetic-corpus-sufficient-bytes-v0",
            "reference_class": "Evidence",
            "locator": "synthetic://vector-test-evidence/corpus-sufficient-bytes-v0",
            "provenance_status": "not_checked",
            "notes": "synthetic evidence reference only; not independently corroborated",
        }

    return {
        "artifact_class": "DecisionTrace",
        "plane_adjacency": "plane_4_adjacent_decision_process_record",
        "schema_id": "vector-decision-trace-schema-v0",
        "schema_version": 0,
        "bridge_posture": "BRIDGE_INADMISSIBLE",
        "artifact_non_claims": _artifact_non_claims(),
        "identity": {
            "decision_trace_id": "synthetic-corpus-sufficient-v0",
            "producer": _synthetic_corpus_producer(),
            "temporal_basis": {
                "recorded_at": _FIXED_RECORDED_AT,
            },
        },
        "subject": {
            "decision_subject": (
                "synthetic corpus sufficient-fixture observation candidate "
                "under declared test scope"
            ),
            "decision_question": (
                "under declared synthetic corpus test scope, is presented "
                "fixture-local evidence internally sufficient for this "
                "synthetic fixture without claiming external-world truth?"
            ),
            "declared_scope": {
                "description": (
                    "local synthetic corpus fixture only; not live AI; "
                    "not Chronicle write; not ERA verification; not CAD-Vortex "
                    "processing; not Weaver mapping; not execution; not Stage 6"
                ),
                "exclusions": _declared_scope_exclusions(),
            },
            "evaluation_scope": (
                "fixture-local internal sufficiency under declared test scope; "
                "not semantic world-truth; not a scoring engine; not approval"
            ),
        },
        "authority_references": [_synthetic_authority_reference()],
        "input_boundary": {
            "admitted_inputs": [
                observation(),
                evidence(),
            ],
            "refused_inputs": [],
            "observation_references": [observation()],
        },
        "evidence": {
            "used": [
                observation(),
                evidence(),
            ],
            "rejected": [],
            "missing": [],
            "contradictions": [],
            "corroboration_status": (
                "synthetic_corpus_internally_consistent_not_independently_corroborated"
            ),
        },
        "criteria": {
            "decision_process_version": "synthetic-corpus-decision-process-v0",
            "rule_set_version": "synthetic-corpus-rule-set-v0",
            "applied_criteria": [
                {
                    "criterion_id": (
                        "synthetic_corpus_internal_sufficiency_under_declared_scope"
                    ),
                    "criterion_version": "v0-synthetic",
                    "authority_reference": _synthetic_authority_reference(),
                    "rule_result": (
                        "presented synthetic references are internally "
                        "sufficient for this fixture under declared scope; "
                        "fixture-local sufficiency is not external-world truth"
                    ),
                    "admissibility_status": "governed",
                }
            ],
        },
        "process": {
            "assumptions": [
                "this artifact is a synthetic corpus fixture local to this research module"
            ],
            "uncertainties": [
                "fixture-local sufficiency is not external-world truth"
            ],
            "intermediate_dispositions": [
                {
                    "step_index": 0,
                    "step_type": "input_admissibility_checked",
                    "disposition": (
                        "admitted two identifiable synthetic inputs; "
                        "no refused input recorded"
                    ),
                    "input_or_evidence_references": [
                        observation(),
                        evidence(),
                    ],
                },
                {
                    "step_index": 1,
                    "step_type": "evidence_sufficiency_checked",
                    "disposition": (
                        "two evidence references used; rejected and missing "
                        "arrays empty; fixture-local sufficiency recorded "
                        "without claiming external-world truth"
                    ),
                    "rule_or_criterion_reference": {
                        "reference_id": "crit-synthetic-corpus-internal-sufficiency-v0",
                        "reference_class": "RuleCriterion",
                        "locator": _SYNTHETIC_AUTHORITY_LOCATOR,
                        "provenance_status": "not_checked",
                        "notes": "prototype-local structural synthetic criterion reference",
                    },
                },
            ],
            "unresolved_questions": [
                "fixture-local sufficiency remains a synthetic-fixture result; "
                "no world-truth determination is made"
            ],
            "final_disposition": (
                "synthetic_corpus_disposition:sufficient_for_fixture; "
                "no execution authorized"
            ),
        },
        "assurance": {
            "evidence_assurance": {
                "provenance_status": "not_checked",
                "corroboration_status": (
                    "synthetic_corpus_internally_consistent_not_independently_corroborated"
                ),
                "missing_evidence_recorded": False,
                "contradiction_recorded": False,
            },
            "verification_status": {
                "trace_verified": False,
            },
        },
        "human_review": {
            "review_required": False,
        },
        "action_posture": _non_executory_action_posture(),
    }


def build_synthetic_corpus_insufficient_trace_v0() -> dict:
    """Return the insufficient synthetic corpus Decision Trace v0 document.

    Fixture-local insufficiency only. This is not a canonical
    INSUFFICIENT_EVIDENCE state and is not execution authorization.
    """

    def observation():
        return {
            "reference_id": "obs-synthetic-corpus-insufficient-observation-v0",
            "reference_class": "Observation",
            "locator": "synthetic://vector-test-observation/corpus-insufficient-v0",
            "provenance_status": "not_checked",
            "notes": "synthetic observation reference only; not a live Chronicle citation",
        }

    def limited_evidence():
        return {
            "reference_id": "ev-synthetic-corpus-insufficient-limited-bytes-v0",
            "reference_class": "Evidence",
            "locator": "synthetic://vector-test-evidence/corpus-insufficient-limited-bytes-v0",
            "provenance_status": "not_checked",
            "notes": "limited synthetic evidence reference only; not independently corroborated",
        }

    def rejected_evidence():
        return {
            "reference_id": "ev-synthetic-corpus-insufficient-rejected-v0",
            "reference_class": "Evidence",
            "locator": "synthetic://vector-test-evidence/corpus-insufficient-rejected-v0",
            "provenance_status": "not_checked",
            "rejection_reason": (
                "synthetic evidence item is out of declared test "
                "scope and is not used as supporting evidence"
            ),
            "notes": "rejected synthetic evidence remains inspectable",
        }

    return {
        "artifact_class": "DecisionTrace",
        "plane_adjacency": "plane_4_adjacent_decision_process_record",
        "schema_id": "vector-decision-trace-schema-v0",
        "schema_version": 0,
        "bridge_posture": "BRIDGE_INADMISSIBLE",
        "artifact_non_claims": _artifact_non_claims(),
        "identity": {
            "decision_trace_id": "synthetic-corpus-insufficient-v0",
            "producer": _synthetic_corpus_producer(),
            "temporal_basis": {
                "recorded_at": _FIXED_RECORDED_AT,
            },
        },
        "subject": {
            "decision_subject": (
                "synthetic corpus insufficient-fixture observation candidate "
                "under declared test scope"
            ),
            "decision_question": (
                "under declared synthetic corpus test scope, is presented "
                "limited evidence sufficient for this synthetic fixture?"
            ),
            "declared_scope": {
                "description": (
                    "local synthetic corpus fixture only; not live AI; "
                    "not Chronicle write; not ERA verification; not CAD-Vortex "
                    "processing; not Weaver mapping; not execution; not Stage 6"
                ),
                "exclusions": _declared_scope_exclusions(),
            },
            "evaluation_scope": (
                "fixture-local evidence sufficiency under declared test scope; "
                "not semantic world-truth; not a scoring engine"
            ),
        },
        "authority_references": [_synthetic_authority_reference()],
        "input_boundary": {
            "admitted_inputs": [
                observation(),
                limited_evidence(),
            ],
            "refused_inputs": [],
            "observation_references": [observation()],
        },
        "evidence": {
            "used": [
                observation(),
                limited_evidence(),
            ],
            "rejected": [rejected_evidence()],
            "missing": [
                {
                    "description": (
                        "independently corroborating synthetic observation "
                        "under declared test scope is not presented"
                    )
                }
            ],
            "contradictions": [],
            "corroboration_status": "not_independently_corroborated",
        },
        "criteria": {
            "decision_process_version": "synthetic-corpus-decision-process-v0",
            "rule_set_version": "synthetic-corpus-rule-set-v0",
            "applied_criteria": [
                {
                    "criterion_id": (
                        "synthetic_corpus_evidence_sufficiency_under_declared_scope"
                    ),
                    "criterion_version": "v0-synthetic",
                    "authority_reference": _synthetic_authority_reference(),
                    "rule_result": (
                        "presented evidence is insufficient for this fixture "
                        "under declared synthetic test scope; missing and "
                        "rejected items recorded"
                    ),
                    "admissibility_status": "governed",
                }
            ],
        },
        "process": {
            "assumptions": [
                "this artifact is a synthetic corpus fixture local to this research module"
            ],
            "uncertainties": [
                "missing independently corroborating synthetic observation "
                "leaves fixture-local sufficiency unresolved"
            ],
            "intermediate_dispositions": [
                {
                    "step_index": 0,
                    "step_type": "input_admissibility_checked",
                    "disposition": (
                        "admitted one synthetic observation and one limited "
                        "synthetic evidence reference; no refused input recorded"
                    ),
                    "input_or_evidence_references": [
                        observation(),
                        limited_evidence(),
                    ],
                },
                {
                    "step_index": 1,
                    "step_type": "evidence_sufficiency_checked",
                    "disposition": (
                        "two evidence references used; one rejected; one "
                        "missing item recorded; fixture-local sufficiency not met"
                    ),
                    "rule_or_criterion_reference": {
                        "reference_id": "crit-synthetic-corpus-evidence-sufficiency-v0",
                        "reference_class": "RuleCriterion",
                        "locator": _SYNTHETIC_AUTHORITY_LOCATOR,
                        "provenance_status": "not_checked",
                        "notes": "prototype-local structural synthetic criterion reference",
                    },
                },
            ],
            "unresolved_questions": [
                "presented synthetic evidence remains insufficient under "
                "declared test scope; no world-truth determination is made"
            ],
            "final_disposition": (
                "synthetic_corpus_disposition:insufficient_for_fixture; "
                "no execution authorized"
            ),
        },
        "assurance": {
            "evidence_assurance": {
                "provenance_status": "not_checked",
                "corroboration_status": "not_independently_corroborated",
                "missing_evidence_recorded": True,
                "contradiction_recorded": False,
            },
            "verification_status": {
                "trace_verified": False,
            },
        },
        "human_review": {
            "review_required": True,
            "review_status": "recorded_as_required_not_completed",
        },
        "action_posture": _non_executory_action_posture(),
    }


def build_synthetic_corpus_conflict_trace_v0() -> dict:
    """Return the conflict synthetic corpus Decision Trace v0 document.

    Material contradiction is the distinguishing axis. This is not a
    canonical HOLD or CONFLICT state and is not execution authorization.
    """

    def observation():
        return {
            "reference_id": "obs-synthetic-corpus-conflict-observation-v0",
            "reference_class": "Observation",
            "locator": "synthetic://vector-test-observation/corpus-conflict-v0",
            "provenance_status": "not_checked",
            "notes": "synthetic observation reference only; not a live Chronicle citation",
        }

    def conflicting_evidence():
        return {
            "reference_id": "ev-synthetic-corpus-conflict-evidence-v0",
            "reference_class": "Evidence",
            "locator": "synthetic://vector-test-evidence/corpus-conflict-bytes-v0",
            "provenance_status": "not_checked",
            "notes": "synthetic evidence reference that conflicts with the admitted observation",
        }

    return {
        "artifact_class": "DecisionTrace",
        "plane_adjacency": "plane_4_adjacent_decision_process_record",
        "schema_id": "vector-decision-trace-schema-v0",
        "schema_version": 0,
        "bridge_posture": "BRIDGE_INADMISSIBLE",
        "artifact_non_claims": _artifact_non_claims(),
        "identity": {
            "decision_trace_id": "synthetic-corpus-conflict-v0",
            "producer": _synthetic_corpus_producer(),
            "temporal_basis": {
                "recorded_at": _FIXED_RECORDED_AT,
            },
        },
        "subject": {
            "decision_subject": (
                "synthetic corpus conflict-fixture observation candidate "
                "under declared test scope"
            ),
            "decision_question": (
                "under declared synthetic corpus test scope, do presented "
                "references conflict in a way that remains unresolved for "
                "this synthetic fixture?"
            ),
            "declared_scope": {
                "description": (
                    "local synthetic corpus fixture only; not live AI; "
                    "not Chronicle write; not ERA verification; not CAD-Vortex "
                    "processing; not Weaver mapping; not execution; not Stage 6"
                ),
                "exclusions": _declared_scope_exclusions(),
            },
            "evaluation_scope": (
                "fixture-local contradiction inspectability under declared "
                "test scope; not semantic world-truth; not a scoring engine"
            ),
        },
        "authority_references": [_synthetic_authority_reference()],
        "input_boundary": {
            "admitted_inputs": [
                observation(),
                conflicting_evidence(),
            ],
            "refused_inputs": [],
            "observation_references": [observation()],
        },
        "evidence": {
            "used": [
                observation(),
                conflicting_evidence(),
            ],
            "rejected": [],
            "missing": [],
            "contradictions": [
                {
                    "contradiction_id": "cx-synthetic-corpus-observation-vs-evidence-v0",
                    "references": [
                        observation(),
                        conflicting_evidence(),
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
            "decision_process_version": "synthetic-corpus-decision-process-v0",
            "rule_set_version": "synthetic-corpus-rule-set-v0",
            "applied_criteria": [
                {
                    "criterion_id": (
                        "synthetic_corpus_contradiction_inspectability_under_declared_scope"
                    ),
                    "criterion_version": "v0-synthetic",
                    "authority_reference": _synthetic_authority_reference(),
                    "rule_result": (
                        "material contradiction between two admitted synthetic "
                        "references is inspectably recorded; conflict remains "
                        "unresolved for this fixture"
                    ),
                    "admissibility_status": "governed",
                }
            ],
        },
        "process": {
            "assumptions": [
                "this artifact is a synthetic corpus fixture local to this research module"
            ],
            "uncertainties": [
                "unresolved material contradiction between admitted synthetic "
                "references leaves fixture-local disposition open"
            ],
            "intermediate_dispositions": [
                {
                    "step_index": 0,
                    "step_type": "input_admissibility_checked",
                    "disposition": (
                        "admitted two identifiable synthetic references; "
                        "no refused input recorded"
                    ),
                    "input_or_evidence_references": [
                        observation(),
                        conflicting_evidence(),
                    ],
                },
                {
                    "step_index": 1,
                    "step_type": "evidence_compared",
                    "disposition": (
                        "both admitted references used and compared under "
                        "declared synthetic test scope"
                    ),
                    "input_or_evidence_references": [
                        observation(),
                        conflicting_evidence(),
                    ],
                },
                {
                    "step_index": 2,
                    "step_type": "contradiction_detected",
                    "disposition": (
                        "material contradiction between two presented "
                        "synthetic references recorded; uncertainty recorded"
                    ),
                    "contradiction_reference": (
                        "cx-synthetic-corpus-observation-vs-evidence-v0"
                    ),
                    "uncertainty_reference": (
                        "unresolved material contradiction between admitted "
                        "synthetic references"
                    ),
                },
            ],
            "unresolved_questions": [
                "material contradiction remains unresolved under declared "
                "test scope; no world-truth determination is made"
            ],
            "final_disposition": (
                "synthetic_corpus_disposition:unresolved_conflict_requires_review; "
                "no execution authorized"
            ),
        },
        "assurance": {
            "evidence_assurance": {
                "provenance_status": "not_checked",
                "corroboration_status": "not_independently_corroborated",
                "missing_evidence_recorded": False,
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
        "action_posture": _non_executory_action_posture(),
    }


def build_synthetic_corpus_refusal_review_trace_v0() -> dict:
    """Return the refusal/human-review synthetic corpus Decision Trace v0 document.

    Adapts the accepted prototype refusal/human-review pattern as a distinct
    corpus member. Refusal does not make admitted evidence unusable.
    """

    def observation():
        return {
            "reference_id": "obs-synthetic-corpus-refusal-observation-v0",
            "reference_class": "Observation",
            "locator": "synthetic://vector-test-observation/corpus-refusal-v0",
            "provenance_status": "not_checked",
            "notes": "synthetic observation reference only; not a live Chronicle citation",
        }

    def evidence():
        return {
            "reference_id": "ev-synthetic-corpus-refusal-bytes-v0",
            "reference_class": "Evidence",
            "locator": "synthetic://vector-test-evidence/corpus-refusal-bytes-v0",
            "provenance_status": "not_checked",
            "notes": "synthetic evidence reference only; still used despite one refused input",
        }

    return {
        "artifact_class": "DecisionTrace",
        "plane_adjacency": "plane_4_adjacent_decision_process_record",
        "schema_id": "vector-decision-trace-schema-v0",
        "schema_version": 0,
        "bridge_posture": "BRIDGE_INADMISSIBLE",
        "artifact_non_claims": _artifact_non_claims(),
        "identity": {
            "decision_trace_id": "synthetic-corpus-refusal-review-v0",
            "producer": _synthetic_corpus_producer(),
            "temporal_basis": {
                "recorded_at": _FIXED_RECORDED_AT,
            },
        },
        "subject": {
            "decision_subject": (
                "synthetic corpus refusal-review observation candidate "
                "under declared test scope"
            ),
            "decision_question": (
                "under declared synthetic corpus test scope, does a refused "
                "input require human review while admitted evidence remains usable?"
            ),
            "declared_scope": {
                "description": (
                    "local synthetic corpus fixture only; not live AI; "
                    "not Chronicle write; not ERA verification; not CAD-Vortex "
                    "processing; not Weaver mapping; not execution; not Stage 6"
                ),
                "exclusions": _declared_scope_exclusions(),
            },
            "evaluation_scope": (
                "fixture-local identifiable-input and refusal inspectability "
                "under declared test scope; not semantic world-truth; not a scoring engine"
            ),
        },
        "authority_references": [_synthetic_authority_reference()],
        "input_boundary": {
            "admitted_inputs": [
                observation(),
                evidence(),
            ],
            "refused_inputs": [
                {
                    "refusal_id": "ref-synthetic-corpus-unidentified-blob-v0",
                    "refusal_reason": (
                        "unidentified out-of-scope synthetic blob; not "
                        "identifiable under declared synthetic input boundary"
                    ),
                    "inspectable_fragment": "synthetic-corpus-unidentified-prefix-fragment",
                    "affected_the_process": True,
                    "intended_class": "Evidence",
                }
            ],
            "observation_references": [observation()],
        },
        "evidence": {
            "used": [
                observation(),
                evidence(),
            ],
            "rejected": [],
            "missing": [],
            "contradictions": [],
            "corroboration_status": "not_independently_corroborated",
        },
        "criteria": {
            "decision_process_version": "synthetic-corpus-decision-process-v0",
            "rule_set_version": "synthetic-corpus-rule-set-v0",
            "applied_criteria": [
                {
                    "criterion_id": "synthetic_corpus_identifiable_input_required",
                    "criterion_version": "v0-synthetic",
                    "authority_reference": _synthetic_authority_reference(),
                    "rule_result": (
                        "two identifiable synthetic inputs admitted; one "
                        "refused input recorded; inspectable fragment preserved"
                    ),
                    "admissibility_status": "governed",
                }
            ],
        },
        "process": {
            "assumptions": [
                "this artifact is a synthetic corpus fixture local to this research module"
            ],
            "uncertainties": [
                "whether the refused input would have changed usable admitted evidence"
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
                        observation(),
                        evidence(),
                    ],
                },
                {
                    "step_index": 1,
                    "step_type": "evidence_usable_despite_refusal",
                    "disposition": (
                        "admitted observation and evidence remain used; "
                        "refusal does not make remaining admitted evidence unusable"
                    ),
                    "rule_or_criterion_reference": {
                        "reference_id": "crit-synthetic-corpus-identifiable-input-v0",
                        "reference_class": "RuleCriterion",
                        "locator": _SYNTHETIC_AUTHORITY_LOCATOR,
                        "provenance_status": "not_checked",
                        "notes": "prototype-local structural synthetic criterion reference",
                    },
                },
            ],
            "unresolved_questions": [
                "refused input remains inspectable and requires human review; "
                "no world-truth determination is made"
            ],
            "final_disposition": (
                "synthetic_corpus_disposition:refusal_requires_review; "
                "no execution authorized"
            ),
        },
        "assurance": {
            "evidence_assurance": {
                "provenance_status": "not_checked",
                "corroboration_status": "not_independently_corroborated",
                "missing_evidence_recorded": False,
                "contradiction_recorded": False,
            },
            "verification_status": {
                "trace_verified": False,
            },
        },
        "human_review": {
            "review_required": True,
            "review_status": "recorded_as_required_not_completed",
        },
        "action_posture": _non_executory_action_posture(),
    }
