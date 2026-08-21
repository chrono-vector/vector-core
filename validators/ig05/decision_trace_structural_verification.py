"""IG-05-A pure in-memory Decision Trace structural verification-result v0.

Given an already-assembled Decision Trace v0 mapping and an explicit
caller-supplied schema mapping, perform bounded structural checks and return a
separate in-memory verification-result record.

This is structural verification-result recording only. It is not truth
verification, not decision replay, not criterion re-evaluation, not decision
reproduction, not Chronicle/ERA verification, not Weaver witness, not L0b
proof, not operational verification, and not execution authority.

schema-valid ≠ verified
hash-match ≠ truth
deterministic reconstruction ≠ replay
"""

from __future__ import annotations

import hashlib
from typing import Any, Mapping

from jsonschema import Draft7Validator

RECORD_CLASS = "DecisionTraceStructuralVerificationResult"
VERIFICATION_SCOPE = "pure_in_memory_decision_trace_structural_check_v0"
DISPOSITION_PASSED = "STRUCTURAL_CHECK_PASSED"
DISPOSITION_FAILED = "STRUCTURAL_CHECK_FAILED"

CHECK_PASSED = "passed"
CHECK_FAILED = "failed"
CHECK_NOT_CHECKED = "not_checked"

BRIDGE_POSTURE = "BRIDGE_INADMISSIBLE"
ARTIFACT_CLASS = "DecisionTrace"
PLANE_ADJACENCY = "plane_4_adjacent_decision_process_record"
SCHEMA_ID = "vector-decision-trace-schema-v0"
SCHEMA_VERSION = 0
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

RESULT_NON_CLAIMS = {
    "schema_valid_is_not_verified": True,
    "hash_match_is_not_truth": True,
    "hash_match_is_not_authenticity": True,
    "deterministic_reconstruction_is_not_replay": True,
    "does_not_determine_judgment_correctness": True,
    "does_not_determine_criterion_legitimacy": True,
    "does_not_determine_decision_reproducibility": True,
    "does_not_determine_live_decision_process_equivalence": True,
    "does_not_claim_external_world_truth": True,
    "does_not_claim_chronicle_truth": True,
    "does_not_claim_era_truth": True,
    "does_not_claim_weaver_witness": True,
    "does_not_claim_l0b_proof": True,
    "does_not_claim_provenance_beyond_explicit_structural_or_hash_checks": True,
    "does_not_claim_gate_guard_correctness": True,
    "does_not_claim_execution_permission": True,
    "does_not_claim_bridge_admissibility": True,
    "does_not_claim_stage_3_4_5_replay_equivalence": True,
    "does_not_claim_stage_6_authority": True,
    "does_not_mutate_decision_trace": True,
    "does_not_write_back_trace_verified": True,
    "does_not_endorse_provenance_status_verified": True,
}

UNCHECKED_PLANES = (
    "external_world_truth",
    "chronicle_truth",
    "era_truth",
    "weaver_witness",
    "l0b_proof",
    "judgment_correctness",
    "criterion_legitimacy",
    "decision_reproduction",
    "live_decision_process_equivalence",
    "gate_guard_correctness",
    "execution_permission",
    "bridge_admissibility",
    "stage_3_replay_equivalence",
    "stage_4_replay_equivalence",
    "stage_5_replay_equivalence",
    "stage_6_authority",
    "archive_authenticity",
    "filesystem_discovery",
    "git_lookup",
    "network_lookup",
)

_SUPPORTED_CONTENT_ADDRESS_ALGORITHMS = frozenset({"sha256", "sha-256", "SHA-256"})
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
        "ObserverStatus",
        "observer_gap",
        "observer_distrust",
        "human_approved",
        "review_completed",
        "action_authorized",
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
_CAD_EVIDENCE_MARKERS = (
    "bridge_inadmissible",
    "admissibility label",
    "admissibility-label",
    "cad-vortex admissibility",
)


class DecisionTraceStructuralVerificationError(ValueError):
    """Fail-closed rejection of an unusable structural-verification request."""


def verify_decision_trace_structure(
    trace: Mapping[str, Any],
    schema: Mapping[str, Any],
    *,
    pinned_bytes: Mapping[str, bytes] | None = None,
    require_pinned_byte_checks: bool = False,
) -> dict[str, Any]:
    """Return a separate structural verification-result record.

    Does not mutate ``trace``. Does not write verification fields back into the
    Decision Trace. Does not claim truth, replay, authenticity, or execution.
    """
    request = validate_structural_verification_request(
        trace,
        schema,
        pinned_bytes=pinned_bytes,
        require_pinned_byte_checks=require_pinned_byte_checks,
    )
    inspected = request["trace"]
    schema_check = _check_schema_structure(inspected, request["schema"])
    nonclaim_check = _check_nonclaim_invariants(inspected)
    self_claim_check = _check_verification_self_claims(inspected)
    pinned_check = _check_pinned_bytes(
        inspected,
        request["pinned_bytes"],
        require_pinned_byte_checks=request["require_pinned_byte_checks"],
    )
    failed = any(
        check["status"] == CHECK_FAILED
        for check in (schema_check, nonclaim_check, self_claim_check, pinned_check)
    )
    unchecked = list(UNCHECKED_PLANES)
    if pinned_check["status"] == CHECK_NOT_CHECKED:
        unchecked.append("pinned_byte_content_address_comparison")
    return {
        "record_class": RECORD_CLASS,
        "verification_scope": VERIFICATION_SCOPE,
        "structural_disposition": DISPOSITION_FAILED if failed else DISPOSITION_PASSED,
        "checks": {
            "schema_structure": schema_check,
            "nonclaim_invariants": nonclaim_check,
            "verification_self_claim_protection": self_claim_check,
            "pinned_bytes": pinned_check,
        },
        "unchecked": unchecked,
        "non_claims": dict(RESULT_NON_CLAIMS),
    }


def validate_structural_verification_request(
    trace: Mapping[str, Any],
    schema: Mapping[str, Any],
    *,
    pinned_bytes: Mapping[str, bytes] | None = None,
    require_pinned_byte_checks: bool = False,
) -> dict[str, Any]:
    """Validate request arguments. Fail closed on unusable request shape."""
    if not isinstance(trace, Mapping):
        raise DecisionTraceStructuralVerificationError("trace must be a mapping")
    if not isinstance(schema, Mapping):
        raise DecisionTraceStructuralVerificationError("schema must be a mapping")
    if not isinstance(require_pinned_byte_checks, bool):
        raise DecisionTraceStructuralVerificationError(
            "require_pinned_byte_checks must be a boolean"
        )
    if pinned_bytes is None:
        normalized_bytes: dict[str, bytes] = {}
    else:
        if not isinstance(pinned_bytes, Mapping):
            raise DecisionTraceStructuralVerificationError(
                "pinned_bytes must be a mapping or None"
            )
        normalized_bytes = {}
        for key, value in pinned_bytes.items():
            if not isinstance(key, str) or key == "":
                raise DecisionTraceStructuralVerificationError(
                    "pinned_bytes keys must be non-empty content_address strings"
                )
            if not isinstance(value, (bytes, bytearray)):
                raise DecisionTraceStructuralVerificationError(
                    "pinned_bytes values must be bytes"
                )
            normalized_bytes[key] = bytes(value)
    schema_copy = _json_copy(schema)
    _reject_remote_schema_refs(schema_copy, "schema")
    try:
        Draft7Validator.check_schema(schema_copy)
    except Exception as exc:
        raise DecisionTraceStructuralVerificationError(
            "caller-supplied schema is not a usable Draft-07 schema"
        ) from exc
    return {
        "trace": _json_copy(trace),
        "schema": schema_copy,
        "pinned_bytes": normalized_bytes,
        "require_pinned_byte_checks": require_pinned_byte_checks,
    }


def _check_schema_structure(
    trace: Mapping[str, Any], schema: Mapping[str, Any]
) -> dict[str, Any]:
    validator = Draft7Validator(schema)
    errors = [
        _format_schema_error(error)
        for error in validator.iter_errors(trace)
    ]
    errors.sort()
    if errors:
        return {
            "status": CHECK_FAILED,
            "schema_valid": False,
            "errors": errors,
        }
    return {
        "status": CHECK_PASSED,
        "schema_valid": True,
        "errors": [],
    }


def _check_nonclaim_invariants(trace: Mapping[str, Any]) -> dict[str, Any]:
    violations: list[str] = []
    if not isinstance(trace, Mapping):
        violations.append("trace must be a mapping")
        return {"status": CHECK_FAILED, "violations": violations}

    expected_constants = {
        "artifact_class": ARTIFACT_CLASS,
        "plane_adjacency": PLANE_ADJACENCY,
        "schema_id": SCHEMA_ID,
        "schema_version": SCHEMA_VERSION,
        "bridge_posture": BRIDGE_POSTURE,
    }
    for key, expected in expected_constants.items():
        if key not in trace:
            violations.append(f"{key} is missing")
        elif trace[key] != expected:
            violations.append(f"{key} must be {expected!r}")

    non_claims = trace.get("artifact_non_claims")
    if not isinstance(non_claims, Mapping) or dict(non_claims) != dict(
        ARTIFACT_NON_CLAIMS
    ):
        violations.append("artifact_non_claims must be the frozen v0 safety constants")

    action_posture = trace.get("action_posture")
    if not isinstance(action_posture, Mapping):
        violations.append("action_posture is missing")
    elif action_posture.get("non_executory") is not True:
        violations.append("action_posture.non_executory must be true")

    violations.extend(_collect_forbidden_key_violations(trace))
    violations.extend(_collect_cad_as_evidence_violations(trace))
    violations.sort()
    return {
        "status": CHECK_FAILED if violations else CHECK_PASSED,
        "violations": violations,
    }


def _check_verification_self_claims(trace: Mapping[str, Any]) -> dict[str, Any]:
    observed: list[str] = []
    _collect_self_claims(trace, "", observed)
    observed.sort()
    return {
        "status": CHECK_FAILED if observed else CHECK_PASSED,
        "caller_provided_authority_sensitive_claims": observed,
        "endorsed": False,
    }


def _check_pinned_bytes(
    trace: Mapping[str, Any],
    pinned_bytes: Mapping[str, bytes],
    *,
    require_pinned_byte_checks: bool,
) -> dict[str, Any]:
    addresses = _collect_content_addresses(trace, "")
    comparisons: list[dict[str, Any]] = []
    mismatches: list[dict[str, Any]] = []
    unsupported: list[dict[str, Any]] = []
    without_bytes: list[dict[str, Any]] = []
    failures: list[str] = []

    if not pinned_bytes and not require_pinned_byte_checks:
        return {
            "status": CHECK_NOT_CHECKED,
            "comparisons": [],
            "mismatches": [],
            "unsupported_algorithms": [],
            "addresses_without_supplied_bytes": [
                {
                    "path": item["path"],
                    "content_address": item["content_address"],
                    "content_address_algorithm": item["content_address_algorithm"],
                    "authenticity_claimed": False,
                    "truth_claimed": False,
                }
                for item in addresses
            ],
            "hash_match_is_not_truth": True,
            "hash_match_is_not_authenticity": True,
        }

    if require_pinned_byte_checks and not addresses:
        failures.append("require_pinned_byte_checks is true but no content addresses exist")

    for item in addresses:
        address = item["content_address"]
        algorithm = item["content_address_algorithm"]
        supplied = pinned_bytes.get(address)
        record = {
            "path": item["path"],
            "content_address": address,
            "content_address_algorithm": algorithm,
            "authenticity_claimed": False,
            "truth_claimed": False,
        }
        if supplied is None:
            without_bytes.append(record)
            if require_pinned_byte_checks:
                failures.append(
                    f"{item['path']} content_address has no caller-supplied pinned bytes"
                )
            continue
        if algorithm not in _SUPPORTED_CONTENT_ADDRESS_ALGORITHMS:
            unsupported.append(record)
            failures.append(
                f"{item['path']} content_address_algorithm {algorithm!r} is unsupported for explicit byte comparison"
            )
            continue
        digest = hashlib.sha256(supplied).hexdigest()
        compared = {
            **record,
            "digest_match": digest.lower() == str(address).lower(),
            "computed_digest": digest,
        }
        comparisons.append(compared)
        if not compared["digest_match"]:
            mismatches.append(compared)
            failures.append(
                f"{item['path']} pinned-byte digest does not match content_address"
            )

    status = CHECK_FAILED if failures else CHECK_PASSED
    return {
        "status": status,
        "comparisons": comparisons,
        "mismatches": mismatches,
        "unsupported_algorithms": unsupported,
        "addresses_without_supplied_bytes": without_bytes,
        "failures": sorted(failures),
        "hash_match_is_not_truth": True,
        "hash_match_is_not_authenticity": True,
    }


def _collect_content_addresses(value: Any, path: str) -> list[dict[str, Any]]:
    found: list[dict[str, Any]] = []
    if isinstance(value, Mapping):
        if "content_address" in value:
            found.append(
                {
                    "path": path or "$",
                    "content_address": value.get("content_address"),
                    "content_address_algorithm": value.get("content_address_algorithm"),
                    "reference_id": value.get("reference_id"),
                }
            )
        for key, nested in value.items():
            child = f"{path}.{key}" if path else str(key)
            found.extend(_collect_content_addresses(nested, child))
    elif isinstance(value, list):
        for index, nested in enumerate(value):
            found.extend(_collect_content_addresses(nested, f"{path}[{index}]"))
    return found


def _collect_self_claims(value: Any, path: str, observed: list[str]) -> None:
    if isinstance(value, Mapping):
        if path.endswith("verification_status") and value.get("trace_verified") is True:
            observed.append(
                f"{path}.trace_verified is true (caller-provided; not endorsed)"
            )
        if value.get("provenance_status") == "verified":
            label = path or "$"
            observed.append(
                f"{label}.provenance_status is verified (caller-provided; not endorsed)"
            )
        for key, nested in value.items():
            child = f"{path}.{key}" if path else str(key)
            _collect_self_claims(nested, child, observed)
    elif isinstance(value, list):
        for index, nested in enumerate(value):
            _collect_self_claims(nested, f"{path}[{index}]", observed)


def _collect_forbidden_key_violations(value: Any, path: str = "") -> list[str]:
    violations: list[str] = []
    if isinstance(value, Mapping):
        for key, nested in value.items():
            name = str(key)
            child = f"{path}.{name}" if path else name
            if name in _HIDDEN_COT_KEYS:
                violations.append(f"hidden reasoning field is not authorized: {child}")
            if name in _PERMISSION_KEYS:
                violations.append(
                    f"execution permission field is not authorized: {child}"
                )
            if name in _AUTHORITY_CLAIM_KEYS:
                violations.append(f"authority-like claim is not authorized: {child}")
            if name in _GUARD_GATE_FIELD_KEYS:
                violations.append(f"Guard/Gate field is not authorized: {child}")
            violations.extend(_collect_forbidden_key_violations(nested, child))
    elif isinstance(value, list):
        for index, nested in enumerate(value):
            violations.extend(
                _collect_forbidden_key_violations(nested, f"{path}[{index}]")
            )
    return violations


def _collect_cad_as_evidence_violations(trace: Mapping[str, Any]) -> list[str]:
    violations: list[str] = []
    evidence = trace.get("evidence")
    if not isinstance(evidence, Mapping):
        return violations
    used = evidence.get("used")
    if not isinstance(used, list):
        return violations
    for index, item in enumerate(used):
        if isinstance(item, Mapping) and _looks_like_cad_or_bridge_posture_as_evidence(
            item
        ):
            violations.append(
                f"evidence.used[{index}] classifies a CAD/bridge posture label as evidence"
            )
    return violations


def _looks_like_cad_or_bridge_posture_as_evidence(item: Mapping[str, Any]) -> bool:
    blob = " ".join(
        str(item.get(key, ""))
        for key in ("reference_id", "locator", "notes", "content_address")
    ).lower()
    if blob.strip() == "bridge_inadmissible":
        return True
    return any(marker in blob for marker in _CAD_EVIDENCE_MARKERS)


def _reject_remote_schema_refs(value: Any, label: str) -> None:
    if isinstance(value, Mapping):
        ref = value.get("$ref")
        if isinstance(ref, str) and not ref.startswith("#"):
            raise DecisionTraceStructuralVerificationError(
                f"{label} remote $ref is not authorized: {ref}"
            )
        for key, nested in value.items():
            _reject_remote_schema_refs(nested, f"{label}.{key}")
    elif isinstance(value, list):
        for index, nested in enumerate(value):
            _reject_remote_schema_refs(nested, f"{label}[{index}]")


def _format_schema_error(error: Any) -> str:
    path = ".".join(str(part) for part in error.path)
    if path:
        return f"{path}: {error.message}"
    return str(error.message)


def _json_copy(value: Any) -> Any:
    if isinstance(value, Mapping):
        return {str(key): _json_copy(nested) for key, nested in value.items()}
    if isinstance(value, list):
        return [_json_copy(nested) for nested in value]
    return value
