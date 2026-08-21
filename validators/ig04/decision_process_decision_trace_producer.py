"""IG-04-E pure in-memory Decision Process → Decision Trace producer.

Transforms an explicit caller-supplied decision record object into a complete
Decision Trace v0 dict. Fail-closed. Pure / in-memory / deterministic.

This is record assembly only. It is not a live Decision Process, not runtime
decision execution, not persistence, not an API/CLI/service, not Chronicle
discovery, not evidence admission, not verification, and not execution
permission.
"""

from __future__ import annotations

from typing import Any, Mapping

ARTIFACT_CLASS = "DecisionTrace"
PLANE_ADJACENCY = "plane_4_adjacent_decision_process_record"
SCHEMA_ID = "vector-decision-trace-schema-v0"
SCHEMA_VERSION = 0
BRIDGE_POSTURE = "BRIDGE_INADMISSIBLE"
NON_EXECUTORY = True

ARTIFACT_NON_CLAIMS = {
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

REFERENCE_CLASS_OBSERVATION = "Observation"
REFERENCE_CLASS_EVIDENCE = "Evidence"
REFERENCE_CLASS_INTERPRETATION = "Interpretation"
REFERENCE_CLASS_PRIOR_CONTEXT = "PriorContext"
REFERENCE_CLASS_RULE_CRITERION = "RuleCriterion"
REFERENCE_CLASS_AUTHORITY = "Authority"
REFERENCE_CLASS_CONTRADICTION = "Contradiction"
REFERENCE_CLASS_REFUSAL = "Refusal"

IDENTIFIABLE_REFERENCE_CLASSES = frozenset(
    {
        REFERENCE_CLASS_OBSERVATION,
        REFERENCE_CLASS_EVIDENCE,
        REFERENCE_CLASS_INTERPRETATION,
        REFERENCE_CLASS_PRIOR_CONTEXT,
        REFERENCE_CLASS_RULE_CRITERION,
        REFERENCE_CLASS_AUTHORITY,
        REFERENCE_CLASS_CONTRADICTION,
        REFERENCE_CLASS_REFUSAL,
    }
)
EVIDENCE_OR_OBSERVATION_CLASSES = frozenset(
    {REFERENCE_CLASS_EVIDENCE, REFERENCE_CLASS_OBSERVATION}
)
PROVENANCE_STATUS_CLAIMED = "claimed"
PROVENANCE_STATUS_NOT_CHECKED = "not_checked"
ALLOWED_PROVENANCE_STATUSES = frozenset(
    {PROVENANCE_STATUS_CLAIMED, PROVENANCE_STATUS_NOT_CHECKED}
)

ADMISSIBILITY_GOVERNED = "governed"
ADMISSIBILITY_UNLABELED = "unlabeled_non_authoritative_attempt"
MODEL_CONFIDENCE_REPRESENTATION = "model_self_report"
DECISION_STATE_ENUMERATION_STATUS = "NON_CANONICAL_OPEN"
INTEGRITY_CANONICALIZATION_STATUS = "NOT_CANONICALIZED"

_CALLER_REQUIRED_KEYS = (
    "identity",
    "subject",
    "authority_references",
    "input_boundary",
    "evidence",
    "criteria",
    "process",
    "assurance",
    "human_review",
    "action_posture",
)
_CALLER_OPTIONAL_KEYS = (
    "replay",
    "integrity",
)
_SAFETY_CONSTANT_KEYS = (
    "artifact_class",
    "plane_adjacency",
    "schema_id",
    "schema_version",
    "bridge_posture",
    "artifact_non_claims",
)
_ALLOWED_RECORD_KEYS = frozenset(
    _CALLER_REQUIRED_KEYS + _CALLER_OPTIONAL_KEYS + _SAFETY_CONSTANT_KEYS
)
_IDENTIFIABLE_REFERENCE_KEYS = frozenset(
    {
        "reference_id",
        "reference_class",
        "locator",
        "content_address",
        "content_address_algorithm",
        "provenance_status",
        "temporal_basis",
        "notes",
    }
)
_IDENTITY_REQUIRED = ("decision_trace_id", "producer", "temporal_basis")
_IDENTITY_OPTIONAL = ("decision_engine",)
_PRODUCER_REQUIRED = ("producer_id", "producer_type")
_PRODUCER_OPTIONAL = ("producer_version",)
_DECISION_ENGINE_REQUIRED = ("decision_engine_id",)
_DECISION_ENGINE_OPTIONAL = ("decision_engine_version",)
_TEMPORAL_BASIS_REQUIRED = ("recorded_at",)
_TEMPORAL_BASIS_OPTIONAL = ("as_of", "pin_or_freeze_reference")
_SUBJECT_REQUIRED = (
    "decision_subject",
    "decision_question",
    "declared_scope",
    "evaluation_scope",
)
_SUBJECT_OPTIONAL = ("comparison_rules",)
_DECLARED_SCOPE_REQUIRED = ("description",)
_DECLARED_SCOPE_OPTIONAL = ("exclusions", "temporal_basis")
_COMPARISON_RULE_REQUIRED = ("rule_id", "rule_version", "authority_reference")
_INPUT_BOUNDARY_REQUIRED = ("admitted_inputs", "refused_inputs")
_INPUT_BOUNDARY_OPTIONAL = (
    "observation_references",
    "interpretation_references",
    "prior_context_references",
)
_REFUSAL_REQUIRED = ("refusal_id", "refusal_reason", "affected_the_process")
_REFUSAL_OPTIONAL = (
    "refusal_reference",
    "inspectable_fragment",
    "intended_class",
    "temporal_basis",
)
_EVIDENCE_REQUIRED = (
    "used",
    "rejected",
    "missing",
    "contradictions",
    "corroboration_status",
)
_REJECTED_EVIDENCE_REQUIRED = (
    "reference_id",
    "reference_class",
    "provenance_status",
    "rejection_reason",
)
_MISSING_EVIDENCE_REQUIRED = ("description",)
_CONTRADICTION_REQUIRED = ("contradiction_id", "references")
_CONTRADICTION_OPTIONAL = ("statement",)
_CRITERIA_REQUIRED = (
    "decision_process_version",
    "rule_set_version",
    "applied_criteria",
)
_CRITERIA_OPTIONAL = ("rule_results",)
_GOVERNED_CRITERION_REQUIRED = (
    "criterion_id",
    "criterion_version",
    "authority_reference",
    "rule_result",
    "admissibility_status",
)
_GOVERNED_CRITERION_OPTIONAL = ("rule_source",)
_UNLABELED_CRITERION_REQUIRED = (
    "criterion_id",
    "rule_result",
    "admissibility_status",
)
_UNLABELED_CRITERION_OPTIONAL = ("criterion_version", "rule_source")
_PROCESS_REQUIRED = (
    "assumptions",
    "uncertainties",
    "intermediate_dispositions",
    "unresolved_questions",
    "final_disposition",
)
_PROCESS_OPTIONAL = ("decision_state",)
_INTERMEDIATE_REQUIRED = ("step_index", "step_type", "disposition")
_INTERMEDIATE_OPTIONAL = (
    "rule_or_criterion_reference",
    "input_or_evidence_references",
    "uncertainty_reference",
    "contradiction_reference",
    "note",
)
_DECISION_STATE_REQUIRED = ("value", "enumeration_status")
_ASSURANCE_REQUIRED = ("evidence_assurance", "verification_status")
_ASSURANCE_OPTIONAL = ("model_confidence",)
_EVIDENCE_ASSURANCE_REQUIRED = (
    "provenance_status",
    "corroboration_status",
    "missing_evidence_recorded",
)
_EVIDENCE_ASSURANCE_OPTIONAL = ("contradiction_recorded",)
_VERIFICATION_STATUS_REQUIRED = ("trace_verified",)
_VERIFICATION_STATUS_OPTIONAL = ("verification_references",)
_MODEL_CONFIDENCE_REQUIRED = ("representation",)
_MODEL_CONFIDENCE_OPTIONAL = ("reported_label", "reported_numeric")
_HUMAN_REVIEW_REQUIRED = ("review_required",)
_HUMAN_REVIEW_OPTIONAL = ("review_status", "review_reference")
_ACTION_POSTURE_REQUIRED = ("prohibited_actions",)
_ACTION_POSTURE_OPTIONAL = ("non_executory",)
_REPLAY_OPTIONAL = (
    "replay_reference",
    "verification_references",
    "explanation_artifact_ref",
)
_INTEGRITY_REQUIRED = ("algorithm", "value", "canonicalization_status")

_HIDDEN_COT_KEYS = frozenset(
    {
        "chain_of_thought",
        "private_reasoning",
        "hidden_rationale",
        "internal_monologue",
    }
)
_PERMISSION_KEYS = frozenset(
    {
        "permitted_actions",
        "permitted_if_separately_authorized",
        "in_bounds_if_later_authorized",
        "authorized_actions",
        "execute",
        "execution_authorized",
    }
)
_AUTHORITY_CLAIM_KEYS = frozenset(
    {
        "approved",
        "admitted",
        "eligible",
        "verified",
        "forward",
        "APPROVED",
        "REGISTERED",
        "admit",
        "forwardable",
        "observer_approval",
        "observer_status",
        "human_approved",
        "review_completed",
        "action_authorized",
    }
)
_OBSERVER_ADMISSION_KEYS = frozenset(
    {
        "observer_status",
        "observer_approval",
        "ObserverStatus",
        "observer_gap",
        "observer_distrust",
    }
)
_GUARD_GATE_FIELD_KEYS = frozenset(
    {
        "gate_decision",
        "guard_decision",
        "raw_decision",
        "gate_outcome",
        "guard_outcome",
        "gate_disposition",
        "guard_disposition",
    }
)
_CONFIDENCE_AS_AUTHORITY_KEYS = frozenset({"confidence"})
_CHRONICLE_RECORD_V0_KEYS = frozenset(
    {
        "timestamp",
        "request_id",
        "endpoint",
        "decision",
        "p_fail",
        "observer_gap",
        "observer_distrust",
        "confidence",
        "runtime_stability_score",
    }
)
_GATE_DISPOSITION_TOKENS = frozenset(
    {
        "ALLOW",
        "BLOCK",
        "THROTTLE",
        "HARD_FAIL",
        "allow",
        "block",
        "throttle",
        "hard_fail",
    }
)
_CAD_EVIDENCE_MARKERS = (
    "bridge_inadmissible",
    "admissibility label",
    "admissibility-label",
    "cad-vortex admissibility",
)


class DecisionTraceProducerError(ValueError):
    """Fail-closed structural rejection of explicit Decision Trace record assembly."""


def build_decision_trace_v0_from_explicit_record(
    record: Mapping[str, Any],
) -> dict[str, Any]:
    """Assemble a complete Decision Trace v0 dict from an explicit caller record.

    Imposes only frozen v0 safety/non-authorizing constants. Does not infer
    substantive judgment content. Does not invent evidence, Chronicle citations,
    timestamps, or identities.
    """
    validated = validate_explicit_decision_record(record)
    return _assemble_decision_trace_v0(validated)


def validate_explicit_decision_record(record: Mapping[str, Any]) -> dict[str, Any]:
    """Validate an explicit caller-supplied decision record. Fail closed.

    Returns a new mapping containing only caller-supplied substantive fields.
    Safety constants, if present, are checked and then dropped; the assembler
    imposes them.
    """
    if not isinstance(record, Mapping):
        raise DecisionTraceProducerError("explicit decision record must be a mapping")

    _reject_forbidden_keys(record)
    _reject_chronicle_record_v0(record)

    extra = {str(key) for key in record.keys()} - _ALLOWED_RECORD_KEYS
    if extra:
        raise DecisionTraceProducerError(
            "unsupported field: " + ", ".join(sorted(extra))
        )

    missing = [key for key in _CALLER_REQUIRED_KEYS if key not in record]
    if missing:
        raise DecisionTraceProducerError("missing field: " + ", ".join(missing))

    _check_safety_constants_if_present(record)

    identity = _validate_identity(record["identity"])
    subject = _validate_subject(record["subject"])
    authority_references = _validate_reference_list(
        record["authority_references"],
        "authority_references",
        allowed_classes=frozenset({REFERENCE_CLASS_AUTHORITY}),
        required_class=REFERENCE_CLASS_AUTHORITY,
    )
    input_boundary = _validate_input_boundary(record["input_boundary"])
    evidence = _validate_evidence(record["evidence"])
    criteria = _validate_criteria(record["criteria"])
    process = _validate_process(record["process"])
    assurance = _validate_assurance(
        record["assurance"], has_decision_engine="decision_engine" in identity
    )
    human_review = _validate_human_review(record["human_review"])
    action_posture = _validate_action_posture(record["action_posture"])

    result: dict[str, Any] = {
        "identity": identity,
        "subject": subject,
        "authority_references": authority_references,
        "input_boundary": input_boundary,
        "evidence": evidence,
        "criteria": criteria,
        "process": process,
        "assurance": assurance,
        "human_review": human_review,
        "action_posture": action_posture,
    }
    if "replay" in record:
        result["replay"] = _validate_replay(record["replay"])
    if "integrity" in record:
        result["integrity"] = _validate_integrity(record["integrity"])
    return result


def _assemble_decision_trace_v0(validated: Mapping[str, Any]) -> dict[str, Any]:
    assembled: dict[str, Any] = {
        "artifact_class": ARTIFACT_CLASS,
        "plane_adjacency": PLANE_ADJACENCY,
        "schema_id": SCHEMA_ID,
        "schema_version": SCHEMA_VERSION,
        "bridge_posture": BRIDGE_POSTURE,
        "artifact_non_claims": dict(ARTIFACT_NON_CLAIMS),
        "identity": _json_copy(validated["identity"]),
        "subject": _json_copy(validated["subject"]),
        "authority_references": _json_copy(validated["authority_references"]),
        "input_boundary": _json_copy(validated["input_boundary"]),
        "evidence": _json_copy(validated["evidence"]),
        "criteria": _json_copy(validated["criteria"]),
        "process": _json_copy(validated["process"]),
        "assurance": _json_copy(validated["assurance"]),
        "human_review": _json_copy(validated["human_review"]),
        "action_posture": {
            "non_executory": NON_EXECUTORY,
            "prohibited_actions": list(validated["action_posture"]["prohibited_actions"]),
        },
    }
    if "replay" in validated:
        assembled["replay"] = _json_copy(validated["replay"])
    if "integrity" in validated:
        assembled["integrity"] = _json_copy(validated["integrity"])
    return assembled


def _check_safety_constants_if_present(record: Mapping[str, Any]) -> None:
    expected = {
        "artifact_class": ARTIFACT_CLASS,
        "plane_adjacency": PLANE_ADJACENCY,
        "schema_id": SCHEMA_ID,
        "schema_version": SCHEMA_VERSION,
        "bridge_posture": BRIDGE_POSTURE,
    }
    for key, value in expected.items():
        if key in record and record[key] != value:
            raise DecisionTraceProducerError(
                f"{key} must be the frozen v0 safety constant"
            )
    if "artifact_non_claims" in record:
        supplied = record["artifact_non_claims"]
        if not isinstance(supplied, Mapping) or dict(supplied) != dict(
            ARTIFACT_NON_CLAIMS
        ):
            raise DecisionTraceProducerError(
                "artifact_non_claims must be the frozen v0 safety constants"
            )


def _validate_identity(value: Any) -> dict[str, Any]:
    mapping = _require_mapping(value, "identity")
    _require_keys(mapping, _IDENTITY_REQUIRED, "identity")
    _reject_unknown_keys(mapping, _IDENTITY_REQUIRED + _IDENTITY_OPTIONAL, "identity")
    result: dict[str, Any] = {
        "decision_trace_id": _require_non_empty_string(
            mapping["decision_trace_id"], "identity.decision_trace_id"
        ),
        "producer": _validate_producer(mapping["producer"]),
        "temporal_basis": _validate_temporal_basis_object(mapping["temporal_basis"]),
    }
    if "decision_engine" in mapping:
        result["decision_engine"] = _validate_decision_engine(mapping["decision_engine"])
    return result


def _validate_producer(value: Any) -> dict[str, Any]:
    mapping = _require_mapping(value, "identity.producer")
    _require_keys(mapping, _PRODUCER_REQUIRED, "identity.producer")
    _reject_unknown_keys(
        mapping, _PRODUCER_REQUIRED + _PRODUCER_OPTIONAL, "identity.producer"
    )
    result: dict[str, Any] = {
        "producer_id": _require_non_empty_string(
            mapping["producer_id"], "identity.producer.producer_id"
        ),
        "producer_type": _require_non_empty_string(
            mapping["producer_type"], "identity.producer.producer_type"
        ),
    }
    if "producer_version" in mapping:
        result["producer_version"] = _require_non_empty_string(
            mapping["producer_version"], "identity.producer.producer_version"
        )
    return result


def _validate_decision_engine(value: Any) -> dict[str, Any]:
    mapping = _require_mapping(value, "identity.decision_engine")
    _require_keys(mapping, _DECISION_ENGINE_REQUIRED, "identity.decision_engine")
    _reject_unknown_keys(
        mapping,
        _DECISION_ENGINE_REQUIRED + _DECISION_ENGINE_OPTIONAL,
        "identity.decision_engine",
    )
    result: dict[str, Any] = {
        "decision_engine_id": _require_non_empty_string(
            mapping["decision_engine_id"], "identity.decision_engine.decision_engine_id"
        )
    }
    if "decision_engine_version" in mapping:
        result["decision_engine_version"] = _require_non_empty_string(
            mapping["decision_engine_version"],
            "identity.decision_engine.decision_engine_version",
        )
    return result


def _validate_temporal_basis_object(value: Any) -> dict[str, Any]:
    mapping = _require_mapping(value, "identity.temporal_basis")
    _require_keys(mapping, _TEMPORAL_BASIS_REQUIRED, "identity.temporal_basis")
    _reject_unknown_keys(
        mapping,
        _TEMPORAL_BASIS_REQUIRED + _TEMPORAL_BASIS_OPTIONAL,
        "identity.temporal_basis",
    )
    result: dict[str, Any] = {
        "recorded_at": _require_non_empty_string(
            mapping["recorded_at"], "identity.temporal_basis.recorded_at"
        )
    }
    for key in _TEMPORAL_BASIS_OPTIONAL:
        if key in mapping:
            result[key] = _require_non_empty_string(
                mapping[key], f"identity.temporal_basis.{key}"
            )
    return result


def _validate_subject(value: Any) -> dict[str, Any]:
    mapping = _require_mapping(value, "subject")
    _require_keys(mapping, _SUBJECT_REQUIRED, "subject")
    _reject_unknown_keys(mapping, _SUBJECT_REQUIRED + _SUBJECT_OPTIONAL, "subject")
    result: dict[str, Any] = {
        "decision_subject": _require_non_empty_string(
            mapping["decision_subject"], "subject.decision_subject"
        ),
        "decision_question": _require_non_empty_string(
            mapping["decision_question"], "subject.decision_question"
        ),
        "declared_scope": _validate_declared_scope(mapping["declared_scope"]),
        "evaluation_scope": _require_non_empty_string(
            mapping["evaluation_scope"], "subject.evaluation_scope"
        ),
    }
    if "comparison_rules" in mapping:
        rules = _require_list(mapping["comparison_rules"], "subject.comparison_rules")
        result["comparison_rules"] = [
            _validate_comparison_rule(item, f"subject.comparison_rules[{index}]")
            for index, item in enumerate(rules)
        ]
    return result


def _validate_declared_scope(value: Any) -> dict[str, Any]:
    mapping = _require_mapping(value, "subject.declared_scope")
    _require_keys(mapping, _DECLARED_SCOPE_REQUIRED, "subject.declared_scope")
    _reject_unknown_keys(
        mapping,
        _DECLARED_SCOPE_REQUIRED + _DECLARED_SCOPE_OPTIONAL,
        "subject.declared_scope",
    )
    result: dict[str, Any] = {
        "description": _require_non_empty_string(
            mapping["description"], "subject.declared_scope.description"
        )
    }
    if "exclusions" in mapping:
        exclusions = _require_list(
            mapping["exclusions"], "subject.declared_scope.exclusions"
        )
        result["exclusions"] = [
            _require_non_empty_string(
                item, f"subject.declared_scope.exclusions[{index}]"
            )
            for index, item in enumerate(exclusions)
        ]
    if "temporal_basis" in mapping:
        result["temporal_basis"] = _require_non_empty_string(
            mapping["temporal_basis"], "subject.declared_scope.temporal_basis"
        )
    return result


def _validate_comparison_rule(value: Any, label: str) -> dict[str, Any]:
    mapping = _require_mapping(value, label)
    _require_keys(mapping, _COMPARISON_RULE_REQUIRED, label)
    _reject_unknown_keys(mapping, _COMPARISON_RULE_REQUIRED, label)
    return {
        "rule_id": _require_non_empty_string(mapping["rule_id"], f"{label}.rule_id"),
        "rule_version": _require_non_empty_string(
            mapping["rule_version"], f"{label}.rule_version"
        ),
        "authority_reference": _copy_identifiable_reference(
            mapping["authority_reference"],
            f"{label}.authority_reference",
            allowed_classes=frozenset({REFERENCE_CLASS_AUTHORITY}),
            required_class=REFERENCE_CLASS_AUTHORITY,
        ),
    }


def _validate_input_boundary(value: Any) -> dict[str, Any]:
    mapping = _require_mapping(value, "input_boundary")
    _require_keys(mapping, _INPUT_BOUNDARY_REQUIRED, "input_boundary")
    _reject_unknown_keys(
        mapping, _INPUT_BOUNDARY_REQUIRED + _INPUT_BOUNDARY_OPTIONAL, "input_boundary"
    )
    result: dict[str, Any] = {
        "admitted_inputs": _validate_reference_list(
            mapping["admitted_inputs"],
            "input_boundary.admitted_inputs",
            allowed_classes=IDENTIFIABLE_REFERENCE_CLASSES,
        ),
        "refused_inputs": _validate_refusal_list(mapping["refused_inputs"]),
    }
    if "observation_references" in mapping:
        result["observation_references"] = _validate_reference_list(
            mapping["observation_references"],
            "input_boundary.observation_references",
            allowed_classes=frozenset({REFERENCE_CLASS_OBSERVATION}),
            required_class=REFERENCE_CLASS_OBSERVATION,
        )
    if "interpretation_references" in mapping:
        result["interpretation_references"] = _validate_reference_list(
            mapping["interpretation_references"],
            "input_boundary.interpretation_references",
            allowed_classes=frozenset({REFERENCE_CLASS_INTERPRETATION}),
            required_class=REFERENCE_CLASS_INTERPRETATION,
        )
    if "prior_context_references" in mapping:
        result["prior_context_references"] = _validate_reference_list(
            mapping["prior_context_references"],
            "input_boundary.prior_context_references",
            allowed_classes=frozenset({REFERENCE_CLASS_PRIOR_CONTEXT}),
            required_class=REFERENCE_CLASS_PRIOR_CONTEXT,
        )
    return result


def _validate_refusal_list(value: Any) -> list[dict[str, Any]]:
    items = _require_list(value, "input_boundary.refused_inputs")
    return [
        _validate_refusal_record(item, f"input_boundary.refused_inputs[{index}]")
        for index, item in enumerate(items)
    ]


def _validate_refusal_record(value: Any, label: str) -> dict[str, Any]:
    mapping = _require_mapping(value, label)
    _require_keys(mapping, _REFUSAL_REQUIRED, label)
    _reject_unknown_keys(mapping, _REFUSAL_REQUIRED + _REFUSAL_OPTIONAL, label)
    if "refusal_reference" not in mapping and "inspectable_fragment" not in mapping:
        raise DecisionTraceProducerError(
            f"{label} requires refusal_reference or inspectable_fragment"
        )
    result: dict[str, Any] = {
        "refusal_id": _require_non_empty_string(
            mapping["refusal_id"], f"{label}.refusal_id"
        ),
        "refusal_reason": _require_non_empty_string(
            mapping["refusal_reason"], f"{label}.refusal_reason"
        ),
        "affected_the_process": _require_bool(
            mapping["affected_the_process"], f"{label}.affected_the_process"
        ),
    }
    if "refusal_reference" in mapping:
        result["refusal_reference"] = _copy_identifiable_reference(
            mapping["refusal_reference"],
            f"{label}.refusal_reference",
            allowed_classes=IDENTIFIABLE_REFERENCE_CLASSES,
        )
    if "inspectable_fragment" in mapping:
        result["inspectable_fragment"] = _require_non_empty_string(
            mapping["inspectable_fragment"], f"{label}.inspectable_fragment"
        )
    if "intended_class" in mapping:
        result["intended_class"] = _require_non_empty_string(
            mapping["intended_class"], f"{label}.intended_class"
        )
    if "temporal_basis" in mapping:
        result["temporal_basis"] = _require_non_empty_string(
            mapping["temporal_basis"], f"{label}.temporal_basis"
        )
    return result


def _validate_evidence(value: Any) -> dict[str, Any]:
    mapping = _require_mapping(value, "evidence")
    _require_keys(mapping, _EVIDENCE_REQUIRED, "evidence")
    _reject_unknown_keys(mapping, _EVIDENCE_REQUIRED, "evidence")
    used = _validate_reference_list(
        mapping["used"],
        "evidence.used",
        allowed_classes=EVIDENCE_OR_OBSERVATION_CLASSES,
    )
    for index, item in enumerate(used):
        if _looks_like_cad_or_bridge_posture_as_evidence(item):
            raise DecisionTraceProducerError(
                f"evidence.used[{index}] classifies a CAD/bridge posture label as evidence"
            )
        if item.get("reference_class") == REFERENCE_CLASS_INTERPRETATION:
            raise DecisionTraceProducerError(
                f"evidence.used[{index}] uses reference_class Interpretation as evidence"
            )
    rejected = _require_list(mapping["rejected"], "evidence.rejected")
    missing = _require_list(mapping["missing"], "evidence.missing")
    contradictions = _require_list(mapping["contradictions"], "evidence.contradictions")
    return {
        "used": used,
        "rejected": [
            _validate_rejected_evidence(item, f"evidence.rejected[{index}]")
            for index, item in enumerate(rejected)
        ],
        "missing": [
            _validate_missing_evidence(item, f"evidence.missing[{index}]")
            for index, item in enumerate(missing)
        ],
        "contradictions": [
            _validate_contradiction(item, f"evidence.contradictions[{index}]")
            for index, item in enumerate(contradictions)
        ],
        "corroboration_status": _require_non_empty_string(
            mapping["corroboration_status"], "evidence.corroboration_status"
        ),
    }


def _validate_rejected_evidence(value: Any, label: str) -> dict[str, Any]:
    mapping = _require_mapping(value, label)
    _require_keys(mapping, _REJECTED_EVIDENCE_REQUIRED, label)
    _reject_unknown_keys(mapping, _IDENTIFIABLE_REFERENCE_KEYS | {"rejection_reason"}, label)
    copied = _copy_identifiable_reference(
        {key: mapping[key] for key in mapping if key != "rejection_reason"},
        label,
        allowed_classes=EVIDENCE_OR_OBSERVATION_CLASSES,
    )
    copied["rejection_reason"] = _require_non_empty_string(
        mapping["rejection_reason"], f"{label}.rejection_reason"
    )
    return copied


def _validate_missing_evidence(value: Any, label: str) -> dict[str, Any]:
    mapping = _require_mapping(value, label)
    _require_keys(mapping, _MISSING_EVIDENCE_REQUIRED, label)
    _reject_unknown_keys(mapping, _MISSING_EVIDENCE_REQUIRED, label)
    return {
        "description": _require_non_empty_string(
            mapping["description"], f"{label}.description"
        )
    }


def _validate_contradiction(value: Any, label: str) -> dict[str, Any]:
    mapping = _require_mapping(value, label)
    _require_keys(mapping, _CONTRADICTION_REQUIRED, label)
    _reject_unknown_keys(
        mapping, _CONTRADICTION_REQUIRED + _CONTRADICTION_OPTIONAL, label
    )
    references = _validate_reference_list(
        mapping["references"],
        f"{label}.references",
        allowed_classes=IDENTIFIABLE_REFERENCE_CLASSES,
    )
    if len(references) < 2:
        raise DecisionTraceProducerError(f"{label}.references requires at least 2 items")
    result: dict[str, Any] = {
        "contradiction_id": _require_non_empty_string(
            mapping["contradiction_id"], f"{label}.contradiction_id"
        ),
        "references": references,
    }
    if "statement" in mapping:
        result["statement"] = _require_non_empty_string(
            mapping["statement"], f"{label}.statement"
        )
    return result


def _validate_criteria(value: Any) -> dict[str, Any]:
    mapping = _require_mapping(value, "criteria")
    _require_keys(mapping, _CRITERIA_REQUIRED, "criteria")
    _reject_unknown_keys(mapping, _CRITERIA_REQUIRED + _CRITERIA_OPTIONAL, "criteria")
    applied = _require_list(mapping["applied_criteria"], "criteria.applied_criteria")
    if len(applied) < 1:
        raise DecisionTraceProducerError("criteria.applied_criteria requires at least 1 item")
    result: dict[str, Any] = {
        "decision_process_version": _require_non_empty_string(
            mapping["decision_process_version"], "criteria.decision_process_version"
        ),
        "rule_set_version": _require_non_empty_string(
            mapping["rule_set_version"], "criteria.rule_set_version"
        ),
        "applied_criteria": [
            _validate_applied_criterion(item, f"criteria.applied_criteria[{index}]")
            for index, item in enumerate(applied)
        ],
    }
    if "rule_results" in mapping:
        rule_results = _require_list(mapping["rule_results"], "criteria.rule_results")
        result["rule_results"] = [
            _require_non_empty_string(item, f"criteria.rule_results[{index}]")
            for index, item in enumerate(rule_results)
        ]
    return result


def _validate_applied_criterion(value: Any, label: str) -> dict[str, Any]:
    mapping = _require_mapping(value, label)
    status = mapping.get("admissibility_status")
    if status == ADMISSIBILITY_GOVERNED:
        _require_keys(mapping, _GOVERNED_CRITERION_REQUIRED, label)
        _reject_unknown_keys(
            mapping, _GOVERNED_CRITERION_REQUIRED + _GOVERNED_CRITERION_OPTIONAL, label
        )
        if "weight" in mapping:
            raise DecisionTraceProducerError(f"{label}.weight is not authorized")
        return {
            "criterion_id": _require_non_empty_string(
                mapping["criterion_id"], f"{label}.criterion_id"
            ),
            "criterion_version": _require_non_empty_string(
                mapping["criterion_version"], f"{label}.criterion_version"
            ),
            "authority_reference": _copy_identifiable_reference(
                mapping["authority_reference"],
                f"{label}.authority_reference",
                allowed_classes=frozenset({REFERENCE_CLASS_AUTHORITY}),
                required_class=REFERENCE_CLASS_AUTHORITY,
            ),
            **(
                {
                    "rule_source": _require_non_empty_string(
                        mapping["rule_source"], f"{label}.rule_source"
                    )
                }
                if "rule_source" in mapping
                else {}
            ),
            "rule_result": _require_non_empty_string(
                mapping["rule_result"], f"{label}.rule_result"
            ),
            "admissibility_status": ADMISSIBILITY_GOVERNED,
        }
    if status == ADMISSIBILITY_UNLABELED:
        _require_keys(mapping, _UNLABELED_CRITERION_REQUIRED, label)
        _reject_unknown_keys(
            mapping, _UNLABELED_CRITERION_REQUIRED + _UNLABELED_CRITERION_OPTIONAL, label
        )
        if "authority_reference" in mapping:
            raise DecisionTraceProducerError(
                f"{label} unlabeled attempt must not include authority_reference"
            )
        result: dict[str, Any] = {
            "criterion_id": _require_non_empty_string(
                mapping["criterion_id"], f"{label}.criterion_id"
            ),
            "rule_result": _require_non_empty_string(
                mapping["rule_result"], f"{label}.rule_result"
            ),
            "admissibility_status": ADMISSIBILITY_UNLABELED,
        }
        if "criterion_version" in mapping:
            result["criterion_version"] = _require_non_empty_string(
                mapping["criterion_version"], f"{label}.criterion_version"
            )
        if "rule_source" in mapping:
            result["rule_source"] = _require_non_empty_string(
                mapping["rule_source"], f"{label}.rule_source"
            )
        return result
    raise DecisionTraceProducerError(f"{label} has unsupported admissibility_status")


def _validate_process(value: Any) -> dict[str, Any]:
    mapping = _require_mapping(value, "process")
    _require_keys(mapping, _PROCESS_REQUIRED, "process")
    _reject_unknown_keys(mapping, _PROCESS_REQUIRED + _PROCESS_OPTIONAL, "process")
    if "final_decision" in mapping:
        raise DecisionTraceProducerError("process.final_decision is not authorized")
    final_disposition = _require_non_empty_string(
        mapping["final_disposition"], "process.final_disposition"
    )
    _reject_gate_disposition(final_disposition)
    dispositions = _require_list(
        mapping["intermediate_dispositions"], "process.intermediate_dispositions"
    )
    if len(dispositions) < 1:
        raise DecisionTraceProducerError(
            "process.intermediate_dispositions requires at least 1 item"
        )
    steps = [
        _validate_intermediate_disposition(
            item, index, f"process.intermediate_dispositions[{index}]"
        )
        for index, item in enumerate(dispositions)
    ]
    result: dict[str, Any] = {
        "assumptions": [
            _require_non_empty_string(item, f"process.assumptions[{index}]")
            for index, item in enumerate(_require_list(mapping["assumptions"], "process.assumptions"))
        ],
        "uncertainties": [
            _require_non_empty_string(item, f"process.uncertainties[{index}]")
            for index, item in enumerate(
                _require_list(mapping["uncertainties"], "process.uncertainties")
            )
        ],
        "intermediate_dispositions": steps,
        "unresolved_questions": [
            _require_non_empty_string(item, f"process.unresolved_questions[{index}]")
            for index, item in enumerate(
                _require_list(mapping["unresolved_questions"], "process.unresolved_questions")
            )
        ],
        "final_disposition": final_disposition,
    }
    if "decision_state" in mapping:
        result["decision_state"] = _validate_decision_state(mapping["decision_state"])
    return result


def _validate_intermediate_disposition(
    value: Any, expected_index: int, label: str
) -> dict[str, Any]:
    mapping = _require_mapping(value, label)
    _require_keys(mapping, _INTERMEDIATE_REQUIRED, label)
    _reject_unknown_keys(
        mapping, _INTERMEDIATE_REQUIRED + _INTERMEDIATE_OPTIONAL, label
    )
    step_index = mapping["step_index"]
    if not isinstance(step_index, int) or isinstance(step_index, bool) or step_index < 0:
        raise DecisionTraceProducerError(f"{label}.step_index is invalid")
    if step_index != expected_index:
        raise DecisionTraceProducerError(
            f"{label}.step_index {step_index!r} does not match array order at position {expected_index}"
        )
    result: dict[str, Any] = {
        "step_index": step_index,
        "step_type": _require_non_empty_string(mapping["step_type"], f"{label}.step_type"),
        "disposition": _require_non_empty_string(
            mapping["disposition"], f"{label}.disposition"
        ),
    }
    if "rule_or_criterion_reference" in mapping:
        result["rule_or_criterion_reference"] = _copy_identifiable_reference(
            mapping["rule_or_criterion_reference"],
            f"{label}.rule_or_criterion_reference",
            allowed_classes=IDENTIFIABLE_REFERENCE_CLASSES,
        )
    if "input_or_evidence_references" in mapping:
        result["input_or_evidence_references"] = _validate_reference_list(
            mapping["input_or_evidence_references"],
            f"{label}.input_or_evidence_references",
            allowed_classes=IDENTIFIABLE_REFERENCE_CLASSES,
        )
    for key in ("uncertainty_reference", "contradiction_reference", "note"):
        if key in mapping:
            result[key] = _require_non_empty_string(mapping[key], f"{label}.{key}")
    return result


def _validate_decision_state(value: Any) -> dict[str, Any]:
    mapping = _require_mapping(value, "process.decision_state")
    _require_keys(mapping, _DECISION_STATE_REQUIRED, "process.decision_state")
    _reject_unknown_keys(mapping, _DECISION_STATE_REQUIRED, "process.decision_state")
    enumeration_status = mapping["enumeration_status"]
    if enumeration_status != DECISION_STATE_ENUMERATION_STATUS:
        raise DecisionTraceProducerError(
            "process.decision_state.enumeration_status must be NON_CANONICAL_OPEN"
        )
    return {
        "value": _require_non_empty_string(
            mapping["value"], "process.decision_state.value"
        ),
        "enumeration_status": DECISION_STATE_ENUMERATION_STATUS,
    }


def _validate_assurance(value: Any, *, has_decision_engine: bool) -> dict[str, Any]:
    mapping = _require_mapping(value, "assurance")
    _require_keys(mapping, _ASSURANCE_REQUIRED, "assurance")
    _reject_unknown_keys(mapping, _ASSURANCE_REQUIRED + _ASSURANCE_OPTIONAL, "assurance")
    if has_decision_engine and "model_confidence" not in mapping:
        raise DecisionTraceProducerError(
            "assurance.model_confidence is required when identity.decision_engine is present"
        )
    result: dict[str, Any] = {
        "evidence_assurance": _validate_evidence_assurance(mapping["evidence_assurance"]),
        "verification_status": _validate_verification_status(
            mapping["verification_status"]
        ),
    }
    if "model_confidence" in mapping:
        result["model_confidence"] = _validate_model_confidence(
            mapping["model_confidence"]
        )
    return result


def _validate_evidence_assurance(value: Any) -> dict[str, Any]:
    mapping = _require_mapping(value, "assurance.evidence_assurance")
    _require_keys(
        mapping, _EVIDENCE_ASSURANCE_REQUIRED, "assurance.evidence_assurance"
    )
    _reject_unknown_keys(
        mapping,
        _EVIDENCE_ASSURANCE_REQUIRED + _EVIDENCE_ASSURANCE_OPTIONAL,
        "assurance.evidence_assurance",
    )
    result: dict[str, Any] = {
        "provenance_status": _require_allowed_provenance(
            mapping["provenance_status"], "assurance.evidence_assurance.provenance_status"
        ),
        "corroboration_status": _require_non_empty_string(
            mapping["corroboration_status"],
            "assurance.evidence_assurance.corroboration_status",
        ),
        "missing_evidence_recorded": _require_bool(
            mapping["missing_evidence_recorded"],
            "assurance.evidence_assurance.missing_evidence_recorded",
        ),
    }
    if "contradiction_recorded" in mapping:
        result["contradiction_recorded"] = _require_bool(
            mapping["contradiction_recorded"],
            "assurance.evidence_assurance.contradiction_recorded",
        )
    return result


def _validate_verification_status(value: Any) -> dict[str, Any]:
    mapping = _require_mapping(value, "assurance.verification_status")
    _require_keys(
        mapping, _VERIFICATION_STATUS_REQUIRED, "assurance.verification_status"
    )
    _reject_unknown_keys(
        mapping,
        _VERIFICATION_STATUS_REQUIRED + _VERIFICATION_STATUS_OPTIONAL,
        "assurance.verification_status",
    )
    result: dict[str, Any] = {
        "trace_verified": _require_bool(
            mapping["trace_verified"], "assurance.verification_status.trace_verified"
        )
    }
    if result["trace_verified"] is True:
        raise DecisionTraceProducerError(
            "assurance.verification_status.trace_verified true is not authorized for this profile"
        )
    if "verification_references" in mapping:
        result["verification_references"] = _validate_reference_list(
            mapping["verification_references"],
            "assurance.verification_status.verification_references",
            allowed_classes=IDENTIFIABLE_REFERENCE_CLASSES,
        )
    return result


def _validate_model_confidence(value: Any) -> dict[str, Any]:
    mapping = _require_mapping(value, "assurance.model_confidence")
    _require_keys(mapping, _MODEL_CONFIDENCE_REQUIRED, "assurance.model_confidence")
    _reject_unknown_keys(
        mapping,
        _MODEL_CONFIDENCE_REQUIRED + _MODEL_CONFIDENCE_OPTIONAL,
        "assurance.model_confidence",
    )
    representation = mapping["representation"]
    if representation != MODEL_CONFIDENCE_REPRESENTATION:
        raise DecisionTraceProducerError(
            "assurance.model_confidence.representation must be model_self_report"
        )
    result: dict[str, Any] = {"representation": MODEL_CONFIDENCE_REPRESENTATION}
    if "reported_label" in mapping:
        result["reported_label"] = _require_non_empty_string(
            mapping["reported_label"], "assurance.model_confidence.reported_label"
        )
    if "reported_numeric" in mapping:
        numeric = mapping["reported_numeric"]
        if isinstance(numeric, bool) or not isinstance(numeric, (int, float)):
            raise DecisionTraceProducerError(
                "assurance.model_confidence.reported_numeric is invalid"
            )
        result["reported_numeric"] = numeric
    return result


def _validate_human_review(value: Any) -> dict[str, Any]:
    mapping = _require_mapping(value, "human_review")
    _require_keys(mapping, _HUMAN_REVIEW_REQUIRED, "human_review")
    _reject_unknown_keys(
        mapping, _HUMAN_REVIEW_REQUIRED + _HUMAN_REVIEW_OPTIONAL, "human_review"
    )
    result: dict[str, Any] = {
        "review_required": _require_bool(
            mapping["review_required"], "human_review.review_required"
        )
    }
    if "review_status" in mapping:
        result["review_status"] = _require_non_empty_string(
            mapping["review_status"], "human_review.review_status"
        )
    if "review_reference" in mapping:
        result["review_reference"] = _copy_identifiable_reference(
            mapping["review_reference"],
            "human_review.review_reference",
            allowed_classes=IDENTIFIABLE_REFERENCE_CLASSES,
        )
    return result


def _validate_action_posture(value: Any) -> dict[str, Any]:
    mapping = _require_mapping(value, "action_posture")
    _require_keys(mapping, _ACTION_POSTURE_REQUIRED, "action_posture")
    _reject_unknown_keys(
        mapping, _ACTION_POSTURE_REQUIRED + _ACTION_POSTURE_OPTIONAL, "action_posture"
    )
    if "non_executory" in mapping and mapping["non_executory"] is not True:
        raise DecisionTraceProducerError(
            "action_posture.non_executory must be the frozen v0 safety constant true"
        )
    actions = _require_list(mapping["prohibited_actions"], "action_posture.prohibited_actions")
    if len(actions) < 1:
        raise DecisionTraceProducerError(
            "action_posture.prohibited_actions requires at least 1 item"
        )
    return {
        "prohibited_actions": [
            _require_non_empty_string(
                item, f"action_posture.prohibited_actions[{index}]"
            )
            for index, item in enumerate(actions)
        ]
    }


def _validate_replay(value: Any) -> dict[str, Any]:
    mapping = _require_mapping(value, "replay")
    _reject_unknown_keys(mapping, _REPLAY_OPTIONAL, "replay")
    result: dict[str, Any] = {}
    for key in ("replay_reference", "explanation_artifact_ref"):
        if key in mapping:
            result[key] = _copy_identifiable_reference(
                mapping[key],
                f"replay.{key}",
                allowed_classes=IDENTIFIABLE_REFERENCE_CLASSES,
            )
    if "verification_references" in mapping:
        result["verification_references"] = _validate_reference_list(
            mapping["verification_references"],
            "replay.verification_references",
            allowed_classes=IDENTIFIABLE_REFERENCE_CLASSES,
        )
    return result


def _validate_integrity(value: Any) -> dict[str, Any]:
    mapping = _require_mapping(value, "integrity")
    _require_keys(mapping, _INTEGRITY_REQUIRED, "integrity")
    _reject_unknown_keys(mapping, _INTEGRITY_REQUIRED, "integrity")
    if mapping["canonicalization_status"] != INTEGRITY_CANONICALIZATION_STATUS:
        raise DecisionTraceProducerError(
            "integrity.canonicalization_status must be NOT_CANONICALIZED"
        )
    return {
        "algorithm": _require_non_empty_string(mapping["algorithm"], "integrity.algorithm"),
        "value": _require_non_empty_string(mapping["value"], "integrity.value"),
        "canonicalization_status": INTEGRITY_CANONICALIZATION_STATUS,
    }


def _validate_reference_list(
    value: Any,
    label: str,
    *,
    allowed_classes: frozenset[str],
    required_class: str | None = None,
) -> list[dict[str, Any]]:
    items = _require_list(value, label)
    return [
        _copy_identifiable_reference(
            item,
            f"{label}[{index}]",
            allowed_classes=allowed_classes,
            required_class=required_class,
        )
        for index, item in enumerate(items)
    ]


def _copy_identifiable_reference(
    value: Any,
    label: str,
    *,
    allowed_classes: frozenset[str],
    required_class: str | None = None,
) -> dict[str, Any]:
    mapping = _require_mapping(value, label)
    extra = {str(key) for key in mapping.keys()} - _IDENTIFIABLE_REFERENCE_KEYS
    if extra:
        raise DecisionTraceProducerError(
            f"{label} unsupported field: " + ", ".join(sorted(extra))
        )
    for key in ("reference_id", "reference_class", "provenance_status"):
        if key not in mapping:
            raise DecisionTraceProducerError(f"{label} missing field: {key}")
    if "locator" not in mapping and "content_address" not in mapping:
        raise DecisionTraceProducerError(
            f"{label} requires locator or content_address"
        )
    if "content_address" in mapping and "content_address_algorithm" not in mapping:
        raise DecisionTraceProducerError(
            f"{label} content_address requires content_address_algorithm"
        )
    if "content_address_algorithm" in mapping and "content_address" not in mapping:
        raise DecisionTraceProducerError(
            f"{label} content_address_algorithm requires content_address"
        )
    reference_class = mapping["reference_class"]
    if required_class is not None and reference_class != required_class:
        if (
            required_class == REFERENCE_CLASS_OBSERVATION
            and reference_class == REFERENCE_CLASS_INTERPRETATION
        ):
            raise DecisionTraceProducerError(
                f"{label} interpretation cannot become Observation"
            )
        raise DecisionTraceProducerError(
            f"{label} reference_class must be {required_class}"
        )
    if reference_class not in allowed_classes:
        if (
            reference_class == REFERENCE_CLASS_INTERPRETATION
            and allowed_classes == EVIDENCE_OR_OBSERVATION_CLASSES
        ):
            raise DecisionTraceProducerError(
                f"{label} Interpretation cannot be used as evidence"
            )
        raise DecisionTraceProducerError(f"{label} unsupported reference_class")
    result: dict[str, Any] = {
        "reference_id": _require_non_empty_string(
            mapping["reference_id"], f"{label}.reference_id"
        ),
        "reference_class": reference_class,
        "provenance_status": _require_allowed_provenance(
            mapping["provenance_status"], f"{label}.provenance_status"
        ),
    }
    if "locator" in mapping:
        result["locator"] = _require_non_empty_string(mapping["locator"], f"{label}.locator")
    if "content_address" in mapping:
        result["content_address"] = _require_non_empty_string(
            mapping["content_address"], f"{label}.content_address"
        )
        result["content_address_algorithm"] = _require_non_empty_string(
            mapping["content_address_algorithm"], f"{label}.content_address_algorithm"
        )
    if "temporal_basis" in mapping:
        result["temporal_basis"] = _require_non_empty_string(
            mapping["temporal_basis"], f"{label}.temporal_basis"
        )
    if "notes" in mapping:
        result["notes"] = _require_non_empty_string(mapping["notes"], f"{label}.notes")
    return result


def _require_allowed_provenance(value: Any, label: str) -> str:
    if value == "verified":
        raise DecisionTraceProducerError(
            f"{label} provenance_status verified is not authorized for this profile"
        )
    if value not in ALLOWED_PROVENANCE_STATUSES:
        raise DecisionTraceProducerError(f"{label} unsupported provenance_status")
    return value


def _reject_gate_disposition(value: str) -> None:
    stripped = value.strip()
    token = stripped.split(".")[-1]
    if stripped in _GATE_DISPOSITION_TOKENS or token in _GATE_DISPOSITION_TOKENS:
        raise DecisionTraceProducerError(
            "Guard/Gate outcomes are not accepted as substitute final disposition"
        )
    if stripped.upper() in {item.upper() for item in _GATE_DISPOSITION_TOKENS}:
        raise DecisionTraceProducerError(
            "Guard/Gate outcomes are not accepted as substitute final disposition"
        )


def _looks_like_cad_or_bridge_posture_as_evidence(item: Mapping[str, Any]) -> bool:
    blob = " ".join(
        str(item.get(key, ""))
        for key in ("reference_id", "locator", "notes", "content_address")
    ).lower()
    if blob.strip() == "bridge_inadmissible":
        return True
    return any(marker in blob for marker in _CAD_EVIDENCE_MARKERS)


def _reject_forbidden_keys(value: Any) -> None:
    if isinstance(value, Mapping):
        for key, nested in value.items():
            name = str(key)
            if name in _HIDDEN_COT_KEYS:
                raise DecisionTraceProducerError(
                    f"hidden reasoning field is not authorized: {name}"
                )
            if name in _PERMISSION_KEYS:
                raise DecisionTraceProducerError(
                    f"execution permission field is not authorized: {name}"
                )
            if name in _AUTHORITY_CLAIM_KEYS or name in _OBSERVER_ADMISSION_KEYS:
                raise DecisionTraceProducerError(
                    f"authority-like claim is not authorized: {name}"
                )
            if name in _GUARD_GATE_FIELD_KEYS:
                raise DecisionTraceProducerError(
                    f"Guard/Gate field is not authorized: {name}"
                )
            if name in _CONFIDENCE_AS_AUTHORITY_KEYS:
                raise DecisionTraceProducerError(
                    "model confidence cannot be used as evidence authority"
                )
            _reject_forbidden_keys(nested)
    elif isinstance(value, list):
        for nested in value:
            _reject_forbidden_keys(nested)


def _reject_chronicle_record_v0(document: Mapping[str, Any]) -> None:
    overlap = {str(key) for key in document.keys()} & _CHRONICLE_RECORD_V0_KEYS
    if overlap:
        raise DecisionTraceProducerError(
            "runtime ChronicleRecordV0-shaped input is not authorized"
        )


def _require_mapping(value: Any, label: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise DecisionTraceProducerError(f"{label} must be a mapping")
    _reject_forbidden_keys(value)
    return value


def _require_list(value: Any, label: str) -> list[Any]:
    if not isinstance(value, list):
        raise DecisionTraceProducerError(f"{label} must be a list")
    return value


def _require_keys(mapping: Mapping[str, Any], required: tuple[str, ...], label: str) -> None:
    missing = [key for key in required if key not in mapping]
    if missing:
        raise DecisionTraceProducerError(
            f"{label} missing field: " + ", ".join(missing)
        )


def _reject_unknown_keys(
    mapping: Mapping[str, Any], allowed: tuple[str, ...] | frozenset[str], label: str
) -> None:
    extra = {str(key) for key in mapping.keys()} - set(allowed)
    if extra:
        raise DecisionTraceProducerError(
            f"{label} unsupported field: " + ", ".join(sorted(extra))
        )


def _require_non_empty_string(value: Any, label: str) -> str:
    if not isinstance(value, str) or value == "":
        raise DecisionTraceProducerError(f"{label} must be a non-empty string")
    return value


def _require_bool(value: Any, label: str) -> bool:
    if not isinstance(value, bool):
        raise DecisionTraceProducerError(f"{label} must be a boolean")
    return value


def _json_copy(value: Any) -> Any:
    if isinstance(value, Mapping):
        return {str(key): _json_copy(nested) for key, nested in value.items()}
    if isinstance(value, list):
        return [_json_copy(nested) for nested in value]
    return value
