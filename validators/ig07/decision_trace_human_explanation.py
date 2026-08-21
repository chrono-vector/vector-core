"""IG-07-A pure in-memory Decision Trace human explanation v0.

Given an explicit Decision Trace v0 mapping plus caller-supplied explanation
identity, return a separate structured human-explanation record and render
deterministic UTF-8 Markdown from that record only.

This is derived presentation only. It is not chain-of-thought, hidden
rationale, model introspection, truth verification, evidence admission,
replay, Weaver witness, execution authority, or runtime output.

Hidden reasoning keys are rejected. Intermediate dispositions may be
restated only as recorded inspectable process steps. Optional notes are
external recorded annotations only.

The source Decision Trace is not mutated. replay.explanation_artifact_ref
is not written.
"""

from __future__ import annotations

from typing import Any, Mapping

RECORD_CLASS = "DecisionTraceHumanExplanation"
EXPLANATION_SCOPE = "pure_in_memory_decision_trace_human_explanation_v0"
NONE_RECORDED = "None recorded."
STEP_LABEL = "recorded inspectable process step"
NOTE_LABEL = "external recorded annotation"
PROCESS_CONCLUSION_LABEL = "Recorded process conclusion"
PROCESS_CONCLUSION_NON_EXECUTION = (
    "Recorded process conclusion does not authorize execution."
)
RECORDED_LABEL_QUALIFIER = "recorded label"
PROVENANCE_NOT_PROOF = (
    "Recorded verification labels are not proof supplied by this explanation."
)
SCHEMA_VALID_NOT_TRUTH = "Schema-valid does not mean true."
PROVENANCE_NOT_EXTERNAL_TRUTH = (
    "Provenance labels do not establish external truth."
)
NO_VERIFICATION = "This explanation performs no verification."
NO_REPLAY = "This explanation performs no replay."
REVIEW_REQUIRED_NOT_APPROVED = (
    "Review required does not mean approved or completed."
)

HIDDEN_REASONING_KEYS = frozenset(
    {
        "chain_of_thought",
        "private_reasoning",
        "hidden_rationale",
        "internal_monologue",
    }
)

DT_REQUIRED_KEYS = (
    "artifact_class",
    "plane_adjacency",
    "schema_id",
    "schema_version",
    "bridge_posture",
    "artifact_non_claims",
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
DT_OPTIONAL_KEYS = frozenset({"replay", "integrity"})
DT_ARTIFACT_CLASS = "DecisionTrace"
DT_SCHEMA_ID = "vector-decision-trace-schema-v0"

SUBJECT_REQUIRED_KEYS = (
    "decision_subject",
    "decision_question",
    "declared_scope",
    "evaluation_scope",
)
INPUT_BOUNDARY_REQUIRED_KEYS = ("admitted_inputs", "refused_inputs")
INPUT_BOUNDARY_OPTIONAL_KEYS = (
    "observation_references",
    "interpretation_references",
    "prior_context_references",
)
EVIDENCE_REQUIRED_KEYS = (
    "used",
    "rejected",
    "missing",
    "contradictions",
    "corroboration_status",
)
CRITERIA_REQUIRED_KEYS = (
    "decision_process_version",
    "rule_set_version",
    "applied_criteria",
)
PROCESS_REQUIRED_KEYS = (
    "assumptions",
    "uncertainties",
    "intermediate_dispositions",
    "unresolved_questions",
    "final_disposition",
)
STEP_REQUIRED_KEYS = ("step_index", "step_type", "disposition")
STEP_OPTIONAL_KEYS = (
    "note",
    "rule_or_criterion_reference",
    "input_or_evidence_references",
    "uncertainty_reference",
    "contradiction_reference",
)
REFERENCE_PRESENTATION_ORDER = (
    "reference_id",
    "reference_class",
    "locator",
    "content_address",
    "content_address_algorithm",
    "provenance_status",
    "temporal_basis",
    "notes",
    "rejection_reason",
)

REQUIRED_MARKDOWN_SECTIONS = (
    "Decision Trace Human Explanation",
    "Source",
    "Subject",
    "Recorded Process Conclusion",
    "Inputs Considered",
    "Evidence",
    "Criteria",
    "Recorded Inspectable Process Steps",
    "Assumptions",
    "Uncertainties",
    "Unresolved Questions",
    "Human Review",
    "Action Posture",
    "Non-Claims",
)
OPTIONAL_MARKDOWN_SECTION_ASSURANCE = "Recorded Assurance / Verification Labels"
OPTIONAL_MARKDOWN_SECTION_REPLAY = "Recorded Replay References"

EXPLANATION_NON_CLAIMS = {
    "derived_presentation_only": True,
    "separate_from_source_decision_trace": True,
    "does_not_mutate_source_decision_trace": True,
    "does_not_write_explanation_artifact_ref": True,
    "does_not_expose_hidden_reasoning": True,
    "does_not_generate_hidden_reasoning": True,
    "inspectable_steps_are_not_hidden_reasoning": True,
    "does_not_invent_facts": True,
    "does_not_complete_missing_evidence": True,
    "does_not_admit_evidence": True,
    "does_not_perform_verification": True,
    "does_not_perform_replay": True,
    "does_not_claim_truth": True,
    "schema_valid_is_not_truth": True,
    "recorded_verification_labels_are_not_proof": True,
    "provenance_labels_do_not_establish_external_truth": True,
    "does_not_authorize_execution": True,
    "recorded_process_conclusion_does_not_authorize_execution": True,
    "human_review_required_does_not_mean_approved_or_completed": True,
    "does_not_use_llm_or_model": True,
    "does_not_resolve_locators": True,
    "does_not_fetch_sources": True,
    "does_not_query_git": True,
    "does_not_read_chronicle": True,
}

_EXPLANATION_ID_MAX = 128
_EXPLANATION_ID_CHARS = frozenset(
    "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789._:-"
)
_RECORD_REQUIRED_KEYS = (
    "record_class",
    "explanation_scope",
    "explanation_id",
    "source_decision_trace_id",
    "subject",
    "recorded_process_conclusion",
    "inputs_considered",
    "evidence_summary",
    "criteria_summary",
    "recorded_inspectable_steps",
    "assumptions",
    "uncertainties",
    "unresolved_questions",
    "human_review",
    "action_posture",
    "non_claims",
)


class DecisionTraceHumanExplanationError(ValueError):
    """Fail-closed rejection of an unusable human-explanation request."""


def build_decision_trace_human_explanation_record(
    trace: Mapping[str, Any],
    *,
    explanation_id: Any,
) -> dict[str, Any]:
    """Return a separate structured human-explanation record.

    Derives only from recorded Decision Trace v0 fields. Does not mutate the
    source trace. Does not invent facts, hidden reasoning, verification,
    replay, or execution authority.
    """
    request = validate_decision_trace_human_explanation_request(
        trace,
        explanation_id=explanation_id,
    )
    source = request["trace"]
    identity = source["identity"]
    process = source["process"]
    record: dict[str, Any] = {
        "record_class": RECORD_CLASS,
        "explanation_scope": EXPLANATION_SCOPE,
        "explanation_id": request["explanation_id"],
        "source_decision_trace_id": identity["decision_trace_id"],
        "subject": _subject_summary(source["subject"]),
        "recorded_process_conclusion": _process_conclusion(process),
        "inputs_considered": _inputs_considered(source["input_boundary"]),
        "evidence_summary": _evidence_summary(source["evidence"]),
        "criteria_summary": _criteria_summary(source["criteria"]),
        "recorded_inspectable_steps": _inspectable_steps(
            process["intermediate_dispositions"]
        ),
        "assumptions": _json_copy(process["assumptions"]),
        "uncertainties": _json_copy(process["uncertainties"]),
        "unresolved_questions": _json_copy(process["unresolved_questions"]),
        "human_review": _human_review(source["human_review"]),
        "action_posture": _action_posture(source["action_posture"]),
        "non_claims": _non_claims(source["artifact_non_claims"]),
    }
    recorded_source = _source_labels(source)
    if recorded_source:
        record["source_labels"] = recorded_source
    recorded_assurance = _recorded_assurance(source)
    if recorded_assurance is not None:
        record["recorded_assurance"] = recorded_assurance
    recorded_replay = _recorded_replay(source)
    if recorded_replay is not None:
        record["recorded_replay"] = recorded_replay
    return record


def render_decision_trace_human_explanation_markdown(
    explanation_record: Mapping[str, Any],
) -> str:
    """Render deterministic UTF-8 Markdown from an explanation record only."""
    record = _validate_explanation_record(explanation_record)
    lines: list[str] = []
    _render_title(lines, record)
    _render_source(lines, record)
    _render_subject(lines, record["subject"])
    _render_process_conclusion(lines, record["recorded_process_conclusion"])
    _render_inputs(lines, record["inputs_considered"])
    _render_evidence(lines, record["evidence_summary"])
    _render_criteria(lines, record["criteria_summary"])
    _render_steps(lines, record["recorded_inspectable_steps"])
    _render_string_list_section(lines, "Assumptions", record["assumptions"])
    _render_string_list_section(lines, "Uncertainties", record["uncertainties"])
    _render_string_list_section(
        lines, "Unresolved Questions", record["unresolved_questions"]
    )
    _render_human_review(lines, record["human_review"])
    _render_action_posture(lines, record["action_posture"])
    if "recorded_assurance" in record:
        _render_assurance(lines, record["recorded_assurance"])
    if "recorded_replay" in record:
        _render_replay(lines, record["recorded_replay"])
    _render_non_claims(lines, record["non_claims"])
    return "\n".join(lines) + "\n"


def validate_decision_trace_human_explanation_request(
    trace: Mapping[str, Any],
    *,
    explanation_id: Any,
) -> dict[str, Any]:
    """Validate request arguments. Fail closed on unusable request shape."""
    if not isinstance(trace, Mapping):
        raise DecisionTraceHumanExplanationError("trace must be a mapping")
    _reject_hidden_reasoning(trace)
    _validate_decision_trace(trace)
    return {
        "trace": _json_copy(trace),
        "explanation_id": _require_explanation_id(explanation_id),
    }


def _validate_decision_trace(trace: Mapping[str, Any]) -> None:
    extra = {str(key) for key in trace.keys()} - set(DT_REQUIRED_KEYS) - DT_OPTIONAL_KEYS
    if extra:
        raise DecisionTraceHumanExplanationError(
            "unsupported Decision Trace field: " + ", ".join(sorted(extra))
        )
    missing = [key for key in DT_REQUIRED_KEYS if key not in trace]
    if missing:
        raise DecisionTraceHumanExplanationError(
            "missing Decision Trace field: " + ", ".join(missing)
        )
    if trace.get("artifact_class") != DT_ARTIFACT_CLASS:
        raise DecisionTraceHumanExplanationError(
            "artifact_class must be DecisionTrace"
        )
    if trace.get("schema_id") != DT_SCHEMA_ID:
        raise DecisionTraceHumanExplanationError(
            "schema_id must be vector-decision-trace-schema-v0"
        )
    identity = _require_mapping(trace.get("identity"), "identity")
    _require_non_empty_string(identity.get("decision_trace_id"), "identity.decision_trace_id")
    _require_mapping(identity.get("producer"), "identity.producer")
    _validate_subject(trace.get("subject"))
    _require_list(trace.get("authority_references"), "authority_references")
    _validate_input_boundary(trace.get("input_boundary"))
    _validate_evidence(trace.get("evidence"))
    _validate_criteria(trace.get("criteria"))
    _validate_process(trace.get("process"))
    _require_mapping(trace.get("assurance"), "assurance")
    _validate_human_review(trace.get("human_review"))
    _validate_action_posture(trace.get("action_posture"))
    _require_mapping(trace.get("artifact_non_claims"), "artifact_non_claims")
    if "replay" in trace:
        _require_mapping(trace.get("replay"), "replay")
    if "integrity" in trace:
        _require_mapping(trace.get("integrity"), "integrity")


def _validate_subject(value: Any) -> None:
    subject = _require_mapping(value, "subject")
    for key in SUBJECT_REQUIRED_KEYS:
        if key not in subject:
            raise DecisionTraceHumanExplanationError(f"missing field: subject.{key}")
    _require_non_empty_string(subject.get("decision_subject"), "subject.decision_subject")
    _require_non_empty_string(
        subject.get("decision_question"), "subject.decision_question"
    )
    declared = _require_mapping(subject.get("declared_scope"), "subject.declared_scope")
    _require_non_empty_string(
        declared.get("description"), "subject.declared_scope.description"
    )
    if "exclusions" in declared:
        _require_string_list(declared.get("exclusions"), "subject.declared_scope.exclusions")
    _require_non_empty_string(
        subject.get("evaluation_scope"), "subject.evaluation_scope"
    )


def _validate_input_boundary(value: Any) -> None:
    boundary = _require_mapping(value, "input_boundary")
    for key in INPUT_BOUNDARY_REQUIRED_KEYS:
        if key not in boundary:
            raise DecisionTraceHumanExplanationError(f"missing field: input_boundary.{key}")
        _require_list(boundary.get(key), f"input_boundary.{key}")
    for key in INPUT_BOUNDARY_OPTIONAL_KEYS:
        if key in boundary:
            _require_list(boundary.get(key), f"input_boundary.{key}")


def _validate_evidence(value: Any) -> None:
    evidence = _require_mapping(value, "evidence")
    for key in EVIDENCE_REQUIRED_KEYS:
        if key not in evidence:
            raise DecisionTraceHumanExplanationError(f"missing field: evidence.{key}")
    for key in ("used", "rejected", "missing", "contradictions"):
        _require_list(evidence.get(key), f"evidence.{key}")
    _require_non_empty_string(
        evidence.get("corroboration_status"), "evidence.corroboration_status"
    )
    for index, item in enumerate(evidence["rejected"]):
        rejected = _require_mapping(item, f"evidence.rejected[{index}]")
        if "rejection_reason" in rejected:
            _require_non_empty_string(
                rejected.get("rejection_reason"),
                f"evidence.rejected[{index}].rejection_reason",
            )


def _validate_criteria(value: Any) -> None:
    criteria = _require_mapping(value, "criteria")
    for key in CRITERIA_REQUIRED_KEYS:
        if key not in criteria:
            raise DecisionTraceHumanExplanationError(f"missing field: criteria.{key}")
    _require_non_empty_string(
        criteria.get("decision_process_version"), "criteria.decision_process_version"
    )
    _require_non_empty_string(
        criteria.get("rule_set_version"), "criteria.rule_set_version"
    )
    applied = _require_list(criteria.get("applied_criteria"), "criteria.applied_criteria")
    if not applied:
        raise DecisionTraceHumanExplanationError(
            "criteria.applied_criteria must not be empty"
        )
    if "rule_results" in criteria:
        _require_string_list(criteria.get("rule_results"), "criteria.rule_results")


def _validate_process(value: Any) -> None:
    process = _require_mapping(value, "process")
    for key in PROCESS_REQUIRED_KEYS:
        if key not in process:
            raise DecisionTraceHumanExplanationError(f"missing field: process.{key}")
    _require_string_list(process.get("assumptions"), "process.assumptions")
    _require_string_list(process.get("uncertainties"), "process.uncertainties")
    _require_string_list(
        process.get("unresolved_questions"), "process.unresolved_questions"
    )
    _require_non_empty_string(
        process.get("final_disposition"), "process.final_disposition"
    )
    steps = _require_list(
        process.get("intermediate_dispositions"), "process.intermediate_dispositions"
    )
    if not steps:
        raise DecisionTraceHumanExplanationError(
            "process.intermediate_dispositions must not be empty"
        )
    for index, item in enumerate(steps):
        step = _require_mapping(item, f"process.intermediate_dispositions[{index}]")
        for key in STEP_REQUIRED_KEYS:
            if key not in step:
                raise DecisionTraceHumanExplanationError(
                    f"missing field: process.intermediate_dispositions[{index}].{key}"
                )
        if not isinstance(step.get("step_index"), int) or isinstance(
            step.get("step_index"), bool
        ):
            raise DecisionTraceHumanExplanationError(
                f"process.intermediate_dispositions[{index}].step_index must be an integer"
            )
        _require_non_empty_string(
            step.get("step_type"),
            f"process.intermediate_dispositions[{index}].step_type",
        )
        _require_non_empty_string(
            step.get("disposition"),
            f"process.intermediate_dispositions[{index}].disposition",
        )
        if "note" in step:
            _require_non_empty_string(
                step.get("note"),
                f"process.intermediate_dispositions[{index}].note",
            )
    if "decision_state" in process:
        state = _require_mapping(process.get("decision_state"), "process.decision_state")
        _require_non_empty_string(state.get("value"), "process.decision_state.value")


def _validate_human_review(value: Any) -> None:
    review = _require_mapping(value, "human_review")
    if "review_required" not in review:
        raise DecisionTraceHumanExplanationError(
            "missing field: human_review.review_required"
        )
    if not isinstance(review.get("review_required"), bool):
        raise DecisionTraceHumanExplanationError(
            "human_review.review_required must be a boolean"
        )
    if "review_status" in review:
        _require_non_empty_string(
            review.get("review_status"), "human_review.review_status"
        )


def _validate_action_posture(value: Any) -> None:
    posture = _require_mapping(value, "action_posture")
    if posture.get("non_executory") is not True:
        raise DecisionTraceHumanExplanationError(
            "action_posture.non_executory must be true"
        )
    prohibited = _require_string_list(
        posture.get("prohibited_actions"), "action_posture.prohibited_actions"
    )
    if not prohibited:
        raise DecisionTraceHumanExplanationError(
            "action_posture.prohibited_actions must not be empty"
        )


def _validate_explanation_record(value: Any) -> dict[str, Any]:
    if not isinstance(value, Mapping):
        raise DecisionTraceHumanExplanationError(
            "explanation_record must be a mapping"
        )
    _reject_hidden_reasoning(value)
    record = _json_copy(value)
    missing = [key for key in _RECORD_REQUIRED_KEYS if key not in record]
    if missing:
        raise DecisionTraceHumanExplanationError(
            "missing explanation field: " + ", ".join(missing)
        )
    if record.get("record_class") != RECORD_CLASS:
        raise DecisionTraceHumanExplanationError(
            "record_class must be DecisionTraceHumanExplanation"
        )
    if record.get("explanation_scope") != EXPLANATION_SCOPE:
        raise DecisionTraceHumanExplanationError(
            "unsupported explanation_scope"
        )
    return record


def _subject_summary(subject: Mapping[str, Any]) -> dict[str, Any]:
    summary = {
        "decision_subject": subject["decision_subject"],
        "decision_question": subject["decision_question"],
        "declared_scope": _json_copy(subject["declared_scope"]),
        "evaluation_scope": subject["evaluation_scope"],
    }
    if "comparison_rules" in subject:
        summary["comparison_rules"] = _json_copy(subject["comparison_rules"])
    return summary


def _process_conclusion(process: Mapping[str, Any]) -> dict[str, Any]:
    conclusion = {
        "label": PROCESS_CONCLUSION_LABEL,
        "final_disposition": process["final_disposition"],
        "does_not_authorize_execution": True,
    }
    if "decision_state" in process:
        conclusion["decision_state"] = {
            "value": process["decision_state"]["value"],
            "enumeration_status": process["decision_state"].get(
                "enumeration_status"
            ),
            "recorded_label_only": True,
        }
    return conclusion


def _inputs_considered(boundary: Mapping[str, Any]) -> dict[str, Any]:
    inputs = {
        "admitted_inputs": _json_copy(boundary["admitted_inputs"]),
        "refused_inputs": _json_copy(boundary["refused_inputs"]),
    }
    for key in INPUT_BOUNDARY_OPTIONAL_KEYS:
        if key in boundary:
            inputs[key] = _json_copy(boundary[key])
    return inputs


def _evidence_summary(evidence: Mapping[str, Any]) -> dict[str, Any]:
    return {
        "used": _json_copy(evidence["used"]),
        "rejected": _json_copy(evidence["rejected"]),
        "missing": _json_copy(evidence["missing"]),
        "contradictions": _json_copy(evidence["contradictions"]),
        "corroboration_status": evidence["corroboration_status"],
        "used_is_recorded_only": True,
        "missing_remains_missing": True,
        "contradictions_remain_recorded": True,
    }


def _criteria_summary(criteria: Mapping[str, Any]) -> dict[str, Any]:
    summary = {
        "decision_process_version": criteria["decision_process_version"],
        "rule_set_version": criteria["rule_set_version"],
        "applied_criteria": _json_copy(criteria["applied_criteria"]),
    }
    if "rule_results" in criteria:
        summary["rule_results"] = _json_copy(criteria["rule_results"])
    return summary


def _inspectable_steps(steps: list[Any]) -> list[dict[str, Any]]:
    rendered: list[dict[str, Any]] = []
    for item in steps:
        step = {
            "step_index": item["step_index"],
            "step_type": item["step_type"],
            "disposition": item["disposition"],
            "label": STEP_LABEL,
        }
        if "note" in item:
            step["note"] = item["note"]
            step["note_label"] = NOTE_LABEL
        for key in STEP_OPTIONAL_KEYS:
            if key == "note":
                continue
            if key in item:
                step[key] = _json_copy(item[key])
        rendered.append(step)
    return rendered


def _human_review(review: Mapping[str, Any]) -> dict[str, Any]:
    summary = {
        "review_required": review["review_required"],
        "does_not_mean_approved_or_completed": True,
    }
    if "review_status" in review:
        summary["review_status"] = review["review_status"]
        summary["review_status_is_recorded_label"] = True
    if "review_reference" in review:
        summary["review_reference"] = _json_copy(review["review_reference"])
    return summary


def _action_posture(posture: Mapping[str, Any]) -> dict[str, Any]:
    return {
        "non_executory": True,
        "prohibited_actions": _json_copy(posture["prohibited_actions"]),
    }


def _non_claims(artifact_non_claims: Mapping[str, Any]) -> dict[str, Any]:
    claims = dict(EXPLANATION_NON_CLAIMS)
    claims["source_artifact_non_claims"] = _json_copy(artifact_non_claims)
    return claims


def _source_labels(source: Mapping[str, Any]) -> dict[str, Any]:
    labels: dict[str, Any] = {
        "artifact_class": source["artifact_class"],
        "schema_id": source["schema_id"],
        "schema_version": source["schema_version"],
        "bridge_posture": source["bridge_posture"],
        "plane_adjacency": source["plane_adjacency"],
    }
    identity = source["identity"]
    if "producer" in identity:
        labels["producer"] = _json_copy(identity["producer"])
    if "decision_engine" in identity:
        labels["decision_engine"] = _json_copy(identity["decision_engine"])
    if "temporal_basis" in identity:
        labels["temporal_basis"] = _json_copy(identity["temporal_basis"])
    if "integrity" in source:
        labels["integrity"] = _json_copy(source["integrity"])
    labels["schema_valid_is_not_truth"] = True
    return labels


def _recorded_assurance(source: Mapping[str, Any]) -> dict[str, Any] | None:
    assurance = source.get("assurance")
    if not isinstance(assurance, Mapping):
        return None
    recorded = {
        "recorded_label_only": True,
        "verification_labels_are_not_proof": True,
    }
    evidence_assurance = assurance.get("evidence_assurance")
    if isinstance(evidence_assurance, Mapping):
        recorded["evidence_assurance"] = _json_copy(evidence_assurance)
    verification_status = assurance.get("verification_status")
    if isinstance(verification_status, Mapping):
        recorded["verification_status"] = _json_copy(verification_status)
    if "model_confidence" in assurance:
        recorded["model_confidence"] = _json_copy(assurance["model_confidence"])
    return recorded


def _recorded_replay(source: Mapping[str, Any]) -> dict[str, Any] | None:
    if "replay" not in source:
        return None
    replay = source["replay"]
    if not isinstance(replay, Mapping):
        return None
    recorded = {
        "recorded_pointers_only": True,
        "replay_is_not_executed": True,
    }
    if "replay_reference" in replay:
        recorded["replay_reference"] = _json_copy(replay["replay_reference"])
    if "verification_references" in replay:
        recorded["verification_references"] = _json_copy(
            replay["verification_references"]
        )
    if "explanation_artifact_ref" in replay:
        recorded["explanation_artifact_ref"] = _json_copy(
            replay["explanation_artifact_ref"]
        )
        recorded["explanation_artifact_ref_is_source_recorded_only"] = True
    return recorded


def _render_title(lines: list[str], record: Mapping[str, Any]) -> None:
    lines.append("# Decision Trace Human Explanation")
    lines.append("")
    lines.append(f"- Record class: {record['record_class']}")
    lines.append(f"- Explanation scope: {record['explanation_scope']}")
    lines.append(f"- Explanation ID: {record['explanation_id']}")
    lines.append("")
    lines.append(
        "This explanation is derived presentation only. It is not evidence, "
        "verification, replay, or execution authority."
    )


def _render_source(lines: list[str], record: Mapping[str, Any]) -> None:
    lines.append("")
    lines.append("## Source")
    lines.append("")
    lines.append(
        f"- Source Decision Trace ID: {record['source_decision_trace_id']}"
    )
    labels = record.get("source_labels")
    if not isinstance(labels, Mapping):
        return
    for key in (
        "artifact_class",
        "schema_id",
        "schema_version",
        "bridge_posture",
        "plane_adjacency",
    ):
        if key in labels:
            lines.append(
                f"- {key}: {_render_scalar(labels[key])} ({RECORDED_LABEL_QUALIFIER})"
            )
    producer = labels.get("producer")
    if isinstance(producer, Mapping):
        lines.append("- Producer (recorded label):")
        _render_mapping_fields(lines, producer, indent="  ")
    engine = labels.get("decision_engine")
    if isinstance(engine, Mapping):
        lines.append("- Decision engine (recorded label):")
        _render_mapping_fields(lines, engine, indent="  ")
    temporal = labels.get("temporal_basis")
    if isinstance(temporal, Mapping):
        lines.append("- Temporal basis (recorded label):")
        _render_mapping_fields(lines, temporal, indent="  ")
    integrity = labels.get("integrity")
    if isinstance(integrity, Mapping):
        lines.append("- Integrity (recorded label):")
        _render_mapping_fields(lines, integrity, indent="  ")
    lines.append(f"- {SCHEMA_VALID_NOT_TRUTH}")


def _render_subject(lines: list[str], subject: Mapping[str, Any]) -> None:
    lines.append("")
    lines.append("## Subject")
    lines.append("")
    lines.append(f"- Decision subject: {subject['decision_subject']}")
    lines.append(f"- Decision question: {subject['decision_question']}")
    declared = subject["declared_scope"]
    lines.append(f"- Declared scope: {declared['description']}")
    exclusions = declared.get("exclusions")
    if isinstance(exclusions, list):
        if exclusions:
            lines.append("- Declared scope exclusions:")
            for item in exclusions:
                lines.append(f"  - {item}")
        else:
            lines.append(f"- Declared scope exclusions: {NONE_RECORDED}")
    lines.append(f"- Evaluation scope: {subject['evaluation_scope']}")


def _render_process_conclusion(
    lines: list[str], conclusion: Mapping[str, Any]
) -> None:
    lines.append("")
    lines.append("## Recorded Process Conclusion")
    lines.append("")
    lines.append(
        f"- {PROCESS_CONCLUSION_LABEL}: {conclusion['final_disposition']}"
    )
    state = conclusion.get("decision_state")
    if isinstance(state, Mapping) and "value" in state:
        lines.append(
            f"- Decision state: {state['value']} ({RECORDED_LABEL_QUALIFIER})"
        )
    lines.append("")
    lines.append(PROCESS_CONCLUSION_NON_EXECUTION)


def _render_inputs(lines: list[str], inputs: Mapping[str, Any]) -> None:
    lines.append("")
    lines.append("## Inputs Considered")
    _render_reference_list_section(
        lines, "Admitted inputs", inputs.get("admitted_inputs")
    )
    _render_reference_list_section(
        lines, "Refused inputs", inputs.get("refused_inputs")
    )
    for key, title in (
        ("observation_references", "Observation references"),
        ("interpretation_references", "Interpretation references"),
        ("prior_context_references", "Prior-context references"),
    ):
        if key in inputs:
            _render_reference_list_section(lines, title, inputs.get(key))


def _render_evidence(lines: list[str], evidence: Mapping[str, Any]) -> None:
    lines.append("")
    lines.append("## Evidence")
    _render_reference_list_section(
        lines, "Used (recorded only)", evidence.get("used")
    )
    _render_reference_list_section(
        lines, "Rejected", evidence.get("rejected")
    )
    missing = evidence.get("missing")
    lines.append("")
    lines.append("### Missing")
    lines.append("")
    if isinstance(missing, list) and missing:
        for item in missing:
            if isinstance(item, Mapping) and "description" in item:
                lines.append(f"- Missing (recorded as missing): {item['description']}")
            else:
                lines.append(f"- Missing (recorded as missing): {_render_scalar(item)}")
    else:
        lines.append(NONE_RECORDED)
    contradictions = evidence.get("contradictions")
    lines.append("")
    lines.append("### Contradictions")
    lines.append("")
    if isinstance(contradictions, list) and contradictions:
        for item in contradictions:
            if not isinstance(item, Mapping):
                lines.append(f"- Recorded contradiction: {_render_scalar(item)}")
                continue
            contradiction_id = item.get("contradiction_id", "")
            statement = item.get("statement")
            prefix = f"- Recorded contradiction {contradiction_id}"
            if statement:
                lines.append(f"{prefix}: {statement}")
            else:
                lines.append(prefix)
            references = item.get("references")
            if isinstance(references, list):
                for reference in references:
                    lines.append(
                        "  - "
                        + _render_reference_line(reference, recorded=True)
                    )
    else:
        lines.append(NONE_RECORDED)
    lines.append("")
    lines.append(
        f"- Corroboration status: {evidence['corroboration_status']} "
        f"({RECORDED_LABEL_QUALIFIER})"
    )


def _render_criteria(lines: list[str], criteria: Mapping[str, Any]) -> None:
    lines.append("")
    lines.append("## Criteria")
    lines.append("")
    lines.append(
        f"- Decision process version: {criteria['decision_process_version']} "
        f"({RECORDED_LABEL_QUALIFIER})"
    )
    lines.append(
        f"- Rule set version: {criteria['rule_set_version']} "
        f"({RECORDED_LABEL_QUALIFIER})"
    )
    applied = criteria.get("applied_criteria")
    lines.append("")
    lines.append("### Applied criteria")
    lines.append("")
    if isinstance(applied, list) and applied:
        for item in applied:
            if not isinstance(item, Mapping):
                lines.append(f"- {_render_scalar(item)}")
                continue
            criterion_id = item.get("criterion_id", "")
            rule_result = item.get("rule_result", "")
            status = item.get("admissibility_status")
            line = f"- Criterion {criterion_id}: {rule_result}"
            if status:
                line += f" (admissibility_status: {status}; {RECORDED_LABEL_QUALIFIER})"
            lines.append(line)
    else:
        lines.append(NONE_RECORDED)
    if "rule_results" in criteria:
        results = criteria.get("rule_results")
        lines.append("")
        lines.append("### Recorded rule results")
        lines.append("")
        if isinstance(results, list) and results:
            for item in results:
                lines.append(f"- {item}")
        else:
            lines.append(NONE_RECORDED)


def _render_steps(lines: list[str], steps: list[Any]) -> None:
    lines.append("")
    lines.append("## Recorded Inspectable Process Steps")
    lines.append("")
    if not steps:
        lines.append(NONE_RECORDED)
        return
    for item in steps:
        if not isinstance(item, Mapping):
            lines.append(f"- {_render_scalar(item)}")
            continue
        step_index = item["step_index"]
        step_type = item["step_type"]
        disposition = item["disposition"]
        lines.append(
            f"- Recorded step {step_index} — type: {step_type}, "
            f"disposition: {disposition}"
        )
        lines.append(f"  - Label: {item.get('label', STEP_LABEL)}")
        if "note" in item:
            lines.append(
                f"  - {item.get('note_label', NOTE_LABEL)}: {item['note']}"
            )
        for key in (
            "rule_or_criterion_reference",
            "uncertainty_reference",
            "contradiction_reference",
        ):
            if key in item:
                lines.append(
                    f"  - {key}: {_render_scalar(item[key])} "
                    f"(recorded reference)"
                )
        references = item.get("input_or_evidence_references")
        if isinstance(references, list):
            lines.append("  - input_or_evidence_references:")
            for reference in references:
                lines.append(
                    "    - " + _render_reference_line(reference, recorded=True)
                )


def _render_string_list_section(
    lines: list[str], title: str, values: Any
) -> None:
    lines.append("")
    lines.append(f"## {title}")
    lines.append("")
    if isinstance(values, list) and values:
        for item in values:
            lines.append(f"- {item}")
    else:
        lines.append(NONE_RECORDED)


def _render_human_review(lines: list[str], review: Mapping[str, Any]) -> None:
    lines.append("")
    lines.append("## Human Review")
    lines.append("")
    lines.append(
        f"- Review required: {_render_bool(review['review_required'])}"
    )
    if "review_status" in review:
        lines.append(
            f"- Review status: {review['review_status']} "
            f"({RECORDED_LABEL_QUALIFIER})"
        )
    if "review_reference" in review:
        lines.append(
            "- Review reference: "
            + _render_reference_line(review["review_reference"], recorded=True)
        )
    lines.append(f"- {REVIEW_REQUIRED_NOT_APPROVED}")


def _render_action_posture(lines: list[str], posture: Mapping[str, Any]) -> None:
    lines.append("")
    lines.append("## Action Posture")
    lines.append("")
    lines.append(
        f"- Non-executory: {_render_bool(posture['non_executory'])}"
    )
    prohibited = posture.get("prohibited_actions")
    lines.append("- Prohibited actions:")
    if isinstance(prohibited, list) and prohibited:
        for item in prohibited:
            lines.append(f"  - {item}")
    else:
        lines.append(f"  - {NONE_RECORDED}")
    lines.append(f"- {PROCESS_CONCLUSION_NON_EXECUTION}")


def _render_assurance(lines: list[str], assurance: Mapping[str, Any]) -> None:
    lines.append("")
    lines.append(f"## {OPTIONAL_MARKDOWN_SECTION_ASSURANCE}")
    lines.append("")
    lines.append(PROVENANCE_NOT_PROOF)
    lines.append(SCHEMA_VALID_NOT_TRUTH)
    lines.append(PROVENANCE_NOT_EXTERNAL_TRUTH)
    lines.append(NO_VERIFICATION)
    evidence_assurance = assurance.get("evidence_assurance")
    if isinstance(evidence_assurance, Mapping):
        provenance = evidence_assurance.get("provenance_status")
        if provenance is not None:
            lines.append(
                f"- Evidence-assurance provenance_status: {provenance} "
                f"({RECORDED_LABEL_QUALIFIER}; not proof)"
            )
        corroboration = evidence_assurance.get("corroboration_status")
        if corroboration is not None:
            lines.append(
                f"- Evidence-assurance corroboration_status: {corroboration} "
                f"({RECORDED_LABEL_QUALIFIER})"
            )
        if "missing_evidence_recorded" in evidence_assurance:
            lines.append(
                "- Missing evidence recorded: "
                f"{_render_bool(evidence_assurance['missing_evidence_recorded'])} "
                f"({RECORDED_LABEL_QUALIFIER})"
            )
        if "contradiction_recorded" in evidence_assurance:
            lines.append(
                "- Contradiction recorded: "
                f"{_render_bool(evidence_assurance['contradiction_recorded'])} "
                f"({RECORDED_LABEL_QUALIFIER})"
            )
    verification = assurance.get("verification_status")
    if isinstance(verification, Mapping) and "trace_verified" in verification:
        lines.append(
            "- Trace verified: "
            f"{_render_bool(verification['trace_verified'])} "
            f"({RECORDED_LABEL_QUALIFIER}; not proof)"
        )
        references = verification.get("verification_references")
        if isinstance(references, list):
            _render_reference_list_section(
                lines, "Verification references", references
            )
    confidence = assurance.get("model_confidence")
    if isinstance(confidence, Mapping):
        lines.append("- Model confidence (recorded label; not evidence authority):")
        _render_mapping_fields(lines, confidence, indent="  ")


def _render_replay(lines: list[str], replay: Mapping[str, Any]) -> None:
    lines.append("")
    lines.append(f"## {OPTIONAL_MARKDOWN_SECTION_REPLAY}")
    lines.append("")
    lines.append("Recorded replay pointers only.")
    lines.append(NO_REPLAY)
    if "replay_reference" in replay:
        lines.append(
            "- Replay reference: "
            + _render_reference_line(replay["replay_reference"], recorded=True)
        )
    if "verification_references" in replay:
        _render_reference_list_section(
            lines, "Replay verification references", replay.get("verification_references")
        )
    if "explanation_artifact_ref" in replay:
        lines.append(
            "- Source-recorded explanation artifact reference: "
            + _render_reference_line(
                replay["explanation_artifact_ref"], recorded=True
            )
        )


def _render_non_claims(lines: list[str], non_claims: Mapping[str, Any]) -> None:
    lines.append("")
    lines.append("## Non-Claims")
    lines.append("")
    lines.append(f"- {PROVENANCE_NOT_PROOF}")
    lines.append(f"- {SCHEMA_VALID_NOT_TRUTH}")
    lines.append(f"- {PROVENANCE_NOT_EXTERNAL_TRUTH}")
    lines.append(f"- {NO_VERIFICATION}")
    lines.append(f"- {NO_REPLAY}")
    lines.append(f"- {PROCESS_CONCLUSION_NON_EXECUTION}")
    source_claims = non_claims.get("source_artifact_non_claims")
    for key, value in non_claims.items():
        if key == "source_artifact_non_claims":
            continue
        lines.append(f"- {key}: {_render_scalar(value)}")
    if isinstance(source_claims, Mapping):
        lines.append("- Source artifact non-claims (recorded):")
        for key, value in source_claims.items():
            lines.append(f"  - {key}: {_render_scalar(value)}")


def _render_reference_list_section(
    lines: list[str], title: str, values: Any
) -> None:
    lines.append("")
    lines.append(f"### {title}")
    lines.append("")
    if isinstance(values, list) and values:
        for item in values:
            lines.append("- " + _render_reference_line(item, recorded=True))
    else:
        lines.append(NONE_RECORDED)


def _render_reference_line(value: Any, *, recorded: bool) -> str:
    if not isinstance(value, Mapping):
        return _render_scalar(value)
    parts: list[str] = []
    seen: set[str] = set()
    for key in REFERENCE_PRESENTATION_ORDER:
        if key not in value:
            continue
        seen.add(key)
        rendered = _render_scalar(value[key])
        if key in {"locator", "content_address", "reference_id"}:
            parts.append(f"{key}={rendered}")
        elif key == "provenance_status":
            parts.append(
                f"provenance_status={rendered} ({RECORDED_LABEL_QUALIFIER})"
            )
        elif key == "rejection_reason":
            parts.append(f"rejection reason={rendered}")
        else:
            parts.append(f"{key}={rendered}")
    for key, nested in value.items():
        name = str(key)
        if name in seen:
            continue
        parts.append(f"{name}={_render_scalar(nested)}")
    line = "; ".join(parts) if parts else _render_scalar(value)
    if recorded:
        return "Recorded reference: " + line
    return line


def _render_mapping_fields(
    lines: list[str], mapping: Mapping[str, Any], *, indent: str
) -> None:
    for key, value in mapping.items():
        lines.append(f"{indent}- {key}: {_render_scalar(value)}")


def _render_scalar(value: Any) -> str:
    if isinstance(value, bool):
        return _render_bool(value)
    if value is None:
        return "null"
    if isinstance(value, Mapping):
        inner = "; ".join(
            f"{key}={_render_scalar(nested)}" for key, nested in value.items()
        )
        return inner
    if isinstance(value, list):
        return "[" + ", ".join(_render_scalar(item) for item in value) + "]"
    return str(value)


def _render_bool(value: Any) -> str:
    return "true" if value is True else "false"


def _reject_hidden_reasoning(value: Any, path: str = "") -> None:
    if isinstance(value, Mapping):
        for key, nested in value.items():
            name = str(key)
            child = f"{path}.{name}" if path else name
            if name in HIDDEN_REASONING_KEYS:
                raise DecisionTraceHumanExplanationError(
                    f"hidden reasoning field is not authorized: {name}"
                )
            _reject_hidden_reasoning(nested, child)
    elif isinstance(value, list):
        for index, nested in enumerate(value):
            child = f"{path}[{index}]"
            _reject_hidden_reasoning(nested, child)


def _require_explanation_id(value: Any) -> str:
    if value is None:
        raise DecisionTraceHumanExplanationError(
            "caller must supply explanation_id"
        )
    text = _require_non_empty_string(value, "explanation_id")
    if len(text) > _EXPLANATION_ID_MAX:
        raise DecisionTraceHumanExplanationError(
            "explanation_id exceeds maximum length"
        )
    if any(char not in _EXPLANATION_ID_CHARS for char in text):
        raise DecisionTraceHumanExplanationError(
            "explanation_id contains unsupported characters"
        )
    return text


def _require_mapping(value: Any, label: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise DecisionTraceHumanExplanationError(f"{label} must be a mapping")
    return value


def _require_list(value: Any, label: str) -> list[Any]:
    if not isinstance(value, list):
        raise DecisionTraceHumanExplanationError(f"{label} must be a list")
    return value


def _require_string_list(value: Any, label: str) -> list[str]:
    items = _require_list(value, label)
    for index, item in enumerate(items):
        if not isinstance(item, str) or item == "":
            raise DecisionTraceHumanExplanationError(
                f"{label}[{index}] must be a non-empty string"
            )
    return items


def _require_non_empty_string(value: Any, label: str) -> str:
    if not isinstance(value, str) or value == "":
        raise DecisionTraceHumanExplanationError(
            f"{label} must be a non-empty string"
        )
    if any(char in value for char in ("\r", "\0")):
        raise DecisionTraceHumanExplanationError(
            f"{label} contains unsupported characters"
        )
    return value


def _json_copy(value: Any) -> Any:
    if isinstance(value, Mapping):
        return {str(key): _json_copy(nested) for key, nested in value.items()}
    if isinstance(value, list):
        return [_json_copy(nested) for nested in value]
    return value
