"""IG-05-C pure in-memory Decision Trace replay-contract eligibility v0.

Given an already-assembled Decision Trace v0 mapping and an explicit
caller-supplied replay contract mapping, perform bounded structural
eligibility checks and return a separate in-memory eligibility-result record.

This is structural replay-eligibility recording only. It is not live replay,
not decision reproduction, not criterion re-evaluation, not truth
verification, not Chronicle/ERA verification, not Weaver witness, not L0b
proof, not operational verification, and not execution authority.

deterministic reconstruction != replay
schema validation != replay
structural verification != replay
verification-result binding != replay
optional DT replay pointer != eligibility
"""

from __future__ import annotations

from typing import Any, Mapping

RECORD_CLASS = "DecisionTraceReplayEligibilityResult"
DISPOSITION_ELIGIBLE = "REPLAY_ELIGIBLE_BY_CONTRACT"
DISPOSITION_NOT_ELIGIBLE = "REPLAY_NOT_ELIGIBLE"
DISPOSITION_UNRESOLVED = "REPLAY_REQUIREMENTS_UNRESOLVED"

CHECK_PASSED = "passed"
CHECK_FAILED = "failed"
CHECK_UNRESOLVED = "unresolved"

REQUIRED_CONTRACT_FIELDS = (
    "contract_id",
    "contract_version",
    "decision_trace_id",
    "decision_process_version",
    "rule_set_version",
    "replay_procedure_id",
    "replay_procedure_version",
    "input_binding_mode",
    "expected_comparison_scope",
    "required_input_references",
    "required_evidence_references",
    "external_dependencies",
    "non_claims",
)

IDENTITY_FIELDS = ("contract_id", "decision_trace_id")
VERSION_OR_PROCEDURE_FIELDS = (
    "decision_process_version",
    "rule_set_version",
    "replay_procedure_id",
    "replay_procedure_version",
)

ALLOWED_INPUT_BINDING_MODES = frozenset(
    {
        "explicit_caller_supplied_references",
        "explicit_pinned_references",
    }
)
NAMED_AVAILABILITY = frozenset(
    {
        "explicitly_named",
        "caller_declared",
        "not_checked",
    }
)
UNAVAILABLE_DECLARATION = "unavailable"
PROCESS_IMPLEMENTATION_ROLE = "decision_process_implementation"

RESULT_NON_CLAIMS = {
    "process_implementation_availability_not_checked": True,
    "external_dependency_availability_not_checked": True,
    "replay_not_executed": True,
    "outcome_not_reproduced": True,
    "truth_not_verified": True,
    "execution_not_authorized": True,
    "deterministic_reconstruction_is_not_replay": True,
    "schema_validation_is_not_replay": True,
    "structural_verification_is_not_replay": True,
    "verification_reference_is_not_replay": True,
    "dt_replay_pointer_is_not_eligibility": True,
    "does_not_require_trace_verified": True,
    "does_not_require_provenance_verified": True,
    "does_not_claim_guard_gate_state": True,
    "does_not_read_chronicle": True,
    "does_not_use_weaver": True,
    "does_not_invoke_stage_3_replay": True,
    "does_not_invoke_stage_4_replay": True,
    "does_not_invoke_stage_5_replay": True,
    "does_not_mutate_decision_trace": True,
    "does_not_mutate_replay_contract": True,
    "does_not_claim_live_decision_process_equivalence": True,
}

_HIDDEN_COT_KEYS = frozenset(
    {
        "chain_of_thought",
        "private_reasoning",
        "hidden_rationale",
        "internal_monologue",
        "required_hidden_cot",
        "require_chain_of_thought",
        "require_private_reasoning",
        "require_hidden_rationale",
        "require_internal_monologue",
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
        "require_execution_permission",
        "require_execution_authorization",
        "required_execution_permission",
    }
)
_FORBIDDEN_CONTRACT_CLAIM_KEYS = frozenset(
    {
        "replayed",
        "replay_success",
        "replay_executed",
        "executed",
        "reproduced",
        "matched",
        "verified",
        "trace_verified",
        "executable",
        "execution_authorized",
        "replay_equivalent",
        "truth_verified",
    }
)
_INPUT_REFERENCE_SLOTS = (
    "admitted_inputs",
    "observation_references",
    "interpretation_references",
    "prior_context_references",
)


class DecisionTraceReplayEligibilityError(ValueError):
    """Fail-closed rejection of an unusable replay-eligibility request."""


def evaluate_decision_trace_replay_eligibility(
    trace: Mapping[str, Any],
    replay_contract: Mapping[str, Any],
) -> dict[str, Any]:
    """Return a separate structural replay-eligibility record.

    Does not mutate ``trace`` or ``replay_contract``. Does not execute replay.
    Does not claim reproduction, truth, or execution.
    """
    request = _validate_eligibility_request(trace, replay_contract)
    inspected_trace = request["trace"]
    inspected_contract = request["replay_contract"]

    checks = {
        "required_contract_fields": _check_required_contract_fields(inspected_contract),
        "decision_trace_id_match": _check_decision_trace_id_match(
            inspected_trace, inspected_contract
        ),
        "decision_process_version_match": _check_version_match(
            inspected_trace,
            inspected_contract,
            contract_key="decision_process_version",
            trace_key="decision_process_version",
        ),
        "rule_set_version_match": _check_version_match(
            inspected_trace,
            inspected_contract,
            contract_key="rule_set_version",
            trace_key="rule_set_version",
        ),
        "replay_procedure_identity": _check_replay_procedure_identity(inspected_contract),
        "required_input_references": _check_required_input_references(
            inspected_trace, inspected_contract
        ),
        "required_evidence_references": _check_required_evidence_references(
            inspected_trace, inspected_contract
        ),
        "external_dependencies": _check_external_dependencies(inspected_contract),
        "process_implementation_declaration": _check_process_implementation_declaration(
            inspected_contract
        ),
        "hidden_cot_not_required": _check_hidden_cot_not_required(inspected_contract),
        "execution_permission_not_required": _check_execution_permission_not_required(
            inspected_contract
        ),
        "dt_replay_pointer_not_treated_as_eligibility": _check_dt_replay_pointer(
            inspected_trace
        ),
        "verification_reference_not_treated_as_replay": _check_verification_reference_not_replay(
            inspected_trace
        ),
        "forbidden_replay_claims": _check_forbidden_replay_claims(inspected_contract),
        "input_binding_mode": _check_input_binding_mode(inspected_contract),
        "expected_comparison_scope": _check_expected_comparison_scope(inspected_contract),
    }

    missing_requirements: list[str] = []
    unresolved_requirements: list[str] = []
    for check in checks.values():
        missing_requirements.extend(check.get("missing_requirements", []))
        unresolved_requirements.extend(check.get("unresolved_requirements", []))

    statuses = [check["status"] for check in checks.values()]
    if CHECK_FAILED in statuses:
        disposition = DISPOSITION_NOT_ELIGIBLE
    elif CHECK_UNRESOLVED in statuses:
        disposition = DISPOSITION_UNRESOLVED
    else:
        disposition = DISPOSITION_ELIGIBLE

    return {
        "record_class": RECORD_CLASS,
        "decision_trace_id": inspected_contract["decision_trace_id"],
        "replay_contract_id": inspected_contract["contract_id"],
        "eligibility_disposition": disposition,
        "checks": checks,
        "missing_requirements": sorted(set(missing_requirements)),
        "unresolved_requirements": sorted(set(unresolved_requirements)),
        "non_claims": dict(RESULT_NON_CLAIMS),
    }


def validate_decision_trace_replay_contract(
    replay_contract: Mapping[str, Any],
) -> dict[str, Any]:
    """Validate replay-contract identity shape. Fail closed on unusable identity."""
    if not isinstance(replay_contract, Mapping):
        raise DecisionTraceReplayEligibilityError("replay_contract must be a mapping")
    copied = _json_copy(replay_contract)
    _require_non_empty_string(copied.get("contract_id"), "contract_id")
    _require_non_empty_string(copied.get("decision_trace_id"), "decision_trace_id")
    return copied


def _validate_eligibility_request(
    trace: Any,
    replay_contract: Any,
) -> dict[str, Any]:
    if not isinstance(trace, Mapping):
        raise DecisionTraceReplayEligibilityError("trace must be a mapping")
    if not isinstance(replay_contract, Mapping):
        raise DecisionTraceReplayEligibilityError("replay_contract must be a mapping")
    copied_contract = validate_decision_trace_replay_contract(replay_contract)
    return {
        "trace": _json_copy(trace),
        "replay_contract": copied_contract,
    }


def _check_required_contract_fields(contract: Mapping[str, Any]) -> dict[str, Any]:
    missing: list[str] = []
    unresolved: list[str] = []
    for key in REQUIRED_CONTRACT_FIELDS:
        if key not in contract:
            if key in VERSION_OR_PROCEDURE_FIELDS:
                unresolved.append(f"replay contract {key} is missing")
            elif key not in IDENTITY_FIELDS:
                missing.append(f"replay contract {key} is missing")
            continue
        value = contract.get(key)
        if key in {
            "required_input_references",
            "required_evidence_references",
            "external_dependencies",
        }:
            if not isinstance(value, list):
                missing.append(f"replay contract {key} must be a list")
        elif key == "non_claims":
            if not isinstance(value, Mapping):
                missing.append("replay contract non_claims must be a mapping")
        elif not _is_non_empty_string(value):
            if key in VERSION_OR_PROCEDURE_FIELDS:
                unresolved.append(f"replay contract {key} is missing")
            elif key not in IDENTITY_FIELDS:
                missing.append(f"replay contract {key} is missing")
    if missing:
        status = CHECK_FAILED
    elif unresolved:
        status = CHECK_UNRESOLVED
    else:
        status = CHECK_PASSED
    return {
        "status": status,
        "missing_requirements": missing,
        "unresolved_requirements": unresolved,
    }


def _check_decision_trace_id_match(
    trace: Mapping[str, Any],
    contract: Mapping[str, Any],
) -> dict[str, Any]:
    contract_id = contract.get("decision_trace_id")
    trace_id = _trace_identity_value(trace, "decision_trace_id")
    if not _is_non_empty_string(trace_id):
        return {
            "status": CHECK_FAILED,
            "matched": False,
            "missing_requirements": ["decision_trace identity.decision_trace_id is missing"],
            "unresolved_requirements": [],
        }
    if trace_id != contract_id:
        return {
            "status": CHECK_FAILED,
            "matched": False,
            "missing_requirements": [
                "decision_trace_id does not match identity.decision_trace_id"
            ],
            "unresolved_requirements": [],
        }
    return {
        "status": CHECK_PASSED,
        "matched": True,
        "missing_requirements": [],
        "unresolved_requirements": [],
    }


def _check_version_match(
    trace: Mapping[str, Any],
    contract: Mapping[str, Any],
    *,
    contract_key: str,
    trace_key: str,
) -> dict[str, Any]:
    contract_value = contract.get(contract_key)
    trace_value = _trace_criteria_value(trace, trace_key)
    if not _is_non_empty_string(contract_value):
        return {
            "status": CHECK_UNRESOLVED,
            "matched": False,
            "missing_requirements": [],
            "unresolved_requirements": [f"replay contract {contract_key} is missing"],
        }
    if not _is_non_empty_string(trace_value):
        return {
            "status": CHECK_UNRESOLVED,
            "matched": False,
            "missing_requirements": [],
            "unresolved_requirements": [
                f"decision_trace criteria.{trace_key} is missing"
            ],
        }
    if contract_value != trace_value:
        return {
            "status": CHECK_FAILED,
            "matched": False,
            "missing_requirements": [
                f"{contract_key} does not match criteria.{trace_key}"
            ],
            "unresolved_requirements": [],
        }
    return {
        "status": CHECK_PASSED,
        "matched": True,
        "missing_requirements": [],
        "unresolved_requirements": [],
    }


def _check_replay_procedure_identity(contract: Mapping[str, Any]) -> dict[str, Any]:
    procedure_id = contract.get("replay_procedure_id")
    procedure_version = contract.get("replay_procedure_version")
    unresolved: list[str] = []
    if not _is_non_empty_string(procedure_id):
        unresolved.append("replay contract replay_procedure_id is missing")
    if not _is_non_empty_string(procedure_version):
        unresolved.append("replay contract replay_procedure_version is missing")
    if unresolved:
        return {
            "status": CHECK_UNRESOLVED,
            "present": False,
            "missing_requirements": [],
            "unresolved_requirements": unresolved,
            "procedure_existence_checked": False,
            "procedure_executed": False,
        }
    return {
        "status": CHECK_PASSED,
        "present": True,
        "missing_requirements": [],
        "unresolved_requirements": [],
        "procedure_existence_checked": False,
        "procedure_executed": False,
    }


def _check_required_input_references(
    trace: Mapping[str, Any],
    contract: Mapping[str, Any],
) -> dict[str, Any]:
    required = contract.get("required_input_references")
    if required is None:
        return {
            "status": CHECK_FAILED,
            "present": [],
            "missing_requirements": ["replay contract required_input_references is missing"],
            "unresolved_requirements": [],
        }
    if not isinstance(required, list) or any(
        not _is_non_empty_string(item) for item in required
    ):
        return {
            "status": CHECK_FAILED,
            "present": [],
            "missing_requirements": [
                "replay contract required_input_references must be a list of non-empty strings"
            ],
            "unresolved_requirements": [],
        }
    present = _collect_input_reference_ids(trace)
    missing = [item for item in required if item not in present]
    if missing:
        return {
            "status": CHECK_FAILED,
            "present": present,
            "missing_requirements": [
                f"required input reference is not present: {item}" for item in missing
            ],
            "unresolved_requirements": [],
        }
    return {
        "status": CHECK_PASSED,
        "present": present,
        "missing_requirements": [],
        "unresolved_requirements": [],
    }


def _check_required_evidence_references(
    trace: Mapping[str, Any],
    contract: Mapping[str, Any],
) -> dict[str, Any]:
    required = contract.get("required_evidence_references")
    if required is None:
        return {
            "status": CHECK_FAILED,
            "present": [],
            "missing_requirements": [
                "replay contract required_evidence_references is missing"
            ],
            "unresolved_requirements": [],
        }
    if not isinstance(required, list) or any(
        not _is_non_empty_string(item) for item in required
    ):
        return {
            "status": CHECK_FAILED,
            "present": [],
            "missing_requirements": [
                "replay contract required_evidence_references must be a list of non-empty strings"
            ],
            "unresolved_requirements": [],
        }
    present = _collect_evidence_reference_ids(trace)
    missing = [item for item in required if item not in present]
    if missing:
        return {
            "status": CHECK_FAILED,
            "present": present,
            "missing_requirements": [
                f"required evidence reference is not present: {item}" for item in missing
            ],
            "unresolved_requirements": [],
        }
    return {
        "status": CHECK_PASSED,
        "present": present,
        "missing_requirements": [],
        "unresolved_requirements": [],
    }


def _check_external_dependencies(contract: Mapping[str, Any]) -> dict[str, Any]:
    dependencies = contract.get("external_dependencies")
    if dependencies is None:
        return {
            "status": CHECK_FAILED,
            "declared": [],
            "missing_requirements": ["replay contract external_dependencies is missing"],
            "unresolved_requirements": [],
            "availability_inferred": False,
            "availability_claimed": False,
        }
    if not isinstance(dependencies, list):
        return {
            "status": CHECK_FAILED,
            "declared": [],
            "missing_requirements": ["replay contract external_dependencies must be a list"],
            "unresolved_requirements": [],
            "availability_inferred": False,
            "availability_claimed": False,
        }

    declared: list[dict[str, Any]] = []
    missing: list[str] = []
    unresolved: list[str] = []
    for index, item in enumerate(dependencies):
        if not isinstance(item, Mapping):
            missing.append(f"external_dependencies[{index}] must be a mapping")
            continue
        dependency_id = item.get("dependency_id")
        if not _is_non_empty_string(dependency_id):
            missing.append(f"external_dependencies[{index}].dependency_id is missing")
            continue
        availability = item.get("availability_declaration")
        record = {
            "dependency_id": dependency_id,
            "dependency_role": item.get("dependency_role"),
            "availability_declaration": availability,
            "availability_checked": False,
            "available": False,
        }
        declared.append(record)
        if availability == UNAVAILABLE_DECLARATION:
            missing.append(
                f"external dependency is explicitly unavailable: {dependency_id}"
            )
        elif availability in NAMED_AVAILABILITY:
            continue
        elif not _is_non_empty_string(availability):
            unresolved.append(
                f"external_dependencies[{index}].availability_declaration is missing"
            )
        else:
            unresolved.append(
                f"external dependency availability is not treated as available: {dependency_id}"
            )

    if missing:
        status = CHECK_FAILED
    elif unresolved:
        status = CHECK_UNRESOLVED
    else:
        status = CHECK_PASSED
    return {
        "status": status,
        "declared": declared,
        "missing_requirements": missing,
        "unresolved_requirements": unresolved,
        "availability_inferred": False,
        "availability_claimed": False,
    }


def _check_process_implementation_declaration(
    contract: Mapping[str, Any],
) -> dict[str, Any]:
    dependencies = contract.get("external_dependencies")
    if not isinstance(dependencies, list):
        return {
            "status": CHECK_UNRESOLVED,
            "declared": False,
            "availability_checked": False,
            "available": False,
            "missing_requirements": [],
            "unresolved_requirements": [
                "decision_process_implementation is not explicitly declared"
            ],
        }
    named = [
        item
        for item in dependencies
        if isinstance(item, Mapping)
        and item.get("dependency_role") == PROCESS_IMPLEMENTATION_ROLE
        and _is_non_empty_string(item.get("dependency_id"))
    ]
    if not named:
        return {
            "status": CHECK_UNRESOLVED,
            "declared": False,
            "availability_checked": False,
            "available": False,
            "missing_requirements": [],
            "unresolved_requirements": [
                "decision_process_implementation is not explicitly declared"
            ],
        }
    unavailable = [
        item
        for item in named
        if item.get("availability_declaration") == UNAVAILABLE_DECLARATION
    ]
    if unavailable:
        return {
            "status": CHECK_FAILED,
            "declared": True,
            "availability_checked": False,
            "available": False,
            "missing_requirements": [
                "decision_process_implementation is explicitly unavailable"
            ],
            "unresolved_requirements": [],
        }
    unresolved_named = [
        item
        for item in named
        if item.get("availability_declaration") not in NAMED_AVAILABILITY
    ]
    if unresolved_named:
        return {
            "status": CHECK_UNRESOLVED,
            "declared": True,
            "availability_checked": False,
            "available": False,
            "missing_requirements": [],
            "unresolved_requirements": [
                "decision_process_implementation availability is not treated as available"
            ],
        }
    return {
        "status": CHECK_PASSED,
        "declared": True,
        "availability_checked": False,
        "available": False,
        "missing_requirements": [],
        "unresolved_requirements": [],
    }


def _check_hidden_cot_not_required(contract: Mapping[str, Any]) -> dict[str, Any]:
    violations = _collect_forbidden_requirement_keys(contract, _HIDDEN_COT_KEYS)
    required_inputs = contract.get("required_input_references")
    if isinstance(required_inputs, list):
        for item in required_inputs:
            if item in _HIDDEN_COT_KEYS:
                violations.append(f"required_input_references requires hidden reasoning: {item}")
    if violations:
        return {
            "status": CHECK_FAILED,
            "required": False,
            "missing_requirements": sorted(set(violations)),
            "unresolved_requirements": [],
        }
    return {
        "status": CHECK_PASSED,
        "required": False,
        "missing_requirements": [],
        "unresolved_requirements": [],
    }


def _check_execution_permission_not_required(
    contract: Mapping[str, Any],
) -> dict[str, Any]:
    violations = _collect_forbidden_requirement_keys(contract, _PERMISSION_KEYS)
    if violations:
        return {
            "status": CHECK_FAILED,
            "required": False,
            "missing_requirements": sorted(set(violations)),
            "unresolved_requirements": [],
        }
    return {
        "status": CHECK_PASSED,
        "required": False,
        "missing_requirements": [],
        "unresolved_requirements": [],
    }


def _check_dt_replay_pointer(trace: Mapping[str, Any]) -> dict[str, Any]:
    replay = trace.get("replay")
    observed = isinstance(replay, Mapping)
    return {
        "status": CHECK_PASSED,
        "observed": observed,
        "used_as_eligibility_proof": False,
        "missing_requirements": [],
        "unresolved_requirements": [],
    }


def _check_verification_reference_not_replay(
    trace: Mapping[str, Any],
) -> dict[str, Any]:
    observed = False
    assurance = trace.get("assurance")
    if isinstance(assurance, Mapping):
        verification_status = assurance.get("verification_status")
        if isinstance(verification_status, Mapping):
            references = verification_status.get("verification_references")
            observed = isinstance(references, list) and any(
                isinstance(item, Mapping) for item in references
            )
    return {
        "status": CHECK_PASSED,
        "observed": observed,
        "used_as_replay_proof": False,
        "missing_requirements": [],
        "unresolved_requirements": [],
    }


def _check_forbidden_replay_claims(contract: Mapping[str, Any]) -> dict[str, Any]:
    violations: list[str] = []
    for key in contract.keys():
        name = str(key)
        if name in _FORBIDDEN_CONTRACT_CLAIM_KEYS:
            violations.append(f"replay-happened claim is not authorized: {name}")
        if name in _HIDDEN_COT_KEYS:
            violations.append(f"hidden reasoning field is not authorized: {name}")
        if name in _PERMISSION_KEYS:
            violations.append(f"execution permission field is not authorized: {name}")
    if violations:
        return {
            "status": CHECK_FAILED,
            "missing_requirements": sorted(set(violations)),
            "unresolved_requirements": [],
        }
    return {
        "status": CHECK_PASSED,
        "missing_requirements": [],
        "unresolved_requirements": [],
    }


def _check_input_binding_mode(contract: Mapping[str, Any]) -> dict[str, Any]:
    mode = contract.get("input_binding_mode")
    if not _is_non_empty_string(mode):
        return {
            "status": CHECK_FAILED,
            "missing_requirements": ["replay contract input_binding_mode is missing"],
            "unresolved_requirements": [],
        }
    if mode not in ALLOWED_INPUT_BINDING_MODES:
        return {
            "status": CHECK_FAILED,
            "missing_requirements": [
                f"input_binding_mode is not an explicit caller-supplied mode: {mode}"
            ],
            "unresolved_requirements": [],
        }
    return {
        "status": CHECK_PASSED,
        "missing_requirements": [],
        "unresolved_requirements": [],
    }


def _check_expected_comparison_scope(contract: Mapping[str, Any]) -> dict[str, Any]:
    scope = contract.get("expected_comparison_scope")
    if not _is_non_empty_string(scope):
        return {
            "status": CHECK_UNRESOLVED,
            "comparison_executed": False,
            "missing_requirements": [],
            "unresolved_requirements": [
                "replay contract expected_comparison_scope is missing"
            ],
        }
    return {
        "status": CHECK_PASSED,
        "comparison_executed": False,
        "missing_requirements": [],
        "unresolved_requirements": [],
    }


def _collect_input_reference_ids(trace: Mapping[str, Any]) -> list[str]:
    found: list[str] = []
    boundary = trace.get("input_boundary")
    if not isinstance(boundary, Mapping):
        return found
    for slot in _INPUT_REFERENCE_SLOTS:
        items = boundary.get(slot)
        if not isinstance(items, list):
            continue
        for item in items:
            if isinstance(item, Mapping) and _is_non_empty_string(item.get("reference_id")):
                found.append(item["reference_id"])
    return found


def _collect_evidence_reference_ids(trace: Mapping[str, Any]) -> list[str]:
    found: list[str] = []
    evidence = trace.get("evidence")
    if not isinstance(evidence, Mapping):
        return found
    used = evidence.get("used")
    if not isinstance(used, list):
        return found
    for item in used:
        if isinstance(item, Mapping) and _is_non_empty_string(item.get("reference_id")):
            found.append(item["reference_id"])
    return found


def _collect_forbidden_requirement_keys(
    value: Any,
    forbidden: frozenset[str],
    path: str = "",
) -> list[str]:
    violations: list[str] = []
    if isinstance(value, Mapping):
        for key, nested in value.items():
            name = str(key)
            child = f"{path}.{name}" if path else name
            if name in forbidden:
                violations.append(f"forbidden requirement is not authorized: {child}")
            violations.extend(_collect_forbidden_requirement_keys(nested, forbidden, child))
    elif isinstance(value, list):
        for index, nested in enumerate(value):
            violations.extend(
                _collect_forbidden_requirement_keys(nested, forbidden, f"{path}[{index}]")
            )
    return violations


def _trace_identity_value(trace: Mapping[str, Any], key: str) -> Any:
    identity = trace.get("identity")
    if not isinstance(identity, Mapping):
        return None
    return identity.get(key)


def _trace_criteria_value(trace: Mapping[str, Any], key: str) -> Any:
    criteria = trace.get("criteria")
    if not isinstance(criteria, Mapping):
        return None
    return criteria.get(key)


def _require_non_empty_string(value: Any, label: str) -> str:
    if not _is_non_empty_string(value):
        raise DecisionTraceReplayEligibilityError(f"{label} must be a non-empty string")
    return value


def _is_non_empty_string(value: Any) -> bool:
    return isinstance(value, str) and value != ""


def _json_copy(value: Any) -> Any:
    if isinstance(value, Mapping):
        return {str(key): _json_copy(nested) for key, nested in value.items()}
    if isinstance(value, list):
        return [_json_copy(nested) for nested in value]
    return value
