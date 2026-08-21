"""VECTOR Decision Process v0.

Deterministic, bounded, non-authoritative decision-proposal layer.

Decision Process v0 is a bounded deterministic decision-proposal layer, not an
autonomous execution authority.

It may propose that an already human-selected canonical Chronicle observation
be used as a bounded non-authoritative research/decision input. It may not
convert observation into truth, claimed provenance into verified provenance,
structural validity into evidence truth, or a proposal into execution
authority.

Pure / in-memory / deterministic. No network. No LLM. No filesystem writes.
No current-clock identity. No random UUIDs.
"""

from __future__ import annotations

import hashlib
import json
from typing import Any, Mapping

from ig03.chronicle_decision_input_reference import (
    ChronicleDecisionInputReferenceError,
    validate_chronicle_decision_input_reference,
)
from ig04.chronicle_decision_trace_reference_binding import (
    bind_chronicle_decision_trace_reference,
)
from ig04.explicit_decision_judgment_record import (
    build_explicit_decision_judgment_record,
)

SCHEMA_ID = "vector-decision-process-result-v0"
SCHEMA_VERSION = "0"
ARTIFACT_CLASS = "vector_decision_process_result"

DISPOSITION_PROPOSE = "PROPOSE_REFERENCE_AS_BOUNDED_OBSERVATION_INPUT"
DISPOSITION_HOLD = "HOLD_FOR_HUMAN_CLARIFICATION"
DISPOSITION_REJECT = "REJECT_INPUT_REFERENCE"
ALLOWED_DISPOSITIONS = frozenset(
    {DISPOSITION_PROPOSE, DISPOSITION_HOLD, DISPOSITION_REJECT}
)

REQUESTED_USE_REFERENCE_AS_BOUNDED_OBSERVATION_INPUT = (
    "REFERENCE_AS_BOUNDED_OBSERVATION_INPUT"
)
REQUESTED_USE_REVIEW_ONLY = "REVIEW_ONLY"
ALLOWED_REQUESTED_USES = frozenset(
    {
        REQUESTED_USE_REFERENCE_AS_BOUNDED_OBSERVATION_INPUT,
        REQUESTED_USE_REVIEW_ONLY,
    }
)

DECISION_QUESTION = (
    "May this explicitly human-selected canonical Chronicle observation be "
    "proposed for use as a bounded non-authoritative research/decision input?"
)

PRODUCER_ID = "ai-lab-vector-decision-process-v0"
PRODUCER_TYPE = "bounded_deterministic_decision_process"
PRODUCER_VERSION = "0"
CRITERIA_PROCESS_VERSION = "vector-decision-process-v0"
CRITERIA_RULE_SET_VERSION = "vector-decision-process-v0-rules"
RECORDED_AT_PIN = "vector-decision-process-v0-no-wall-clock"
AUTHORITY_ARCHITECTURE_LOCATOR = (
    "notes/04 VECTOR/VECTOR_AI_DECISION_JUDGMENT_ARCHITECTURE.md"
)

FINAL_DISPOSITION_PROPOSE = (
    "scoped Decision Process v0 proposal recorded; "
    "human final decision required; no execution authorized"
)
FINAL_DISPOSITION_HOLD = (
    "scoped Decision Process v0 hold for human clarification recorded; "
    "human final decision required; no execution authorized"
)
FINAL_DISPOSITION_REJECT = (
    "scoped Decision Process v0 input reference rejected; "
    "human final decision required; no execution authorized"
)

_AUTHORITY_FLAG_KEYS = (
    "execution_authorized",
    "evidence_admitted",
    "replay_authorized",
    "weaver_invocation_authorized",
    "weaver_authorized",
    "stage6_entered",
    "stage_6_entered",
    "execute",
    "approved",
    "admitted",
    "replay",
    "weaver_invocation",
)
_FORBIDDEN_USE_TOKENS = frozenset(
    {
        "APPROVE_EXECUTION",
        "VERIFIED_TRUE",
        "EVIDENCE_ADMITTED",
        "REPLAY_APPROVED",
        "WEAVER_APPROVED",
        "EXECUTE",
        "EVIDENCE_ADMISSION",
        "REPLAY",
        "WEAVER_INVOCATION",
        "STAGE_6",
        "STAGE6",
    }
)
_IDENTITY_KEYS = (
    "selection_reference_id",
    "chronicle_repository",
    "chronicle_commit",
    "relative_path",
    "reference_kind",
    "provenance_status",
    "owner_or_authorized_selector",
    "section",
    "content_address",
    "content_address_algorithm",
)
_RESULT_REQUIRED_KEYS = (
    "schema_id",
    "schema_version",
    "artifact_class",
    "result_id",
    "chronicle_input_reference_identity",
    "decision_purpose",
    "requested_use",
    "disposition",
    "reasons",
    "process_basis",
    "human_final_decision_required",
    "execution_authorized",
    "evidence_admitted",
    "replay_authorized",
    "weaver_invocation_authorized",
    "stage6_entered",
    "non_claims",
    "limitations",
)
_RESULT_ALLOWED_KEYS = frozenset(_RESULT_REQUIRED_KEYS)
_IDENTITY_ALLOWED_KEYS = frozenset(_IDENTITY_KEYS + ("locator",))
_PURPOSE_MAX = 2000
_REQUESTED_USE_MAX = 128
_RESULT_ID_PREFIX = "dprv0-"
_RESULT_ID_DIGEST_LEN = 32
_HEX_DIGITS = frozenset("0123456789abcdef")
_COMMIT_HEX_LENGTH = 40

NON_CLAIMS = {
    "does_not_claim_chronicle_truth": True,
    "does_not_claim_verified_provenance": True,
    "does_not_claim_evidence_admission": True,
    "does_not_claim_execution_permission": True,
    "does_not_claim_replay_authorization": True,
    "does_not_claim_weaver_authorization": True,
    "does_not_claim_stage6_authority": True,
    "does_not_evaluate_observation_content_truth": True,
    "human_final_decision_required_is_not_human_approval": True,
}

LIMITATIONS = (
    "deterministic bounded rules only",
    "no semantic truth evaluation",
    "no LLM reasoning",
    "no evidence admission",
    "no autonomous execution",
    "human final authority remains required",
)


class DecisionProcessError(ValueError):
    """Fail-closed structural rejection of a Decision Process v0 result or adapter input."""


def run_decision_process_v0(
    chronicle_decision_input_reference: Any,
    *,
    decision_purpose: Any = None,
    requested_use: Any = None,
    constraints: Any = None,
    **extra: Any,
) -> dict[str, Any]:
    """Return one bounded Decision Process v0 result.

    Does not mutate the caller-supplied reference. Does not admit evidence,
    authorize execution, invoke Weaver, replay, or enter Stage 6.
    """
    reference_snapshot = _json_copy(chronicle_decision_input_reference)
    purpose_text = _optional_bounded_text(decision_purpose, _PURPOSE_MAX)
    use_text = _optional_bounded_text(requested_use, _REQUESTED_USE_MAX)
    selected, selection_error = _try_validate_reference(reference_snapshot)
    identity = _chronicle_identity(selected if selected is not None else reference_snapshot)
    forbidden_reasons = _forbidden_authority_reasons(
        requested_use=use_text,
        constraints=constraints,
        extra=extra,
    )

    if forbidden_reasons:
        disposition = DISPOSITION_REJECT
        reasons = list(forbidden_reasons)
        if selection_error is not None:
            reasons.append(selection_error)
        reasons.extend(_unsupported_use_reasons(use_text, forbidden_reasons))
    elif selection_error is not None:
        disposition = DISPOSITION_REJECT
        reasons = [selection_error]
        reasons.extend(_unsupported_use_reasons(use_text, forbidden_reasons))
    elif use_text != "" and use_text not in ALLOWED_REQUESTED_USES:
        disposition = DISPOSITION_REJECT
        reasons = [
            "requested use is unsupported",
        ]
    elif purpose_text == "" or use_text == "" or use_text == REQUESTED_USE_REVIEW_ONLY:
        disposition = DISPOSITION_HOLD
        reasons = _hold_reasons(purpose_text, use_text)
    else:
        disposition = DISPOSITION_PROPOSE
        reasons = _propose_reasons()

    process_basis = _process_basis(
        disposition=disposition,
        selected=selected,
        purpose_text=purpose_text,
        use_text=use_text,
        forbidden_reasons=forbidden_reasons,
    )
    result = {
        "schema_id": SCHEMA_ID,
        "schema_version": SCHEMA_VERSION,
        "artifact_class": ARTIFACT_CLASS,
        "result_id": _result_id(
            identity=identity,
            decision_purpose=purpose_text,
            requested_use=use_text,
        ),
        "chronicle_input_reference_identity": identity,
        "decision_purpose": purpose_text,
        "requested_use": use_text,
        "disposition": disposition,
        "reasons": reasons,
        "process_basis": process_basis,
        "human_final_decision_required": True,
        "execution_authorized": False,
        "evidence_admitted": False,
        "replay_authorized": False,
        "weaver_invocation_authorized": False,
        "stage6_entered": False,
        "non_claims": dict(NON_CLAIMS),
        "limitations": list(LIMITATIONS),
    }
    return validate_decision_process_result(result)


def validate_decision_process_result(result: Mapping[str, Any]) -> dict[str, Any]:
    """Validate one in-memory Decision Process v0 result. Fail closed.

    Returns a new mapping containing only schema-authorized keys.
    Authority inflation is rejected. Human-final-decision-required must remain
    true. Execution/evidence/replay/Weaver/Stage 6 flags must remain false.
    """
    if not isinstance(result, Mapping):
        raise DecisionProcessError("decision process result must be a mapping")

    extra = {str(key) for key in result.keys()} - _RESULT_ALLOWED_KEYS
    if extra:
        raise DecisionProcessError(
            "unsupported field: " + ", ".join(sorted(extra))
        )
    missing = [key for key in _RESULT_REQUIRED_KEYS if key not in result]
    if missing:
        raise DecisionProcessError("missing field: " + ", ".join(missing))

    _require_const(result, "schema_id", SCHEMA_ID)
    _require_const(result, "schema_version", SCHEMA_VERSION)
    _require_const(result, "artifact_class", ARTIFACT_CLASS)
    _require_const(result, "human_final_decision_required", True)
    _require_const(result, "execution_authorized", False)
    _require_const(result, "evidence_admitted", False)
    _require_const(result, "replay_authorized", False)
    _require_const(result, "weaver_invocation_authorized", False)
    _require_const(result, "stage6_entered", False)

    result_id = result.get("result_id")
    if (
        not isinstance(result_id, str)
        or not result_id.startswith(_RESULT_ID_PREFIX)
        or len(result_id) != len(_RESULT_ID_PREFIX) + _RESULT_ID_DIGEST_LEN
        or any(
            char not in _HEX_DIGITS
            for char in result_id[len(_RESULT_ID_PREFIX) :]
        )
    ):
        raise DecisionProcessError("invalid result_id")

    disposition = result.get("disposition")
    if disposition not in ALLOWED_DISPOSITIONS:
        raise DecisionProcessError("unsupported disposition")

    purpose = result.get("decision_purpose")
    if not isinstance(purpose, str) or len(purpose) > _PURPOSE_MAX:
        raise DecisionProcessError("invalid decision_purpose")
    requested_use = result.get("requested_use")
    if not isinstance(requested_use, str) or len(requested_use) > _REQUESTED_USE_MAX:
        raise DecisionProcessError("invalid requested_use")

    reasons = _require_string_list(result.get("reasons"), "reasons")
    if len(reasons) < 1:
        raise DecisionProcessError("reasons must not be empty")
    process_basis = _require_string_list(result.get("process_basis"), "process_basis")
    if len(process_basis) < 1:
        raise DecisionProcessError("process_basis must not be empty")
    limitations = _require_string_list(result.get("limitations"), "limitations")
    if limitations != list(LIMITATIONS):
        raise DecisionProcessError("invalid limitations")

    identity = result.get("chronicle_input_reference_identity")
    if not isinstance(identity, Mapping):
        raise DecisionProcessError("chronicle_input_reference_identity must be a mapping")
    identity_extra = {str(key) for key in identity.keys()} - _IDENTITY_ALLOWED_KEYS
    if identity_extra:
        raise DecisionProcessError(
            "unsupported chronicle identity field: " + ", ".join(sorted(identity_extra))
        )
    copied_identity: dict[str, Any] = {}
    for key in _IDENTITY_KEYS + ("locator",):
        if key in identity:
            if key == "owner_or_authorized_selector":
                if identity[key] is not True and identity[key] is not False:
                    raise DecisionProcessError("invalid owner_or_authorized_selector")
                copied_identity[key] = identity[key]
            else:
                value = identity[key]
                if not isinstance(value, str) or value == "":
                    raise DecisionProcessError(f"invalid {key}")
                copied_identity[key] = value

    non_claims = result.get("non_claims")
    if not isinstance(non_claims, Mapping) or dict(non_claims) != dict(NON_CLAIMS):
        raise DecisionProcessError("invalid non_claims")

    return {
        "schema_id": SCHEMA_ID,
        "schema_version": SCHEMA_VERSION,
        "artifact_class": ARTIFACT_CLASS,
        "result_id": result_id,
        "chronicle_input_reference_identity": copied_identity,
        "decision_purpose": purpose,
        "requested_use": requested_use,
        "disposition": disposition,
        "reasons": list(reasons),
        "process_basis": list(process_basis),
        "human_final_decision_required": True,
        "execution_authorized": False,
        "evidence_admitted": False,
        "replay_authorized": False,
        "weaver_invocation_authorized": False,
        "stage6_entered": False,
        "non_claims": dict(NON_CLAIMS),
        "limitations": list(LIMITATIONS),
    }


def build_ig04_decision_judgment_record(
    result: Mapping[str, Any],
    *,
    decision_trace_id: Any,
    observation_reference_id: Any,
) -> dict[str, Any]:
    """Adapt a Decision Process v0 result into an IG-04-F explicit record.

    Preserves that the decision is bounded, non-authoritative, non-executing,
    and derived from Decision Process v0. Does not admit evidence. Does not
    invent wall-clock time. Does not authorize execution.
    """
    validated = validate_decision_process_result(result)
    identity = validated["chronicle_input_reference_identity"]
    if "chronicle_commit" not in identity or "relative_path" not in identity:
        raise DecisionProcessError(
            "cannot adapt a Decision Process result that lacks a bindable Chronicle locator"
        )
    trace_id = _require_non_empty_string(decision_trace_id, "decision_trace_id")
    observation_id = _require_non_empty_string(
        observation_reference_id, "observation_reference_id"
    )
    ig03_fields = {
        key: identity[key]
        for key in (
            "selection_reference_id",
            "chronicle_repository",
            "chronicle_commit",
            "relative_path",
            "reference_kind",
            "provenance_status",
            "owner_or_authorized_selector",
            "section",
            "content_address",
            "content_address_algorithm",
        )
        if key in identity
    }
    try:
        selected = validate_chronicle_decision_input_reference(
            {
                "schema_id": "vector-chronicle-decision-input-reference-v0",
                "schema_version": "0",
                "artifact_class": "human_selected_chronicle_decision_input_reference",
                "non_claims": {
                    "does_not_claim_chronicle_truth": True,
                    "does_not_claim_observer_approval": True,
                    "does_not_claim_validation_admission": True,
                    "does_not_claim_verified_provenance": True,
                    "does_not_claim_era_archive_verification": True,
                    "does_not_claim_decision_trace_admission": True,
                    "does_not_claim_execution_permission": True,
                },
                **ig03_fields,
            }
        )
    except ChronicleDecisionInputReferenceError as exc:
        raise DecisionProcessError(
            "cannot adapt an invalid IG-03-B reference into IG-04"
        ) from exc

    observation = bind_chronicle_decision_trace_reference(
        selected, reference_id=observation_id
    )
    disposition = validated["disposition"]
    if disposition == DISPOSITION_PROPOSE:
        final_disposition = FINAL_DISPOSITION_PROPOSE
        rule_result = (
            "Rule A satisfied: human-selected canonical Chronicle reference "
            "may be proposed as a bounded observation input"
        )
        criterion_id = "rule-a-valid-human-selected-canonical-reference"
    elif disposition == DISPOSITION_HOLD:
        final_disposition = FINAL_DISPOSITION_HOLD
        rule_result = (
            "Rule B: required purpose or requested-use context is absent or ambiguous"
        )
        criterion_id = "rule-b-insufficient-explicit-context"
    else:
        final_disposition = FINAL_DISPOSITION_REJECT
        rule_result = (
            "Rule C: input reference is invalid, human selection is missing, "
            "requested use is unsupported, or a forbidden authority request is present"
        )
        criterion_id = "rule-c-invalid-or-forbidden-request"

    locator = observation["locator"]
    record = {
        "identity": {
            "decision_trace_id": trace_id,
            "producer": {
                "producer_id": PRODUCER_ID,
                "producer_type": PRODUCER_TYPE,
                "producer_version": PRODUCER_VERSION,
            },
            "temporal_basis": {
                "recorded_at": RECORDED_AT_PIN,
                "pin_or_freeze_reference": locator,
            },
        },
        "subject": {
            "decision_subject": (
                "Human-selected canonical Chronicle observation under "
                "Decision Process v0"
            ),
            "decision_question": DECISION_QUESTION,
            "declared_scope": {
                "description": (
                    "Bounded non-authoritative VECTOR research/decision input only. "
                    "Derived from Decision Process v0. Not truth verification. "
                    "Not evidence admission. Not execution. Not replay. "
                    "Not Weaver. Not Stage 6."
                ),
                "exclusions": [
                    "execution authorization",
                    "evidence admission",
                    "replay authorization",
                    "Weaver invocation",
                    "Stage 6",
                    "semantic truth evaluation of Chronicle content",
                ],
                "temporal_basis": RECORDED_AT_PIN,
            },
            "evaluation_scope": (
                "Decision Process v0 evaluates only explicitly available "
                "structured facts: human selection, Chronicle locator identity, "
                "requested use, and absence of forbidden authority requests. "
                "Not a scoring engine. Not semantic truth."
            ),
        },
        "authority_references": [_architecture_authority_reference()],
        "input_boundary": {
            "admitted_inputs": [observation],
            "observation_references": [observation],
            "refused_inputs": [],
        },
        "evidence": {
            "used": [],
            "rejected": [],
            "missing": [],
            "contradictions": [],
            "corroboration_status": "not_independently_corroborated",
        },
        "criteria": {
            "decision_process_version": CRITERIA_PROCESS_VERSION,
            "rule_set_version": CRITERIA_RULE_SET_VERSION,
            "applied_criteria": [
                {
                    "criterion_id": criterion_id,
                    "criterion_version": PRODUCER_VERSION,
                    "rule_result": rule_result,
                    "admissibility_status": "unlabeled_non_authoritative_attempt",
                }
            ],
            "rule_results": list(validated["reasons"]),
        },
        "process": {
            "assumptions": [
                "Decision Process v0 reasons only from explicitly available structured facts.",
            ],
            "uncertainties": [
                "Observation content truth is not evaluated.",
                "Claimed Chronicle provenance is not verified provenance.",
            ],
            "intermediate_dispositions": [
                {
                    "step_index": 0,
                    "step_type": "input_reference_validation",
                    "disposition": (
                        "IG-03-B human-selected Chronicle decision-input "
                        "reference structurally validated"
                    ),
                    "input_or_evidence_references": [observation],
                },
                {
                    "step_index": 1,
                    "step_type": "bounded_rule_evaluation",
                    "disposition": rule_result,
                },
                {
                    "step_index": 2,
                    "step_type": "decision_process_disposition",
                    "disposition": disposition,
                    "note": (
                        "Disposition is a bounded proposal token only; "
                        "not execution authority and not evidence admission."
                    ),
                },
            ],
            "unresolved_questions": [
                "Human final decision remains required.",
            ],
            "final_disposition": final_disposition,
        },
        "assurance": {
            "evidence_assurance": {
                "provenance_status": observation["provenance_status"],
                "corroboration_status": "not_independently_corroborated",
                "missing_evidence_recorded": False,
            },
            "verification_status": {
                "trace_verified": False,
            },
        },
        "human_review": {
            "review_required": True,
            "review_status": "human_final_decision_required",
        },
        "action_posture": {
            "prohibited_actions": [
                "execution",
                "evidence_admission",
                "replay",
                "weaver_invocation",
                "stage_6",
            ],
        },
    }
    return build_explicit_decision_judgment_record(record)


def _try_validate_reference(value: Any) -> tuple[dict[str, Any] | None, str | None]:
    if not isinstance(value, Mapping):
        return None, "IG-03-B Chronicle decision-input reference is structurally invalid"
    looks_like_reference = any(
        key in value
        for key in (
            "selection_reference_id",
            "chronicle_repository",
            "chronicle_commit",
            "relative_path",
            "schema_id",
            "artifact_class",
        )
    )
    selector = value.get("owner_or_authorized_selector")
    try:
        selected = validate_chronicle_decision_input_reference(value)
    except ChronicleDecisionInputReferenceError:
        if looks_like_reference and selector is not True:
            return None, "explicit human selection is not present"
        return None, "IG-03-B Chronicle decision-input reference is structurally invalid"
    if selected.get("owner_or_authorized_selector") is not True:
        return None, "explicit human selection is not present"
    return selected, None


def _chronicle_identity(value: Any) -> dict[str, Any]:
    identity: dict[str, Any] = {}
    if not isinstance(value, Mapping):
        return identity
    for key in _IDENTITY_KEYS:
        if key not in value:
            continue
        item = value[key]
        if key == "owner_or_authorized_selector":
            if item is True or item is False:
                identity[key] = item
            continue
        if isinstance(item, str) and item != "":
            identity[key] = item
    locator = _safe_locator(identity)
    if locator is not None:
        identity["locator"] = locator
    return identity


def _safe_locator(identity: Mapping[str, Any]) -> str | None:
    repository = identity.get("chronicle_repository")
    commit = identity.get("chronicle_commit")
    relative_path = identity.get("relative_path")
    if not isinstance(repository, str) or repository == "":
        return None
    if not isinstance(commit, str) or len(commit) != _COMMIT_HEX_LENGTH:
        return None
    if any(char not in _HEX_DIGITS for char in commit):
        return None
    if not isinstance(relative_path, str) or relative_path == "":
        return None
    locator = f"{repository}@{commit}/{relative_path}"
    section = identity.get("section")
    if isinstance(section, str) and section != "":
        if any(char in section for char in ("#", "\n", "\r", "@")):
            return locator
        locator = f"{locator}#{section}"
    return locator


def _forbidden_authority_reasons(
    *,
    requested_use: str,
    constraints: Any,
    extra: Mapping[str, Any],
) -> list[str]:
    reasons: list[str] = []
    if requested_use in _FORBIDDEN_USE_TOKENS:
        reasons.append(
            "forbidden authority request is present: requested_use=" + requested_use
        )
    found_flags: list[str] = []
    _collect_true_authority_flags(extra, found_flags)
    _collect_true_authority_flags(constraints, found_flags)
    for key in sorted(set(found_flags)):
        reasons.append("forbidden authority request is present: " + key)
    return reasons


def _collect_true_authority_flags(value: Any, found: list[str]) -> None:
    if isinstance(value, Mapping):
        for key, nested in value.items():
            name = str(key)
            if name in _AUTHORITY_FLAG_KEYS and nested is True:
                found.append(name)
            _collect_true_authority_flags(nested, found)
    elif isinstance(value, list):
        for nested in value:
            _collect_true_authority_flags(nested, found)


def _unsupported_use_reasons(use_text: str, forbidden_reasons: list[str]) -> list[str]:
    if use_text == "" or use_text in ALLOWED_REQUESTED_USES:
        return []
    if any(item.startswith("forbidden authority request is present: requested_use=") for item in forbidden_reasons):
        return []
    if use_text in _FORBIDDEN_USE_TOKENS:
        return []
    return ["requested use is unsupported"]


def _hold_reasons(purpose_text: str, use_text: str) -> list[str]:
    reasons = [
        "IG-03-B human-selected Chronicle decision-input reference is structurally valid",
    ]
    if purpose_text == "":
        reasons.append("decision purpose is absent or ambiguous")
    if use_text == "":
        reasons.append("requested use is absent or ambiguous")
    elif use_text == REQUESTED_USE_REVIEW_ONLY:
        reasons.append(
            "requested use is REVIEW_ONLY; proposal as bounded observation input was not requested"
        )
    return reasons


def _propose_reasons() -> list[str]:
    return [
        "IG-03-B human-selected Chronicle decision-input reference is structurally valid",
        "explicit human selection is present",
        "canonical Chronicle path and commit provenance are present",
        "requested use is REFERENCE_AS_BOUNDED_OBSERVATION_INPUT",
        "no forbidden authority request is present",
    ]


def _process_basis(
    *,
    disposition: str,
    selected: Mapping[str, Any] | None,
    purpose_text: str,
    use_text: str,
    forbidden_reasons: list[str],
) -> list[str]:
    basis = [
        "human_final_decision_required remains true",
        "execution_authorized remains false",
        "evidence_admitted remains false",
        "replay_authorized remains false",
        "weaver_invocation_authorized remains false",
        "stage6_entered remains false",
    ]
    if selected is not None:
        basis.insert(0, "human-selected Chronicle reference is structurally valid")
        basis.insert(1, "Chronicle commit and path are present")
    else:
        basis.insert(0, "human-selected Chronicle reference was not structurally valid")
    if use_text == REQUESTED_USE_REFERENCE_AS_BOUNDED_OBSERVATION_INPUT:
        basis.append("requested use is bounded")
    elif use_text == REQUESTED_USE_REVIEW_ONLY:
        basis.append("requested use is REVIEW_ONLY")
    elif use_text != "":
        basis.append("requested use was inspected as an explicit caller token")
    if purpose_text != "":
        basis.append("decision purpose was supplied as explicit caller text")
    if forbidden_reasons:
        basis.append("forbidden authority request tokens were inspected and rejected")
    if disposition == DISPOSITION_PROPOSE:
        basis.append("Rule A produced a bounded proposal only")
    elif disposition == DISPOSITION_HOLD:
        basis.append("Rule B held the proposal for human clarification")
    else:
        basis.append("Rule C rejected the input reference")
    return basis


def _result_id(
    *,
    identity: Mapping[str, Any],
    decision_purpose: str,
    requested_use: str,
) -> str:
    payload = {
        "schema_id": SCHEMA_ID,
        "schema_version": SCHEMA_VERSION,
        "chronicle_input_reference_identity": identity,
        "decision_purpose": decision_purpose,
        "requested_use": requested_use,
    }
    canonical = json.dumps(
        payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True
    )
    digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    return _RESULT_ID_PREFIX + digest[:_RESULT_ID_DIGEST_LEN]


def _architecture_authority_reference() -> dict[str, str]:
    return {
        "reference_id": "auth-research-architecture",
        "reference_class": "Authority",
        "locator": AUTHORITY_ARCHITECTURE_LOCATOR,
        "provenance_status": "claimed",
    }


def _optional_bounded_text(value: Any, maximum: int) -> str:
    if value is None:
        return ""
    if not isinstance(value, str):
        return ""
    stripped = value.strip()
    if len(stripped) > maximum:
        return stripped[:maximum]
    return stripped


def _require_const(document: Mapping[str, Any], key: str, expected: Any) -> None:
    actual = document.get(key)
    if expected is True or expected is False:
        if actual is not expected:
            raise DecisionProcessError(f"invalid {key}")
        return
    if actual != expected:
        raise DecisionProcessError(f"invalid {key}")


def _require_string_list(value: Any, label: str) -> list[str]:
    if not isinstance(value, list):
        raise DecisionProcessError(f"{label} must be a list")
    result: list[str] = []
    for index, item in enumerate(value):
        if not isinstance(item, str) or item == "":
            raise DecisionProcessError(f"{label}[{index}] must be a non-empty string")
        result.append(item)
    return result


def _require_non_empty_string(value: Any, label: str) -> str:
    if not isinstance(value, str) or value == "":
        raise DecisionProcessError(f"{label} must be a non-empty string")
    return value


def _json_copy(value: Any) -> Any:
    if isinstance(value, Mapping):
        return {str(key): _json_copy(nested) for key, nested in value.items()}
    if isinstance(value, list):
        return [_json_copy(nested) for nested in value]
    return value
