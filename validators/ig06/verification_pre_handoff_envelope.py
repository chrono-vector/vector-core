"""IG-06-A pure in-memory verification pre-handoff envelope v0.

Given an explicit accepted-style IG-05-A structural verification-result mapping
plus caller-supplied envelope identity and source locator and/or content
address, return a separate in-memory pre-handoff envelope.

This envelope is AI_Lab-local handoff preparation only. It is not a Weaver
receipt, not a Weaver witness package, not a witness verdict, not Formal
Source disposition, not Independent Witness evidence, not E4 evidence, not
package readiness, not cross-repo admission, not Decision Trace verification,
and not execution authority.

STRUCTURAL_CHECK_PASSED remains payload only.
STRUCTURAL_CHECK_FAILED remains payload only.
"""

from __future__ import annotations

import hashlib
from typing import Any, Mapping

from ig05.decision_trace_structural_verification import (
    DISPOSITION_FAILED,
    DISPOSITION_PASSED,
    RECORD_CLASS as IG05_A_RECORD_CLASS,
    RESULT_NON_CLAIMS as IG05_A_RESULT_NON_CLAIMS,
    UNCHECKED_PLANES as IG05_A_UNCHECKED_PLANES,
    VERIFICATION_SCOPE as IG05_A_VERIFICATION_SCOPE,
)

RECORD_CLASS = "VerificationPreHandoffEnvelope"
ENVELOPE_SCOPE = "pure_in_memory_verification_pre_handoff_v0"
DISPOSITION_ASSEMBLED = "PRE_HANDOFF_ENVELOPE_ASSEMBLED"
DISPOSITION_REFUSED = "PRE_HANDOFF_ENVELOPE_REFUSED"

CONTENT_IDENTITY_CALCULATED = "calculated_from_supplied_bytes"
CONTENT_IDENTITY_NOT_CHECKED = "not_checked"
CONTENT_IDENTITY_ALGORITHM = "sha256"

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
ALLOWED_SOURCE_DISPOSITIONS = frozenset({DISPOSITION_PASSED, DISPOSITION_FAILED})
ALLOWED_CHECK_STATUSES = frozenset({"passed", "failed", "not_checked"})

ENVELOPE_NON_CLAIMS = {
    "does_not_claim_weaver_witness": True,
    "not_a_weaver_receipt": True,
    "not_a_witness_package": True,
    "does_not_claim_independent_witness": True,
    "does_not_claim_e4": True,
    "does_not_claim_formal_source_disposition": True,
    "does_not_claim_package_readiness": True,
    "does_not_claim_trace_verified": True,
    "does_not_claim_provenance_verified": True,
    "does_not_claim_truth": True,
    "does_not_claim_execution": True,
    "does_not_authorize_cross_repo_write": True,
    "does_not_mutate_verification_result": True,
    "source_structural_disposition_is_payload_only": True,
    "hash_of_supplied_bytes_is_not_weaver_integrity": True,
    "does_not_claim_canonicalization": True,
    "does_not_claim_repository_identity": True,
    "does_not_claim_archive_authenticity": True,
    "does_not_claim_weaver_acceptance": True,
    "does_not_claim_witness_integrity": True,
    "does_not_claim_file_package_export": True,
    "does_not_invoke_weaver_cli": True,
}

UNCHECKED_ITEMS = (
    "weaver_receipt_validation",
    "weaver_witness_package_validation",
    "independent_witness",
    "witness_identity",
    "witness_independence",
    "e4_reproduction",
    "source_weaver_formal_source_disposition",
    "package_readiness",
    "weaver_verdict",
    "signatures_public_keys",
    "cross_repo_package_identity",
    "chronicle_era_authenticity",
    "replay",
    "execution",
)

_ENVELOPE_ID_MAX = 128
_LOCATOR_MAX = 1024
_CONTENT_ADDRESS_MAX = 128
_CONTENT_ADDRESS_ALGORITHM_MAX = 64
_ENVELOPE_ID_CHARS = frozenset(
    "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789._:-"
)

_FORBIDDEN_ENVELOPE_CLAIM_KEYS = frozenset(
    {
        "weaver_witness",
        "weaver_receipt",
        "independent_witness",
        "trace_verified",
        "provenance_status",
        "e4",
        "E4",
        "formal_source_disposition",
        "package_readiness",
        "package_ready",
        "readiness",
        "weaver_verdict",
        "weaver_commit",
        "weaver_tag",
        "annotated_tag",
        "witness_identity",
        "witness_independence",
        "independence_statement",
        "signature",
        "signatures",
        "public_key",
        "public_keys",
        "execution_authorized",
        "execution_authorization",
        "envelope_disposition",
        "PASS",
        "FAIL",
        "PARTIAL",
        "INDETERMINATE",
        "READY",
        "NOT READY",
        "READY WITH LIMITATIONS",
    }
)

_FORBIDDEN_ENVELOPE_AUTHORITY_TOKENS = frozenset(
    {
        "PASS",
        "FAIL",
        "PARTIAL",
        "INDETERMINATE",
        "READY",
        "READY WITH LIMITATIONS",
        "NOT READY",
        "VERIFIED",
        "verified",
    }
)

_FORBIDDEN_SOURCE_AUTHORITY_KEYS = frozenset(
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
        "independent_witness",
        "formal_source_disposition",
        "package_readiness",
    }
)

_FORBIDDEN_SOURCE_DISPOSITION_TOKENS = frozenset(
    {
        "VERIFIED",
        "PASS",
        "verified",
        "TRUE",
        "APPROVED",
        "ADMITTED",
        "REPLAYED",
        "EXECUTED",
        "FAIL",
        "PARTIAL",
        "INDETERMINATE",
        "READY",
        "READY WITH LIMITATIONS",
        "NOT READY",
    }
)


class VerificationPreHandoffEnvelopeError(ValueError):
    """Fail-closed rejection of an unusable pre-handoff envelope request."""


def build_verification_pre_handoff_envelope(
    verification_result: Mapping[str, Any],
    *,
    envelope_id: Any,
    locator: Any = None,
    content_address: Any = None,
    content_address_algorithm: Any = None,
    serialization_bytes: Any = None,
    **extra: Any,
) -> dict[str, Any]:
    """Return a separate in-memory verification pre-handoff envelope.

    Does not mutate the source IG-05-A verification-result. Does not invent
    envelope identity, locator, content address, witness identity, signature,
    public key, Weaver commit/tag, or current time. Does not claim Weaver
    witness, receipt, readiness, or execution.
    """
    request = validate_verification_pre_handoff_envelope_request(
        verification_result,
        envelope_id=envelope_id,
        locator=locator,
        content_address=content_address,
        content_address_algorithm=content_address_algorithm,
        serialization_bytes=serialization_bytes,
        **extra,
    )
    disposition = (
        DISPOSITION_REFUSED
        if request["refusal_reasons"]
        else DISPOSITION_ASSEMBLED
    )
    envelope: dict[str, Any] = {
        "record_class": RECORD_CLASS,
        "envelope_scope": ENVELOPE_SCOPE,
        "envelope_id": request["envelope_id"],
        "envelope_disposition": disposition,
        "verification_result": request["verification_result"],
        "source_reference": request["source_reference"],
        "content_identity": _content_identity(request),
        "unchecked": list(UNCHECKED_ITEMS),
        "non_claims": dict(ENVELOPE_NON_CLAIMS),
    }
    if request["refusal_reasons"]:
        envelope["refusal_reasons"] = list(request["refusal_reasons"])
    return envelope


def validate_verification_pre_handoff_envelope_request(
    verification_result: Mapping[str, Any],
    *,
    envelope_id: Any,
    locator: Any = None,
    content_address: Any = None,
    content_address_algorithm: Any = None,
    serialization_bytes: Any = None,
    **extra: Any,
) -> dict[str, Any]:
    """Validate request arguments. Fail closed on unusable request shape."""
    if not isinstance(verification_result, Mapping):
        raise VerificationPreHandoffEnvelopeError(
            "verification_result must be a mapping"
        )
    _validate_ig05_a_result(verification_result)
    request: dict[str, Any] = {
        "verification_result": _json_copy(verification_result),
        "envelope_id": _require_envelope_id(envelope_id),
        "source_reference": _require_source_reference(
            locator=locator,
            content_address=content_address,
            content_address_algorithm=content_address_algorithm,
        ),
        "serialization_bytes": _require_optional_bytes(serialization_bytes),
        "refusal_reasons": _collect_refusal_reasons(extra),
    }
    return request


def _content_identity(request: Mapping[str, Any]) -> dict[str, Any]:
    supplied = request["serialization_bytes"]
    identity = {
        "hash_match_is_not_weaver_integrity": True,
        "does_not_claim_canonicalization": True,
        "does_not_claim_repository_identity": True,
        "does_not_claim_archive_authenticity": True,
        "does_not_claim_weaver_acceptance": True,
        "does_not_claim_witness_integrity": True,
        "does_not_claim_content_provenance_beyond_supplied_bytes": True,
        "supplied_bytes_identity_only": True,
    }
    if supplied is None:
        identity["status"] = CONTENT_IDENTITY_NOT_CHECKED
        return identity
    digest = hashlib.sha256(supplied).hexdigest()
    identity["status"] = CONTENT_IDENTITY_CALCULATED
    identity["algorithm"] = CONTENT_IDENTITY_ALGORITHM
    identity["digest"] = digest
    source_address = request["source_reference"].get("content_address")
    if isinstance(source_address, str) and source_address != "":
        identity["matches_caller_supplied_content_address"] = (
            digest.lower() == source_address.lower()
        )
    return identity


def _collect_refusal_reasons(extra: Mapping[str, Any]) -> list[str]:
    reasons: list[str] = []
    for key, value in extra.items():
        name = str(key)
        if name in _FORBIDDEN_ENVELOPE_CLAIM_KEYS:
            reasons.append(f"envelope-level claim is not authorized: {name}")
            continue
        if isinstance(value, str) and value.strip() in _FORBIDDEN_ENVELOPE_AUTHORITY_TOKENS:
            reasons.append(
                "Weaver/readiness vocabulary is not authorized as envelope authority: "
                + value.strip()
            )
            continue
        if isinstance(value, bool) and value is True and name in {
            "weaver_witness",
            "weaver_receipt",
            "independent_witness",
            "trace_verified",
        }:
            reasons.append(f"envelope-level claim is not authorized: {name}")
            continue
        raise VerificationPreHandoffEnvelopeError(f"unsupported field: {name}")
    return sorted(reasons)


def _validate_ig05_a_result(result: Mapping[str, Any]) -> None:
    extra = {str(key) for key in result.keys()} - set(IG05_A_REQUIRED_KEYS)
    if extra:
        raise VerificationPreHandoffEnvelopeError(
            "malformed IG-05-A result: unsupported field: " + ", ".join(sorted(extra))
        )
    missing = [key for key in IG05_A_REQUIRED_KEYS if key not in result]
    if missing:
        raise VerificationPreHandoffEnvelopeError(
            "malformed IG-05-A result: missing field: " + ", ".join(missing)
        )
    if result.get("record_class") != IG05_A_RECORD_CLASS:
        raise VerificationPreHandoffEnvelopeError(
            "malformed IG-05-A result: record_class must be DecisionTraceStructuralVerificationResult"
        )
    if result.get("verification_scope") != IG05_A_VERIFICATION_SCOPE:
        raise VerificationPreHandoffEnvelopeError(
            "malformed IG-05-A result: unsupported verification_scope"
        )
    disposition = result.get("structural_disposition")
    if disposition in _FORBIDDEN_SOURCE_DISPOSITION_TOKENS:
        raise VerificationPreHandoffEnvelopeError(
            "Weaver/readiness vocabulary is not authorized as source envelope authority"
        )
    if disposition not in ALLOWED_SOURCE_DISPOSITIONS:
        raise VerificationPreHandoffEnvelopeError(
            "malformed IG-05-A result: unsupported structural_disposition"
        )

    non_claims = result.get("non_claims")
    if not isinstance(non_claims, Mapping) or dict(non_claims) != dict(
        IG05_A_RESULT_NON_CLAIMS
    ):
        raise VerificationPreHandoffEnvelopeError(
            "malformed IG-05-A result: non_claims must be the frozen IG-05-A flags"
        )

    unchecked = result.get("unchecked")
    if not isinstance(unchecked, list) or any(
        not isinstance(item, str) or item == "" for item in unchecked
    ):
        raise VerificationPreHandoffEnvelopeError(
            "malformed IG-05-A result: unchecked must be a list of non-empty strings"
        )
    missing_unchecked = [item for item in IG05_A_UNCHECKED_PLANES if item not in unchecked]
    if missing_unchecked:
        raise VerificationPreHandoffEnvelopeError(
            "malformed IG-05-A result: unchecked is missing required planes"
        )

    checks = result.get("checks")
    if not isinstance(checks, Mapping):
        raise VerificationPreHandoffEnvelopeError(
            "malformed IG-05-A result: checks must be a mapping"
        )
    missing_checks = [key for key in IG05_A_CHECK_KEYS if key not in checks]
    if missing_checks:
        raise VerificationPreHandoffEnvelopeError(
            "malformed IG-05-A result: missing check: " + ", ".join(missing_checks)
        )
    extra_checks = {str(key) for key in checks.keys()} - set(IG05_A_CHECK_KEYS)
    if extra_checks:
        raise VerificationPreHandoffEnvelopeError(
            "malformed IG-05-A result: unsupported check: " + ", ".join(sorted(extra_checks))
        )
    for key in IG05_A_CHECK_KEYS:
        check = checks[key]
        if not isinstance(check, Mapping):
            raise VerificationPreHandoffEnvelopeError(
                f"malformed IG-05-A result: checks.{key} must be a mapping"
            )
        status = check.get("status")
        if status not in ALLOWED_CHECK_STATUSES:
            raise VerificationPreHandoffEnvelopeError(
                f"malformed IG-05-A result: checks.{key}.status is unsupported"
            )

    self_claim = checks["verification_self_claim_protection"]
    if self_claim.get("endorsed") is not False:
        raise VerificationPreHandoffEnvelopeError(
            "verification self-claim endorsement is not authorized"
        )

    pinned = checks["pinned_bytes"]
    if pinned.get("hash_match_is_not_truth") is False:
        raise VerificationPreHandoffEnvelopeError(
            "truth-verification claim is not authorized"
        )
    if pinned.get("hash_match_is_not_authenticity") is False:
        raise VerificationPreHandoffEnvelopeError(
            "authenticity claim is not authorized"
        )
    for comparison in pinned.get("comparisons", []) or []:
        if isinstance(comparison, Mapping):
            if comparison.get("authenticity_claimed") is True:
                raise VerificationPreHandoffEnvelopeError(
                    "authenticity claim is not authorized"
                )
            if comparison.get("truth_claimed") is True:
                raise VerificationPreHandoffEnvelopeError(
                    "truth-verification claim is not authorized"
                )

    _reject_forbidden_source_claims(result)


def _reject_forbidden_source_claims(value: Any, path: str = "") -> None:
    if isinstance(value, Mapping):
        for key, nested in value.items():
            name = str(key)
            child = f"{path}.{name}" if path else name
            if name in _FORBIDDEN_SOURCE_AUTHORITY_KEYS:
                raise VerificationPreHandoffEnvelopeError(
                    f"authority-expanding field is not authorized: {child}"
                )
            if name in {"authenticity_claimed", "truth_claimed"} and nested is True:
                raise VerificationPreHandoffEnvelopeError(
                    "truth-verification claim is not authorized"
                )
            if name == "provenance_status" and nested == "verified":
                raise VerificationPreHandoffEnvelopeError(
                    "provenance_status verified is not authorized for this profile"
                )
            if name == "trace_verified" and nested is True:
                raise VerificationPreHandoffEnvelopeError(
                    "trace_verified true is not authorized for this profile"
                )
            _reject_claim_value(nested, child)
            _reject_forbidden_source_claims(nested, child)
    elif isinstance(value, list):
        for index, nested in enumerate(value):
            child = f"{path}[{index}]"
            _reject_claim_value(nested, child)
            _reject_forbidden_source_claims(nested, child)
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
    if leaf.startswith("unchecked[") or path.startswith("unchecked["):
        return
    token = value.strip()
    if token in _FORBIDDEN_SOURCE_DISPOSITION_TOKENS:
        raise VerificationPreHandoffEnvelopeError(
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
        "ready with limitations",
        "not ready",
    )
    if any(phrase in lowered for phrase in forbidden_phrases):
        raise VerificationPreHandoffEnvelopeError(
            f"forbidden verification vocabulary is not authorized: {path}"
        )


def _require_envelope_id(value: Any) -> str:
    if value is None:
        raise VerificationPreHandoffEnvelopeError("caller must supply envelope_id")
    text = _require_bounded_string(value, "envelope_id", _ENVELOPE_ID_MAX)
    if any(char not in _ENVELOPE_ID_CHARS for char in text):
        raise VerificationPreHandoffEnvelopeError(
            "envelope_id contains unsupported characters"
        )
    return text


def _require_source_reference(
    *,
    locator: Any,
    content_address: Any,
    content_address_algorithm: Any,
) -> dict[str, Any]:
    locator_supplied = locator is not None
    address_supplied = content_address is not None
    algorithm_supplied = content_address_algorithm is not None
    if not locator_supplied and not address_supplied:
        raise VerificationPreHandoffEnvelopeError(
            "caller must supply locator and/or content_address"
        )
    if address_supplied != algorithm_supplied:
        raise VerificationPreHandoffEnvelopeError(
            "content_address and content_address_algorithm must be supplied together"
        )
    reference: dict[str, Any] = {}
    if locator_supplied:
        reference["locator"] = _require_bounded_string(locator, "locator", _LOCATOR_MAX)
    if address_supplied:
        reference["content_address"] = _require_bounded_string(
            content_address, "content_address", _CONTENT_ADDRESS_MAX
        )
        reference["content_address_algorithm"] = _require_bounded_string(
            content_address_algorithm,
            "content_address_algorithm",
            _CONTENT_ADDRESS_ALGORITHM_MAX,
        )
    return reference


def _require_optional_bytes(value: Any) -> bytes | None:
    if value is None:
        return None
    if not isinstance(value, (bytes, bytearray)):
        raise VerificationPreHandoffEnvelopeError(
            "serialization_bytes must be bytes or None"
        )
    return bytes(value)


def _require_bounded_string(value: Any, label: str, maximum: int) -> str:
    if not isinstance(value, str) or value == "":
        raise VerificationPreHandoffEnvelopeError(f"{label} must be a non-empty string")
    if len(value) > maximum:
        raise VerificationPreHandoffEnvelopeError(f"{label} exceeds maximum length")
    if any(char in value for char in ("\n", "\r", "\0")):
        raise VerificationPreHandoffEnvelopeError(
            f"{label} contains unsupported characters"
        )
    return value


def _json_copy(value: Any) -> Any:
    if isinstance(value, Mapping):
        return {str(key): _json_copy(nested) for key, nested in value.items()}
    if isinstance(value, list):
        return [_json_copy(nested) for nested in value]
    return value
