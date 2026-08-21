"""IG-05-B pure in-memory Decision Trace verification-result reference binding v0.

Given an explicit IG-05-A structural verification-result record plus caller-supplied
reference identity, return one Decision Trace-compatible identifiable_reference.

This is verification-result reference binding only. It is not Decision Trace
mutation, not trace verification, not provenance verified, not decision replay,
not Chronicle/ERA verification, not Weaver witness, not L0b proof, not
operational verification, and not execution authority.

The returned object is a pointer. It does not mean the Decision Trace is verified.
"""

from __future__ import annotations

from typing import Any, Mapping

from ig05.decision_trace_structural_verification import (
    DISPOSITION_FAILED,
    DISPOSITION_PASSED,
    RECORD_CLASS as IG05_A_RECORD_CLASS,
    RESULT_NON_CLAIMS,
    UNCHECKED_PLANES,
    VERIFICATION_SCOPE as IG05_A_VERIFICATION_SCOPE,
)

IDENTIFIABLE_REFERENCE_KEYS = frozenset(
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

# Frozen v0 identifiable_reference requires a class from the existing enum.
# Observation / Interpretation / Evidence would mix this pointer into the
# decision-input/evidence plane and are not used. Authority would look like
# governing-document citation and is not used. The verification meaning is
# carried by placement under assurance.verification_status.verification_references.
REFERENCE_CLASS_PRIOR_CONTEXT = "PriorContext"
FORBIDDEN_REFERENCE_CLASSES = frozenset(
    {"Observation", "Evidence", "Interpretation"}
)

PROVENANCE_STATUS_CLAIMED = "claimed"
PROVENANCE_STATUS_NOT_CHECKED = "not_checked"
ALLOWED_PROVENANCE_STATUSES = frozenset(
    {PROVENANCE_STATUS_CLAIMED, PROVENANCE_STATUS_NOT_CHECKED}
)

IG05_A_REQUIRED_KEYS = (
    "record_class",
    "verification_scope",
    "structural_disposition",
    "checks",
    "unchecked",
    "non_claims",
)
IG05_A_CHECK_KEYS = (
    "schema_structure",
    "nonclaim_invariants",
    "verification_self_claim_protection",
    "pinned_bytes",
)
ALLOWED_DISPOSITIONS = frozenset({DISPOSITION_PASSED, DISPOSITION_FAILED})
ALLOWED_CHECK_STATUSES = frozenset({"passed", "failed", "not_checked"})

_REFERENCE_ID_MAX = 128
_LOCATOR_MAX = 1024
_CONTENT_ADDRESS_MAX = 128
_CONTENT_ADDRESS_ALGORITHM_MAX = 64
_NOTES_MAX = 2000
_REFERENCE_ID_CHARS = frozenset(
    "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789._:-"
)

_DECISION_TRACE_ROOT_KEYS = frozenset(
    {
        "plane_adjacency",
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
        "bridge_posture",
        "artifact_non_claims",
        "decision_trace_id",
    }
)

_FORBIDDEN_AUTHORITY_KEYS = frozenset(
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
        "human_approved",
        "review_completed",
        "action_authorized",
        "execution_authorized",
        "execute",
        "permitted_actions",
        "authorized_actions",
        "permitted_if_separately_authorized",
        "trace_verified",
        "replay_success",
        "replayed",
        "replay_equivalent",
        "truth_verified",
        "truth_verification",
        "weaver_witness",
        "weaver_receipt",
        "l0b_proof",
        "chronicle_verified",
        "era_verified",
        "era_verification",
        "chronicle_verification",
        "execution_permission",
        "gate_decision",
        "guard_decision",
    }
)

_FORBIDDEN_DISPOSITION_TOKENS = frozenset(
    {
        "VERIFIED",
        "PASS",
        "verified",
        "TRUE",
        "APPROVED",
        "ADMITTED",
        "REPLAYED",
        "EXECUTED",
    }
)


class DecisionTraceVerificationResultBindingError(ValueError):
    """Fail-closed rejection of an unusable verification-result binding request."""


def bind_structural_verification_result_reference(
    verification_result: Mapping[str, Any],
    *,
    reference_id: Any,
    provenance_status: Any,
    locator: Any = None,
    content_address: Any = None,
    content_address_algorithm: Any = None,
) -> dict[str, Any]:
    """Return one DT-compatible identifiable_reference for an IG-05-A result.

    Does not mutate a Decision Trace. Does not invent identity, locator,
    content address, hash, time, UUID, or Git identity. Does not assert
    trace_verified or provenance_status verified.
    """
    request = _validate_binding_request(
        verification_result,
        reference_id=reference_id,
        provenance_status=provenance_status,
        locator=locator,
        content_address=content_address,
        content_address_algorithm=content_address_algorithm,
    )
    assembled: dict[str, Any] = {
        "reference_id": request["reference_id"],
        "reference_class": REFERENCE_CLASS_PRIOR_CONTEXT,
        "provenance_status": request["provenance_status"],
    }
    if "locator" in request:
        assembled["locator"] = request["locator"]
    if "content_address" in request:
        assembled["content_address"] = request["content_address"]
        assembled["content_address_algorithm"] = request["content_address_algorithm"]
    return validate_structural_verification_result_reference(assembled)


def validate_structural_verification_result_reference(
    document: Mapping[str, Any],
) -> dict[str, Any]:
    """Validate one in-memory mapping against this binding's identifiable_reference profile."""
    if not isinstance(document, Mapping):
        raise DecisionTraceVerificationResultBindingError("document must be a mapping")
    _reject_decision_trace_root(document)
    extra = {str(key) for key in document.keys()} - IDENTIFIABLE_REFERENCE_KEYS
    if extra:
        raise DecisionTraceVerificationResultBindingError(
            "unsupported field: " + ", ".join(sorted(extra))
        )
    for key in ("reference_id", "reference_class", "provenance_status"):
        if key not in document:
            raise DecisionTraceVerificationResultBindingError(f"missing field: {key}")
    if "locator" not in document and "content_address" not in document:
        raise DecisionTraceVerificationResultBindingError(
            "caller must supply locator and/or content_address"
        )
    has_content_address = "content_address" in document
    has_algorithm = "content_address_algorithm" in document
    if has_content_address != has_algorithm:
        raise DecisionTraceVerificationResultBindingError(
            "content_address and content_address_algorithm must be supplied together"
        )

    reference_class = document.get("reference_class")
    if reference_class in FORBIDDEN_REFERENCE_CLASSES:
        raise DecisionTraceVerificationResultBindingError(
            "reference_class Observation, Interpretation, or Evidence is not authorized for this binding"
        )
    if reference_class != REFERENCE_CLASS_PRIOR_CONTEXT:
        raise DecisionTraceVerificationResultBindingError("unsupported reference_class")

    provenance_status = document.get("provenance_status")
    if provenance_status == "verified":
        raise DecisionTraceVerificationResultBindingError(
            "provenance_status verified is not authorized for this profile"
        )
    if provenance_status not in ALLOWED_PROVENANCE_STATUSES:
        raise DecisionTraceVerificationResultBindingError("unsupported provenance_status")

    result: dict[str, Any] = {
        "reference_id": _require_reference_id(document.get("reference_id")),
        "reference_class": REFERENCE_CLASS_PRIOR_CONTEXT,
        "provenance_status": provenance_status,
    }
    if "locator" in document:
        result["locator"] = _require_bounded_string(
            document.get("locator"), "locator", _LOCATOR_MAX
        )
    if has_content_address:
        result["content_address"] = _require_bounded_string(
            document.get("content_address"),
            "content_address",
            _CONTENT_ADDRESS_MAX,
        )
        result["content_address_algorithm"] = _require_bounded_string(
            document.get("content_address_algorithm"),
            "content_address_algorithm",
            _CONTENT_ADDRESS_ALGORITHM_MAX,
        )
    if "temporal_basis" in document:
        raise DecisionTraceVerificationResultBindingError(
            "temporal_basis is not authorized for this profile; binder does not invent time"
        )
    if "notes" in document:
        result["notes"] = _require_bounded_string(
            document.get("notes"), "notes", _NOTES_MAX
        )
    unexpected = set(result) - IDENTIFIABLE_REFERENCE_KEYS
    if unexpected:
        raise DecisionTraceVerificationResultBindingError(
            "result contains keys outside identifiable_reference"
        )
    return result


def _validate_binding_request(
    verification_result: Any,
    *,
    reference_id: Any,
    provenance_status: Any,
    locator: Any,
    content_address: Any,
    content_address_algorithm: Any,
) -> dict[str, Any]:
    if not isinstance(verification_result, Mapping):
        raise DecisionTraceVerificationResultBindingError(
            "verification_result must be a mapping"
        )
    _reject_decision_trace_root(verification_result)
    _validate_ig05_a_result(verification_result)

    request: dict[str, Any] = {
        "reference_id": _require_reference_id(reference_id),
        "provenance_status": _require_allowed_provenance(provenance_status),
    }
    locator_supplied = locator is not None
    address_supplied = content_address is not None
    algorithm_supplied = content_address_algorithm is not None
    if not locator_supplied and not address_supplied:
        raise DecisionTraceVerificationResultBindingError(
            "caller must supply locator and/or content_address"
        )
    if address_supplied != algorithm_supplied:
        raise DecisionTraceVerificationResultBindingError(
            "content_address and content_address_algorithm must be supplied together"
        )
    if locator_supplied:
        request["locator"] = _require_bounded_string(locator, "locator", _LOCATOR_MAX)
    if address_supplied:
        request["content_address"] = _require_bounded_string(
            content_address, "content_address", _CONTENT_ADDRESS_MAX
        )
        request["content_address_algorithm"] = _require_bounded_string(
            content_address_algorithm,
            "content_address_algorithm",
            _CONTENT_ADDRESS_ALGORITHM_MAX,
        )
    return request


def _validate_ig05_a_result(result: Mapping[str, Any]) -> None:
    extra = {str(key) for key in result.keys()} - set(IG05_A_REQUIRED_KEYS)
    if extra:
        raise DecisionTraceVerificationResultBindingError(
            "malformed IG-05-A result: unsupported field: " + ", ".join(sorted(extra))
        )
    missing = [key for key in IG05_A_REQUIRED_KEYS if key not in result]
    if missing:
        raise DecisionTraceVerificationResultBindingError(
            "malformed IG-05-A result: missing field: " + ", ".join(missing)
        )
    if result.get("record_class") != IG05_A_RECORD_CLASS:
        raise DecisionTraceVerificationResultBindingError(
            "malformed IG-05-A result: record_class must be DecisionTraceStructuralVerificationResult"
        )
    if result.get("verification_scope") != IG05_A_VERIFICATION_SCOPE:
        raise DecisionTraceVerificationResultBindingError(
            "malformed IG-05-A result: unsupported verification_scope"
        )
    disposition = result.get("structural_disposition")
    if disposition in _FORBIDDEN_DISPOSITION_TOKENS:
        raise DecisionTraceVerificationResultBindingError(
            "truth-verification or full-verification disposition is not authorized"
        )
    if disposition not in ALLOWED_DISPOSITIONS:
        raise DecisionTraceVerificationResultBindingError(
            "malformed IG-05-A result: unsupported structural_disposition"
        )

    non_claims = result.get("non_claims")
    if not isinstance(non_claims, Mapping) or dict(non_claims) != dict(RESULT_NON_CLAIMS):
        raise DecisionTraceVerificationResultBindingError(
            "malformed IG-05-A result: non_claims must be the frozen IG-05-A flags"
        )
    if any(value is not True for value in RESULT_NON_CLAIMS.values()):
        raise DecisionTraceVerificationResultBindingError(
            "IG-05-A non_claims authority expansion is not authorized"
        )

    unchecked = result.get("unchecked")
    if not isinstance(unchecked, list) or any(
        not isinstance(item, str) or item == "" for item in unchecked
    ):
        raise DecisionTraceVerificationResultBindingError(
            "malformed IG-05-A result: unchecked must be a list of non-empty strings"
        )
    missing_unchecked = [item for item in UNCHECKED_PLANES if item not in unchecked]
    if missing_unchecked:
        raise DecisionTraceVerificationResultBindingError(
            "malformed IG-05-A result: unchecked is missing required planes"
        )

    checks = result.get("checks")
    if not isinstance(checks, Mapping):
        raise DecisionTraceVerificationResultBindingError(
            "malformed IG-05-A result: checks must be a mapping"
        )
    missing_checks = [key for key in IG05_A_CHECK_KEYS if key not in checks]
    if missing_checks:
        raise DecisionTraceVerificationResultBindingError(
            "malformed IG-05-A result: missing check: " + ", ".join(missing_checks)
        )
    extra_checks = {str(key) for key in checks.keys()} - set(IG05_A_CHECK_KEYS)
    if extra_checks:
        raise DecisionTraceVerificationResultBindingError(
            "malformed IG-05-A result: unsupported check: " + ", ".join(sorted(extra_checks))
        )
    for key in IG05_A_CHECK_KEYS:
        check = checks[key]
        if not isinstance(check, Mapping):
            raise DecisionTraceVerificationResultBindingError(
                f"malformed IG-05-A result: checks.{key} must be a mapping"
            )
        status = check.get("status")
        if status not in ALLOWED_CHECK_STATUSES:
            raise DecisionTraceVerificationResultBindingError(
                f"malformed IG-05-A result: checks.{key}.status is unsupported"
            )

    self_claim = checks["verification_self_claim_protection"]
    if self_claim.get("endorsed") is not False:
        raise DecisionTraceVerificationResultBindingError(
            "verification self-claim endorsement is not authorized"
        )

    pinned = checks["pinned_bytes"]
    if pinned.get("hash_match_is_not_truth") is False:
        raise DecisionTraceVerificationResultBindingError(
            "truth-verification claim is not authorized"
        )
    if pinned.get("hash_match_is_not_authenticity") is False:
        raise DecisionTraceVerificationResultBindingError(
            "authenticity claim is not authorized"
        )
    for comparison in pinned.get("comparisons", []) or []:
        if isinstance(comparison, Mapping):
            if comparison.get("authenticity_claimed") is True:
                raise DecisionTraceVerificationResultBindingError(
                    "authenticity claim is not authorized"
                )
            if comparison.get("truth_claimed") is True:
                raise DecisionTraceVerificationResultBindingError(
                    "truth-verification claim is not authorized"
                )

    _reject_forbidden_claims(result)


def _reject_forbidden_claims(value: Any, path: str = "") -> None:
    if isinstance(value, Mapping):
        for key, nested in value.items():
            name = str(key)
            child = f"{path}.{name}" if path else name
            if name in _FORBIDDEN_AUTHORITY_KEYS:
                raise DecisionTraceVerificationResultBindingError(
                    f"authority-expanding field is not authorized: {child}"
                )
            if name in {"authenticity_claimed", "truth_claimed"} and nested is True:
                raise DecisionTraceVerificationResultBindingError(
                    "truth-verification claim is not authorized"
                )
            if name == "provenance_status" and nested == "verified":
                raise DecisionTraceVerificationResultBindingError(
                    "provenance_status verified is not authorized for this profile"
                )
            if name == "trace_verified" and nested is True:
                raise DecisionTraceVerificationResultBindingError(
                    "trace_verified true is not authorized for this profile"
                )
            _reject_claim_value(nested, child)
            _reject_forbidden_claims(nested, child)
    elif isinstance(value, list):
        for index, nested in enumerate(value):
            child = f"{path}[{index}]"
            _reject_claim_value(nested, child)
            _reject_forbidden_claims(nested, child)
    else:
        _reject_claim_value(value, path)


def _reject_claim_value(value: Any, path: str) -> None:
    if not isinstance(value, str):
        return
    leaf = path.split(".")[-1] if path else ""
    if leaf.startswith("does_not_claim_") or leaf in {
        "structural_disposition",
        "verification_scope",
        "record_class",
        "status",
    }:
        return
    token = value.strip()
    if token in _FORBIDDEN_DISPOSITION_TOKENS:
        raise DecisionTraceVerificationResultBindingError(
            f"forbidden verification vocabulary is not authorized: {path}"
        )
    lowered = token.lower()
    forbidden_phrases = (
        "truth verified",
        "trace verified",
        "replay success",
        "replay succeeded",
        "execution authorized",
        "weaver witnessed",
        "l0b proof",
        "chronicle verified",
        "era verified",
    )
    if any(phrase in lowered for phrase in forbidden_phrases):
        raise DecisionTraceVerificationResultBindingError(
            f"forbidden verification vocabulary is not authorized: {path}"
        )


def _reject_decision_trace_root(document: Mapping[str, Any]) -> None:
    overlap = {str(key) for key in document.keys()} & _DECISION_TRACE_ROOT_KEYS
    if overlap:
        raise DecisionTraceVerificationResultBindingError(
            "Decision Trace root is not a verification-result record"
        )


def _require_reference_id(value: Any) -> str:
    if value is None:
        raise DecisionTraceVerificationResultBindingError(
            "caller must supply reference_id"
        )
    text = _require_bounded_string(value, "reference_id", _REFERENCE_ID_MAX)
    if any(char not in _REFERENCE_ID_CHARS for char in text):
        raise DecisionTraceVerificationResultBindingError(
            "reference_id contains unsupported characters"
        )
    return text


def _require_allowed_provenance(value: Any) -> str:
    if value == "verified":
        raise DecisionTraceVerificationResultBindingError(
            "provenance_status verified is not authorized for this profile"
        )
    if value not in ALLOWED_PROVENANCE_STATUSES:
        raise DecisionTraceVerificationResultBindingError("unsupported provenance_status")
    return value


def _require_bounded_string(value: Any, label: str, maximum: int) -> str:
    if not isinstance(value, str) or value == "":
        raise DecisionTraceVerificationResultBindingError(
            f"{label} must be a non-empty string"
        )
    if len(value) > maximum:
        raise DecisionTraceVerificationResultBindingError(f"{label} exceeds maximum length")
    if any(char in value for char in ("\n", "\r", "\0")):
        raise DecisionTraceVerificationResultBindingError(f"{label} contains unsupported characters")
    return value
