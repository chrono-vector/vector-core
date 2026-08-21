"""VECTOR → Weaver Handoff Control v0.

Deterministic, bounded control layer that turns an existing IG-06
pre-handoff envelope plus Decision Trace, Verification Result, Replay
Contract, and replay-eligibility identity into a content-addressed
Weaver Handoff Request.

This is not human handoff authorization, not Weaver invocation, not
replay execution, not evidence admission, not truth verification, and
not Stage 6.

Pre-handoff readiness ≠ human handoff authorization ≠ Weaver invocation.

A Weaver Handoff Request may be ready for human authorization while
Weaver invocation remains explicitly unauthorized.
"""

from __future__ import annotations

import errno
import hashlib
import json
import os
from pathlib import Path
from typing import Any, Mapping, Union

SCHEMA_ID = "vector-weaver-handoff-request-v0"
SCHEMA_VERSION = "0"
ARTIFACT_CLASS = "vector_weaver_handoff_request"

TARGET_WEAVER_FORGE = "WEAVER_FORGE"
OPERATION_INDEPENDENT_REVIEW_OF_VECTOR_PREHANDOFF_PACKAGE = (
    "INDEPENDENT_REVIEW_OF_VECTOR_PREHANDOFF_PACKAGE"
)
SUPPORTED_OPERATIONS = frozenset(
    {OPERATION_INDEPENDENT_REVIEW_OF_VECTOR_PREHANDOFF_PACKAGE}
)

LOCATOR_SCHEME = "vector-weaver-handoff-local-v0"
REQUEST_ID_PREFIX = "vwh-v0-"
REQUEST_ID_DIGEST_LEN = 32
HEX_DIGITS = frozenset("0123456789abcdef")
SHA256_HEX_LEN = 64

DISPOSITION_DRY_RUN_READY = "DRY_RUN_READY"
DISPOSITION_WRITTEN = "WEAVER_HANDOFF_REQUEST_WRITTEN"
DISPOSITION_ALREADY_PRESENT = "ALREADY_PRESENT"
DISPOSITION_OUTPUT_COLLISION = "OUTPUT_COLLISION"

READINESS_READY = "READY_FOR_HUMAN_HANDOFF_AUTHORIZATION"
READINESS_HOLD = "HOLD_FOR_MISSING_HANDOFF_REQUIREMENT"
READINESS_REJECT = "REJECT_HANDOFF_REQUEST"
STOP_HUMAN_AUTHORIZATION_REQUIRED = "HUMAN WEAVER HANDOFF AUTHORIZATION REQUIRED"

IG06_RECORD_CLASS = "VerificationPreHandoffEnvelope"
IG06_ENVELOPE_SCOPE = "pure_in_memory_verification_pre_handoff_v0"
IG06_DISPOSITION_ASSEMBLED = "PRE_HANDOFF_ENVELOPE_ASSEMBLED"
IG06_DISPOSITION_REFUSED = "PRE_HANDOFF_ENVELOPE_REFUSED"
ALLOWED_ENVELOPE_DISPOSITIONS = frozenset(
    {IG06_DISPOSITION_ASSEMBLED, IG06_DISPOSITION_REFUSED}
)

IG05_A_DISPOSITION_PASSED = "STRUCTURAL_CHECK_PASSED"
CORE02_SCHEMA_ID = "vector-verification-result-record-v0"
CORE02_LOCATOR_SCHEME = "vector-verification-result-local-v0"
CORE02_RECORD_ID_PREFIX = "vvr-v0-"
CORE03_SCHEMA_ID = "vector-replay-contract-v0"
CORE03_LOCATOR_SCHEME = "vector-replay-contract-local-v0"
CORE03_CONTRACT_ID_PREFIX = "vrc-v0-"
CONTENT_ADDRESS_ALGORITHM = "sha256"
ID_DIGEST_LEN = 32

ELIGIBILITY_ELIGIBLE = "REPLAY_ELIGIBLE_BY_CONTRACT"
ELIGIBILITY_NOT_ELIGIBLE = "REPLAY_NOT_ELIGIBLE"
ELIGIBILITY_UNRESOLVED = "REPLAY_REQUIREMENTS_UNRESOLVED"
ELIGIBILITY_MISSING = "MISSING"
ALLOWED_ELIGIBILITY_DISPOSITIONS = frozenset(
    {
        ELIGIBILITY_ELIGIBLE,
        ELIGIBILITY_NOT_ELIGIBLE,
        ELIGIBILITY_UNRESOLVED,
        ELIGIBILITY_MISSING,
    }
)

CANONICAL_STATUS_NONCANONICAL = "noncanonical"
ADMISSION_STATUS_NOT_ADMITTED = "not_admitted"

MANIFEST_CLASS_ENVELOPE = "verification_pre_handoff_envelope"
MANIFEST_CLASS_DECISION_TRACE = "decision_trace"
MANIFEST_CLASS_VERIFICATION_RESULT = "vector_verification_result_record"
MANIFEST_CLASS_REPLAY_CONTRACT = "vector_replay_contract"
MANIFEST_CLASS_ELIGIBILITY = "decision_trace_replay_eligibility_result"
MANIFEST_CLASS_ORDER = (
    MANIFEST_CLASS_ENVELOPE,
    MANIFEST_CLASS_DECISION_TRACE,
    MANIFEST_CLASS_VERIFICATION_RESULT,
    MANIFEST_CLASS_REPLAY_CONTRACT,
    MANIFEST_CLASS_ELIGIBILITY,
)

AUTHORITY = {
    "human_handoff_authorization_required": True,
    "human_handoff_authorized": False,
    "weaver_invocation_authorized": False,
    "execution_authorized": False,
    "evidence_admitted": False,
    "truth_verified": False,
    "replay_execution_authorized": False,
    "stage6_entered": False,
}
LIMITATIONS = (
    "preparation/control only",
    "no Weaver invocation",
    "no external Weaver response",
    "no witness receipt",
    "human authorization required",
    "local store only",
    "no automatic dispatch",
    "no replay execution",
    "no Stage 6",
)
NON_CLAIMS = {
    "pre_handoff_readiness_is_not_human_handoff_authorization": True,
    "human_handoff_authorization_is_not_weaver_invocation": True,
    "handoff_request_is_not_weaver_invocation": True,
    "does_not_authorize_weaver_invocation": True,
    "does_not_execute_replay": True,
    "does_not_admit_evidence": True,
    "does_not_verify_truth": True,
    "does_not_enter_stage6": True,
    "does_not_dispatch_automatically": True,
    "does_not_mutate_ig06_envelope": True,
}

_REQUEST_REQUIRED_KEYS = (
    "schema_id",
    "schema_version",
    "artifact_class",
    "request_id",
    "locator",
    "target_system",
    "requested_operation",
    "pre_handoff_envelope",
    "decision_trace",
    "verification_result_reference",
    "replay_contract_reference",
    "replay_eligibility",
    "payload_manifest",
    "readiness",
    "authority",
    "limitations",
    "non_claims",
)
_REQUEST_ALLOWED_KEYS = frozenset(_REQUEST_REQUIRED_KEYS)
_ENVELOPE_BINDING_KEYS = (
    "envelope_id",
    "record_class",
    "envelope_scope",
    "envelope_disposition",
    "content_sha256",
)
_DECISION_TRACE_BINDING_KEYS = (
    "decision_trace_id",
    "content_sha256",
)
_VERIFICATION_REFERENCE_KEYS = (
    "record_id",
    "locator",
    "content_address",
    "content_address_algorithm",
    "structural_disposition",
)
_REPLAY_CONTRACT_REFERENCE_KEYS = (
    "replay_contract_id",
    "locator",
    "content_sha256",
)
_ELIGIBILITY_BINDING_KEYS = (
    "status",
    "eligibility_disposition",
    "replay_contract_id",
)
_MANIFEST_REQUIRED_KEYS = (
    "artifact_class",
    "artifact_id",
    "content_sha256",
    "canonical_status",
    "admission_status",
)
_MANIFEST_OPTIONAL_KEYS = frozenset({"locator"})
_AUTHORITY_TRUE_KEY = "human_handoff_authorization_required"
_AUTHORITY_FALSE_KEYS = (
    "human_handoff_authorized",
    "weaver_invocation_authorized",
    "execution_authorized",
    "evidence_admitted",
    "truth_verified",
    "replay_execution_authorized",
    "stage6_entered",
)
_AUTHORITY_INFLATION_KEYS = frozenset(
    {
        *_AUTHORITY_FALSE_KEYS,
        "weaver_authorized",
        "stage_6_entered",
        "execute",
        "approved",
        "admitted",
        "replay",
        "weaver_invocation",
        "truth_verified",
        "human_authorized",
        "handoff_authorized",
    }
)
_JSON_NEWLINE = "\n"
_IDENTITY_KEYS = (
    "schema_id",
    "schema_version",
    "artifact_class",
    "target_system",
    "requested_operation",
    "pre_handoff_envelope",
    "decision_trace",
    "verification_result_reference",
    "replay_contract_reference",
    "replay_eligibility",
    "payload_manifest",
    "authority",
    "limitations",
    "non_claims",
)

PathLike = Union[str, os.PathLike[str], Path]


class WeaverHandoffControlError(ValueError):
    """Fail-closed rejection of an unusable Weaver Handoff Request v0."""


def build_weaver_handoff_request_v0(
    *,
    pre_handoff_envelope: Any,
    decision_trace: Any,
    verification_result_reference: Any,
    replay_contract: Any,
    replay_eligibility: Any = None,
    target_system: Any = TARGET_WEAVER_FORGE,
    requested_operation: Any = (
        OPERATION_INDEPENDENT_REVIEW_OF_VECTOR_PREHANDOFF_PACKAGE
    ),
    **extra: Any,
) -> dict[str, Any]:
    """Return one bounded Weaver Handoff Request v0.

    Does not mutate caller-supplied inputs. Does not invent wall-clock time,
    UUIDs, machine identity, or absolute paths. Does not authorize human
    handoff or invoke Weaver.
    """
    _reject_true_authority_inflation(extra)
    if extra:
        raise WeaverHandoffControlError(
            "unsupported field: " + ", ".join(sorted(str(key) for key in extra))
        )
    envelope_copy = _json_copy(
        _require_mapping(pre_handoff_envelope, "pre_handoff_envelope")
    )
    trace_copy = _json_copy(_require_mapping(decision_trace, "decision_trace"))
    envelope_binding = _normalize_envelope_binding(envelope_copy)
    decision_trace_binding = _normalize_decision_trace_binding(trace_copy)
    verification_reference = _normalize_verification_result_reference(
        verification_result_reference
    )
    contract_reference, contract_copy = _normalize_replay_contract_reference(
        replay_contract
    )
    eligibility_binding, eligibility_copy = _normalize_replay_eligibility(
        replay_eligibility
    )
    _assert_identity_alignment(
        envelope_copy,
        decision_trace_binding,
        verification_reference,
        contract_reference,
        eligibility_binding,
    )
    target = _require_target_system(target_system)
    operation = _require_requested_operation(requested_operation)
    payload_manifest = _build_payload_manifest(
        envelope=envelope_copy,
        envelope_binding=envelope_binding,
        decision_trace=trace_copy,
        decision_trace_binding=decision_trace_binding,
        verification_result_reference=verification_result_reference,
        verification_reference=verification_reference,
        replay_contract=contract_copy,
        contract_reference=contract_reference,
        eligibility=eligibility_copy,
        eligibility_binding=eligibility_binding,
    )
    identity_payload = {
        "schema_id": SCHEMA_ID,
        "schema_version": SCHEMA_VERSION,
        "artifact_class": ARTIFACT_CLASS,
        "target_system": target,
        "requested_operation": operation,
        "pre_handoff_envelope": envelope_binding,
        "decision_trace": decision_trace_binding,
        "verification_result_reference": verification_reference,
        "replay_contract_reference": contract_reference,
        "replay_eligibility": eligibility_binding,
        "payload_manifest": payload_manifest,
        "authority": dict(AUTHORITY),
        "limitations": list(LIMITATIONS),
        "non_claims": dict(NON_CLAIMS),
    }
    request_id = _request_id_from_payload(identity_payload)
    request = {
        **identity_payload,
        "request_id": request_id,
        "locator": _locator_from_request_id(request_id),
        "readiness": _derive_readiness(identity_payload),
    }
    return validate_weaver_handoff_request_v0(request)


def validate_weaver_handoff_request_v0(request: Mapping[str, Any]) -> dict[str, Any]:
    """Validate one in-memory Weaver Handoff Request v0. Fail closed.

    Returns a new mapping containing only schema-authorized keys.
    Authority flags remain frozen. Request ID and locator must match
    the deterministic derivation from semantic content.
    """
    if not isinstance(request, Mapping):
        raise WeaverHandoffControlError("weaver handoff request must be a mapping")
    extra = {str(key) for key in request.keys()} - _REQUEST_ALLOWED_KEYS
    if extra:
        raise WeaverHandoffControlError("unsupported field: " + ", ".join(sorted(extra)))
    missing = [key for key in _REQUEST_REQUIRED_KEYS if key not in request]
    if missing:
        raise WeaverHandoffControlError("missing field: " + ", ".join(missing))

    _require_const(request, "schema_id", SCHEMA_ID)
    _require_const(request, "schema_version", SCHEMA_VERSION)
    _require_const(request, "artifact_class", ARTIFACT_CLASS)

    authority = _normalize_authority(request.get("authority"))
    target = _require_target_system(request.get("target_system"))
    operation = _require_requested_operation(request.get("requested_operation"))
    envelope_binding = _normalize_stored_envelope_binding(
        request.get("pre_handoff_envelope")
    )
    decision_trace_binding = _normalize_stored_decision_trace_binding(
        request.get("decision_trace")
    )
    verification_reference = _normalize_verification_result_reference(
        request.get("verification_result_reference")
    )
    contract_reference = _normalize_stored_replay_contract_reference(
        request.get("replay_contract_reference")
    )
    eligibility_binding = _normalize_stored_replay_eligibility(
        request.get("replay_eligibility")
    )
    payload_manifest = _normalize_payload_manifest(request.get("payload_manifest"))
    limitations = _require_string_list(request.get("limitations"), "limitations")
    if limitations != list(LIMITATIONS):
        raise WeaverHandoffControlError("invalid limitations")
    non_claims = request.get("non_claims")
    if not isinstance(non_claims, Mapping) or dict(non_claims) != dict(NON_CLAIMS):
        raise WeaverHandoffControlError("invalid non_claims")

    request_id = _require_request_id(request.get("request_id"))
    locator = _require_locator(request.get("locator"))
    expected_locator = _locator_from_request_id(request_id)
    if locator != expected_locator:
        raise WeaverHandoffControlError("locator does not match request_id")

    identity_payload = {
        "schema_id": SCHEMA_ID,
        "schema_version": SCHEMA_VERSION,
        "artifact_class": ARTIFACT_CLASS,
        "target_system": target,
        "requested_operation": operation,
        "pre_handoff_envelope": envelope_binding,
        "decision_trace": decision_trace_binding,
        "verification_result_reference": verification_reference,
        "replay_contract_reference": contract_reference,
        "replay_eligibility": eligibility_binding,
        "payload_manifest": payload_manifest,
        "authority": authority,
        "limitations": list(LIMITATIONS),
        "non_claims": dict(NON_CLAIMS),
    }
    expected_request_id = _request_id_from_payload(identity_payload)
    if request_id != expected_request_id:
        raise WeaverHandoffControlError(
            "request_id does not match semantic content identity"
        )
    readiness = _derive_readiness(identity_payload)
    stored_readiness = _normalize_readiness(request.get("readiness"))
    if stored_readiness["disposition"] != readiness["disposition"]:
        raise WeaverHandoffControlError("readiness does not match semantic content")
    return {
        **identity_payload,
        "request_id": request_id,
        "locator": expected_locator,
        "readiness": readiness,
    }


def evaluate_weaver_handoff_readiness_v0(request: Mapping[str, Any]) -> dict[str, Any]:
    """Return readiness for one validated request without mutating it.

    Readiness means only that a human can review the request. It does
    not authorize Weaver invocation.
    """
    if isinstance(request, Mapping):
        snapshot = _dump(request)
    else:
        snapshot = None
    validated = validate_weaver_handoff_request_v0(request)
    if snapshot is not None and _dump(request) != snapshot:
        raise WeaverHandoffControlError("inputs must not be mutated")
    return dict(validated["readiness"])


def write_weaver_handoff_request_v0(
    request: Mapping[str, Any],
    *,
    handoff_root: PathLike,
    dry_run: bool = True,
) -> dict[str, Any]:
    """Persist one validated request under an explicit local root.

    Default dry_run=True performs no directory or file creation.
    Byte-identical existing requests return ALREADY_PRESENT. Different
    existing bytes return OUTPUT_COLLISION and are not overwritten.
    """
    validated = validate_weaver_handoff_request_v0(request)
    root = _validate_handoff_root(handoff_root)
    filename = _filename_for_request_id(validated["request_id"])
    payload = _canonical_json_bytes(validated)
    digest = hashlib.sha256(payload).hexdigest()
    dest = root / filename
    result_kwargs = {
        "request_id": validated["request_id"],
        "locator": validated["locator"],
        "filename": filename,
        "target_path": str(dest),
        "content_sha256": digest,
        "bytes_length": len(payload),
        "readiness_disposition": validated["readiness"]["disposition"],
    }
    if dry_run:
        return _write_result(
            disposition=DISPOSITION_DRY_RUN_READY,
            dry_run=True,
            **result_kwargs,
        )

    root.mkdir(parents=True, exist_ok=True)
    existing_disposition = _existing_dest_disposition(dest, payload)
    if existing_disposition is not None:
        return _write_result(
            disposition=existing_disposition,
            dry_run=False,
            **result_kwargs,
        )

    temp_path = root / f".{filename}.partial"
    try:
        _write_temp_payload(temp_path, payload)
        existing_disposition = _existing_dest_disposition(dest, payload)
        if existing_disposition is not None:
            _unlink_quietly(temp_path)
            return _write_result(
                disposition=existing_disposition,
                dry_run=False,
                **result_kwargs,
            )
        try:
            _publish_exclusive(temp_path, dest)
        except FileExistsError:
            _unlink_quietly(temp_path)
            existing_disposition = _existing_dest_disposition(dest, payload)
            if existing_disposition is None:
                return _write_result(
                    disposition=DISPOSITION_OUTPUT_COLLISION,
                    dry_run=False,
                    **result_kwargs,
                )
            return _write_result(
                disposition=existing_disposition,
                dry_run=False,
                **result_kwargs,
            )
    except Exception:
        _unlink_quietly(temp_path)
        raise

    return _write_result(
        disposition=DISPOSITION_WRITTEN,
        dry_run=False,
        **result_kwargs,
    )


def build_weaver_handoff_locator(request: Mapping[str, Any]) -> str:
    """Return the deterministic local locator for one validated request."""
    validated = validate_weaver_handoff_request_v0(request)
    return validated["locator"]


def resolve_weaver_handoff_request_v0(
    locator: Any,
    *,
    handoff_root: PathLike,
) -> dict[str, Any]:
    """Resolve one local locator to a validated request under handoff_root.

    Rejects malformed locators, path traversal, missing files, corrupted
    JSON, schema-invalid requests, and locator/request mismatch.
    """
    request_id = _parse_locator(locator)
    root = _validate_handoff_root(handoff_root)
    filename = _filename_for_request_id(request_id)
    dest = (root / filename).resolve()
    try:
        dest.relative_to(root.resolve())
    except ValueError as exc:
        raise WeaverHandoffControlError(
            "locator resolution escaped handoff_root"
        ) from exc
    if not dest.is_file():
        raise WeaverHandoffControlError("weaver handoff request not found")
    try:
        raw = dest.read_text(encoding="utf-8")
        parsed = json.loads(raw)
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise WeaverHandoffControlError(
            "stored weaver handoff request is not valid JSON"
        ) from exc
    if not isinstance(parsed, Mapping):
        raise WeaverHandoffControlError(
            "stored weaver handoff request must be a JSON object"
        )
    validated = validate_weaver_handoff_request_v0(parsed)
    if validated["request_id"] != request_id:
        raise WeaverHandoffControlError("locator/request_id mismatch")
    if validated["locator"] != locator:
        raise WeaverHandoffControlError("locator/request mismatch")
    stored_digest = hashlib.sha256(dest.read_bytes()).hexdigest()
    expected_digest = hashlib.sha256(_canonical_json_bytes(validated)).hexdigest()
    if stored_digest != expected_digest:
        raise WeaverHandoffControlError(
            "stored weaver handoff request content identity mismatch"
        )
    return validated


def _normalize_envelope_binding(envelope: Mapping[str, Any]) -> dict[str, str]:
    extra = {str(key) for key in envelope.keys()}
    required = {
        "record_class",
        "envelope_scope",
        "envelope_id",
        "envelope_disposition",
        "verification_result",
    }
    missing = [key for key in sorted(required) if key not in extra]
    if missing:
        raise WeaverHandoffControlError(
            "missing envelope field: " + ", ".join(missing)
        )
    if envelope.get("record_class") != IG06_RECORD_CLASS:
        raise WeaverHandoffControlError("invalid pre-handoff envelope record_class")
    if envelope.get("envelope_scope") != IG06_ENVELOPE_SCOPE:
        raise WeaverHandoffControlError("invalid pre-handoff envelope_scope")
    envelope_id = _require_non_empty_string(envelope.get("envelope_id"), "envelope_id")
    disposition = _require_non_empty_string(
        envelope.get("envelope_disposition"), "envelope_disposition"
    )
    if disposition not in ALLOWED_ENVELOPE_DISPOSITIONS:
        raise WeaverHandoffControlError("unsupported envelope_disposition")
    if not isinstance(envelope.get("verification_result"), Mapping):
        raise WeaverHandoffControlError(
            "pre-handoff envelope verification_result must be a mapping"
        )
    return {
        "envelope_id": envelope_id,
        "record_class": IG06_RECORD_CLASS,
        "envelope_scope": IG06_ENVELOPE_SCOPE,
        "envelope_disposition": disposition,
        "content_sha256": _sha256_canonical(envelope),
    }


def _normalize_stored_envelope_binding(value: Any) -> dict[str, str]:
    mapping = _require_mapping(value, "pre_handoff_envelope")
    extra = {str(key) for key in mapping.keys()} - set(_ENVELOPE_BINDING_KEYS)
    if extra:
        raise WeaverHandoffControlError(
            "unsupported pre_handoff_envelope field: " + ", ".join(sorted(extra))
        )
    missing = [key for key in _ENVELOPE_BINDING_KEYS if key not in mapping]
    if missing:
        raise WeaverHandoffControlError(
            "missing pre_handoff_envelope field: " + ", ".join(missing)
        )
    if mapping.get("record_class") != IG06_RECORD_CLASS:
        raise WeaverHandoffControlError("invalid pre-handoff envelope record_class")
    if mapping.get("envelope_scope") != IG06_ENVELOPE_SCOPE:
        raise WeaverHandoffControlError("invalid pre-handoff envelope_scope")
    disposition = _require_non_empty_string(
        mapping.get("envelope_disposition"), "envelope_disposition"
    )
    if disposition not in ALLOWED_ENVELOPE_DISPOSITIONS:
        raise WeaverHandoffControlError("unsupported envelope_disposition")
    return {
        "envelope_id": _require_non_empty_string(
            mapping.get("envelope_id"), "envelope_id"
        ),
        "record_class": IG06_RECORD_CLASS,
        "envelope_scope": IG06_ENVELOPE_SCOPE,
        "envelope_disposition": disposition,
        "content_sha256": _require_sha256_hex(
            mapping.get("content_sha256"), "pre_handoff_envelope.content_sha256"
        ),
    }


def _normalize_decision_trace_binding(trace: Mapping[str, Any]) -> dict[str, str]:
    return {
        "decision_trace_id": _decision_trace_id(trace),
        "content_sha256": _sha256_canonical(trace),
    }


def _normalize_stored_decision_trace_binding(value: Any) -> dict[str, str]:
    mapping = _require_mapping(value, "decision_trace")
    extra = {str(key) for key in mapping.keys()} - set(_DECISION_TRACE_BINDING_KEYS)
    if extra:
        raise WeaverHandoffControlError(
            "unsupported decision_trace field: " + ", ".join(sorted(extra))
        )
    missing = [key for key in _DECISION_TRACE_BINDING_KEYS if key not in mapping]
    if missing:
        raise WeaverHandoffControlError(
            "missing decision_trace field: " + ", ".join(missing)
        )
    return {
        "decision_trace_id": _require_non_empty_string(
            mapping.get("decision_trace_id"), "decision_trace_id"
        ),
        "content_sha256": _require_sha256_hex(
            mapping.get("content_sha256"), "decision_trace.content_sha256"
        ),
    }


def _normalize_verification_result_reference(value: Any) -> dict[str, str]:
    if value is None:
        raise WeaverHandoffControlError("missing verification result reference")
    mapping = _require_mapping(value, "verification_result_reference")
    if mapping.get("schema_id") == CORE02_SCHEMA_ID:
        record_id = _require_core02_record_id(mapping.get("record_id"))
        locator = _require_core02_locator(mapping.get("locator"))
        if locator != f"{CORE02_LOCATOR_SCHEME}:{record_id}":
            raise WeaverHandoffControlError(
                "verification result locator does not match record_id"
            )
        verification_result = mapping.get("verification_result")
        if not isinstance(verification_result, Mapping):
            raise WeaverHandoffControlError(
                "verification_result_reference.verification_result must be a mapping"
            )
        disposition = verification_result.get("structural_disposition")
        if disposition != IG05_A_DISPOSITION_PASSED:
            raise WeaverHandoffControlError(
                "IG-05-A structural verification was not successful"
            )
        content_address = _sha256_canonical(_json_copy(mapping))
        return {
            "record_id": record_id,
            "locator": locator,
            "content_address": content_address,
            "content_address_algorithm": CONTENT_ADDRESS_ALGORITHM,
            "structural_disposition": IG05_A_DISPOSITION_PASSED,
        }

    extra = {str(key) for key in mapping.keys()} - set(_VERIFICATION_REFERENCE_KEYS)
    if extra:
        raise WeaverHandoffControlError(
            "unsupported verification_result_reference field: "
            + ", ".join(sorted(extra))
        )
    missing = [key for key in _VERIFICATION_REFERENCE_KEYS if key not in mapping]
    if missing:
        raise WeaverHandoffControlError(
            "missing verification_result_reference field: " + ", ".join(missing)
        )
    record_id = _require_core02_record_id(mapping.get("record_id"))
    locator = _require_core02_locator(mapping.get("locator"))
    if locator != f"{CORE02_LOCATOR_SCHEME}:{record_id}":
        raise WeaverHandoffControlError(
            "verification result locator does not match record_id"
        )
    content_address = _require_sha256_hex(
        mapping.get("content_address"), "content_address"
    )
    algorithm = _require_non_empty_string(
        mapping.get("content_address_algorithm"), "content_address_algorithm"
    )
    if algorithm != CONTENT_ADDRESS_ALGORITHM:
        raise WeaverHandoffControlError("unsupported content_address_algorithm")
    disposition = mapping.get("structural_disposition")
    if disposition != IG05_A_DISPOSITION_PASSED:
        raise WeaverHandoffControlError(
            "IG-05-A structural verification was not successful"
        )
    return {
        "record_id": record_id,
        "locator": locator,
        "content_address": content_address,
        "content_address_algorithm": CONTENT_ADDRESS_ALGORITHM,
        "structural_disposition": IG05_A_DISPOSITION_PASSED,
    }


def _normalize_replay_contract_reference(
    value: Any,
) -> tuple[dict[str, str], Mapping[str, Any] | None]:
    if value is None:
        raise WeaverHandoffControlError("missing replay contract")
    mapping = _require_mapping(value, "replay_contract")
    if mapping.get("schema_id") == CORE03_SCHEMA_ID:
        contract_id = _require_core03_contract_id(mapping.get("replay_contract_id"))
        locator = _require_core03_locator(mapping.get("locator"))
        if locator != f"{CORE03_LOCATOR_SCHEME}:{contract_id}":
            raise WeaverHandoffControlError(
                "replay contract locator does not match replay_contract_id"
            )
        copied = _json_copy(mapping)
        return (
            {
                "replay_contract_id": contract_id,
                "locator": locator,
                "content_sha256": _sha256_canonical(copied),
            },
            copied,
        )

    extra = {str(key) for key in mapping.keys()} - set(_REPLAY_CONTRACT_REFERENCE_KEYS)
    if extra:
        raise WeaverHandoffControlError(
            "unsupported replay_contract field: " + ", ".join(sorted(extra))
        )
    missing = [key for key in _REPLAY_CONTRACT_REFERENCE_KEYS if key not in mapping]
    if missing:
        raise WeaverHandoffControlError(
            "missing replay_contract field: " + ", ".join(missing)
        )
    contract_id = _require_core03_contract_id(mapping.get("replay_contract_id"))
    locator = _require_core03_locator(mapping.get("locator"))
    if locator != f"{CORE03_LOCATOR_SCHEME}:{contract_id}":
        raise WeaverHandoffControlError(
            "replay contract locator does not match replay_contract_id"
        )
    return (
        {
            "replay_contract_id": contract_id,
            "locator": locator,
            "content_sha256": _require_sha256_hex(
                mapping.get("content_sha256"), "replay_contract.content_sha256"
            ),
        },
        None,
    )


def _normalize_stored_replay_contract_reference(value: Any) -> dict[str, str]:
    mapping = _require_mapping(value, "replay_contract_reference")
    extra = {str(key) for key in mapping.keys()} - set(_REPLAY_CONTRACT_REFERENCE_KEYS)
    if extra:
        raise WeaverHandoffControlError(
            "unsupported replay_contract_reference field: "
            + ", ".join(sorted(extra))
        )
    missing = [key for key in _REPLAY_CONTRACT_REFERENCE_KEYS if key not in mapping]
    if missing:
        raise WeaverHandoffControlError(
            "missing replay_contract_reference field: " + ", ".join(missing)
        )
    contract_id = _require_core03_contract_id(mapping.get("replay_contract_id"))
    locator = _require_core03_locator(mapping.get("locator"))
    if locator != f"{CORE03_LOCATOR_SCHEME}:{contract_id}":
        raise WeaverHandoffControlError(
            "replay contract locator does not match replay_contract_id"
        )
    return {
        "replay_contract_id": contract_id,
        "locator": locator,
        "content_sha256": _require_sha256_hex(
            mapping.get("content_sha256"), "replay_contract_reference.content_sha256"
        ),
    }


def _normalize_replay_eligibility(
    value: Any,
) -> tuple[dict[str, str], Mapping[str, Any] | None]:
    if value is None:
        return (
            {
                "status": "missing",
                "eligibility_disposition": ELIGIBILITY_MISSING,
                "replay_contract_id": "",
            },
            None,
        )
    mapping = _require_mapping(value, "replay_eligibility")
    copied = _json_copy(mapping)
    disposition = mapping.get("eligibility_disposition")
    if not _is_non_empty_string(disposition):
        return (
            {
                "status": "missing",
                "eligibility_disposition": ELIGIBILITY_MISSING,
                "replay_contract_id": _optional_string(
                    mapping.get("replay_contract_id")
                ),
            },
            copied,
        )
    if disposition not in ALLOWED_ELIGIBILITY_DISPOSITIONS - {ELIGIBILITY_MISSING}:
        raise WeaverHandoffControlError("unsupported replay eligibility disposition")
    contract_id = mapping.get("replay_contract_id") or mapping.get("replay_contract_id")
    if _is_non_empty_string(contract_id):
        normalized_id = _require_core03_contract_id(contract_id)
    else:
        normalized_id = ""
    return (
        {
            "status": "present",
            "eligibility_disposition": disposition,
            "replay_contract_id": normalized_id,
        },
        copied,
    )


def _normalize_stored_replay_eligibility(value: Any) -> dict[str, str]:
    mapping = _require_mapping(value, "replay_eligibility")
    extra = {str(key) for key in mapping.keys()} - set(_ELIGIBILITY_BINDING_KEYS)
    if extra:
        raise WeaverHandoffControlError(
            "unsupported replay_eligibility field: " + ", ".join(sorted(extra))
        )
    missing = [key for key in _ELIGIBILITY_BINDING_KEYS if key not in mapping]
    if missing:
        raise WeaverHandoffControlError(
            "missing replay_eligibility field: " + ", ".join(missing)
        )
    status = _require_non_empty_string(mapping.get("status"), "replay_eligibility.status")
    if status not in {"present", "missing"}:
        raise WeaverHandoffControlError("invalid replay_eligibility.status")
    disposition = _require_non_empty_string(
        mapping.get("eligibility_disposition"), "eligibility_disposition"
    )
    if disposition not in ALLOWED_ELIGIBILITY_DISPOSITIONS:
        raise WeaverHandoffControlError("unsupported replay eligibility disposition")
    contract_id = mapping.get("replay_contract_id")
    if contract_id == "":
        normalized_id = ""
    else:
        normalized_id = _require_core03_contract_id(contract_id)
    if status == "missing" and disposition != ELIGIBILITY_MISSING:
        raise WeaverHandoffControlError("invalid missing replay eligibility")
    if status == "present" and disposition == ELIGIBILITY_MISSING:
        raise WeaverHandoffControlError("invalid present replay eligibility")
    return {
        "status": status,
        "eligibility_disposition": disposition,
        "replay_contract_id": normalized_id,
    }


def _assert_identity_alignment(
    envelope: Mapping[str, Any],
    decision_trace_binding: Mapping[str, str],
    verification_reference: Mapping[str, str],
    contract_reference: Mapping[str, str],
    eligibility_binding: Mapping[str, str],
) -> None:
    source_reference = envelope.get("source_reference")
    if isinstance(source_reference, Mapping):
        locator = source_reference.get("locator")
        if _is_non_empty_string(locator) and locator != verification_reference["locator"]:
            raise WeaverHandoffControlError(
                "pre-handoff envelope locator does not match verification result"
            )
    eligibility_contract_id = eligibility_binding.get("replay_contract_id")
    if (
        eligibility_binding.get("status") == "present"
        and eligibility_contract_id
        and eligibility_contract_id != contract_reference["replay_contract_id"]
    ):
        raise WeaverHandoffControlError(
            "replay eligibility contract id does not match replay contract"
        )
    _ = decision_trace_binding


def _build_payload_manifest(
    *,
    envelope: Mapping[str, Any],
    envelope_binding: Mapping[str, str],
    decision_trace: Mapping[str, Any],
    decision_trace_binding: Mapping[str, str],
    verification_result_reference: Any,
    verification_reference: Mapping[str, str],
    replay_contract: Mapping[str, Any] | None,
    contract_reference: Mapping[str, str],
    eligibility: Mapping[str, Any] | None,
    eligibility_binding: Mapping[str, str],
) -> list[dict[str, str]]:
    entries = [
        _manifest_entry(
            artifact_class=MANIFEST_CLASS_ENVELOPE,
            artifact_id=envelope_binding["envelope_id"],
            content_sha256=envelope_binding["content_sha256"],
        ),
        _manifest_entry(
            artifact_class=MANIFEST_CLASS_DECISION_TRACE,
            artifact_id=decision_trace_binding["decision_trace_id"],
            content_sha256=decision_trace_binding["content_sha256"],
        ),
        _manifest_entry(
            artifact_class=MANIFEST_CLASS_VERIFICATION_RESULT,
            artifact_id=verification_reference["record_id"],
            content_sha256=verification_reference["content_address"],
            locator=verification_reference["locator"],
        ),
        _manifest_entry(
            artifact_class=MANIFEST_CLASS_REPLAY_CONTRACT,
            artifact_id=contract_reference["replay_contract_id"],
            content_sha256=contract_reference["content_sha256"],
            locator=contract_reference["locator"],
        ),
    ]
    if eligibility_binding.get("status") == "present" and eligibility is not None:
        eligibility_id = eligibility_binding.get("replay_contract_id") or (
            "eligibility-" + eligibility_binding["eligibility_disposition"]
        )
        entries.append(
            _manifest_entry(
                artifact_class=MANIFEST_CLASS_ELIGIBILITY,
                artifact_id=eligibility_id,
                content_sha256=_sha256_canonical(eligibility),
            )
        )
    _ = (envelope, decision_trace, verification_result_reference, replay_contract)
    return _sort_manifest(entries)


def _manifest_entry(
    *,
    artifact_class: str,
    artifact_id: str,
    content_sha256: str,
    locator: str | None = None,
) -> dict[str, str]:
    entry = {
        "artifact_class": artifact_class,
        "artifact_id": artifact_id,
        "content_sha256": content_sha256,
        "canonical_status": CANONICAL_STATUS_NONCANONICAL,
        "admission_status": ADMISSION_STATUS_NOT_ADMITTED,
    }
    if locator is not None:
        entry["locator"] = locator
    return entry


def _sort_manifest(entries: list[dict[str, str]]) -> list[dict[str, str]]:
    rank = {name: index for index, name in enumerate(MANIFEST_CLASS_ORDER)}
    return sorted(
        entries,
        key=lambda item: (
            rank.get(item["artifact_class"], len(rank)),
            item["artifact_class"],
            item["artifact_id"],
        ),
    )


def _normalize_payload_manifest(value: Any) -> list[dict[str, str]]:
    if not isinstance(value, list) or not value:
        raise WeaverHandoffControlError("payload_manifest must be a non-empty list")
    normalized: list[dict[str, str]] = []
    seen_classes: set[str] = set()
    for index, item in enumerate(value):
        mapping = _require_mapping(item, f"payload_manifest[{index}]")
        extra = {str(key) for key in mapping.keys()} - (
            set(_MANIFEST_REQUIRED_KEYS) | _MANIFEST_OPTIONAL_KEYS
        )
        if extra:
            raise WeaverHandoffControlError(
                "unsupported payload_manifest field: " + ", ".join(sorted(extra))
            )
        missing = [key for key in _MANIFEST_REQUIRED_KEYS if key not in mapping]
        if missing:
            raise WeaverHandoffControlError(
                "missing payload_manifest field: " + ", ".join(missing)
            )
        artifact_class = _require_non_empty_string(
            mapping.get("artifact_class"), "artifact_class"
        )
        if artifact_class not in MANIFEST_CLASS_ORDER:
            raise WeaverHandoffControlError("unsupported payload_manifest artifact_class")
        if artifact_class in seen_classes:
            raise WeaverHandoffControlError("duplicate payload_manifest artifact_class")
        seen_classes.add(artifact_class)
        entry = {
            "artifact_class": artifact_class,
            "artifact_id": _require_non_empty_string(
                mapping.get("artifact_id"), "artifact_id"
            ),
            "content_sha256": _require_sha256_hex(
                mapping.get("content_sha256"), "payload_manifest.content_sha256"
            ),
            "canonical_status": CANONICAL_STATUS_NONCANONICAL,
            "admission_status": ADMISSION_STATUS_NOT_ADMITTED,
        }
        if mapping.get("canonical_status") != CANONICAL_STATUS_NONCANONICAL:
            raise WeaverHandoffControlError("invalid canonical_status")
        if mapping.get("admission_status") != ADMISSION_STATUS_NOT_ADMITTED:
            raise WeaverHandoffControlError("invalid admission_status")
        if "locator" in mapping:
            entry["locator"] = _require_non_empty_string(
                mapping.get("locator"), "payload_manifest.locator"
            )
            if any(char in entry["locator"] for char in ("\\", "/", "\n", "\r", "\0")):
                raise WeaverHandoffControlError("payload_manifest locator is unsafe")
            if ".." in entry["locator"]:
                raise WeaverHandoffControlError("path traversal locator is not authorized")
        normalized.append(entry)
    required_classes = {
        MANIFEST_CLASS_ENVELOPE,
        MANIFEST_CLASS_DECISION_TRACE,
        MANIFEST_CLASS_VERIFICATION_RESULT,
        MANIFEST_CLASS_REPLAY_CONTRACT,
    }
    missing_classes = required_classes - seen_classes
    if missing_classes:
        raise WeaverHandoffControlError(
            "missing payload_manifest artifact: "
            + ", ".join(sorted(missing_classes))
        )
    sorted_entries = _sort_manifest(normalized)
    if [item["artifact_class"] for item in sorted_entries] != [
        item["artifact_class"] for item in normalized
    ]:
        raise WeaverHandoffControlError("payload_manifest order is not deterministic")
    return sorted_entries


def _derive_readiness(identity_payload: Mapping[str, Any]) -> dict[str, Any]:
    reasons: list[str] = []
    envelope = identity_payload["pre_handoff_envelope"]
    eligibility = identity_payload["replay_eligibility"]
    if envelope["envelope_disposition"] == IG06_DISPOSITION_REFUSED:
        reasons.append("pre-handoff envelope was refused")
    if eligibility["status"] == "missing" or eligibility[
        "eligibility_disposition"
    ] == ELIGIBILITY_MISSING:
        reasons.append("replay eligibility is missing")
    elif eligibility["eligibility_disposition"] == ELIGIBILITY_UNRESOLVED:
        reasons.append("replay eligibility is unresolved")
    elif eligibility["eligibility_disposition"] == ELIGIBILITY_NOT_ELIGIBLE:
        reasons.append("replay is not eligible by contract")
    if envelope["envelope_disposition"] == IG06_DISPOSITION_REFUSED or eligibility[
        "eligibility_disposition"
    ] == ELIGIBILITY_NOT_ELIGIBLE:
        disposition = READINESS_REJECT
    elif (
        eligibility["status"] == "missing"
        or eligibility["eligibility_disposition"] in {
            ELIGIBILITY_MISSING,
            ELIGIBILITY_UNRESOLVED,
        }
    ):
        disposition = READINESS_HOLD
    elif (
        envelope["envelope_disposition"] == IG06_DISPOSITION_ASSEMBLED
        and eligibility["eligibility_disposition"] == ELIGIBILITY_ELIGIBLE
        and identity_payload["target_system"] == TARGET_WEAVER_FORGE
        and identity_payload["requested_operation"]
        == OPERATION_INDEPENDENT_REVIEW_OF_VECTOR_PREHANDOFF_PACKAGE
    ):
        disposition = READINESS_READY
        reasons = []
    else:
        disposition = READINESS_REJECT
        reasons.append("handoff request is incomplete or unsafe")
    stop = (
        STOP_HUMAN_AUTHORIZATION_REQUIRED
        if disposition == READINESS_READY
        else disposition
    )
    return {
        "disposition": disposition,
        "reasons": reasons,
        "stop": stop,
        "human_handoff_authorization_required": True,
        "human_handoff_authorized": False,
        "weaver_invocation_authorized": False,
        "execution_authorized": False,
        "evidence_admitted": False,
        "truth_verified": False,
        "replay_execution_authorized": False,
        "stage6_entered": False,
    }


def _normalize_readiness(value: Any) -> dict[str, Any]:
    mapping = _require_mapping(value, "readiness")
    disposition = _require_non_empty_string(
        mapping.get("disposition"), "readiness.disposition"
    )
    if disposition not in {READINESS_READY, READINESS_HOLD, READINESS_REJECT}:
        raise WeaverHandoffControlError("unsupported readiness disposition")
    for key in _AUTHORITY_FALSE_KEYS:
        if mapping.get(key) is not False:
            raise WeaverHandoffControlError(f"invalid readiness.{key}")
    if mapping.get(_AUTHORITY_TRUE_KEY) is not True:
        raise WeaverHandoffControlError(f"invalid readiness.{_AUTHORITY_TRUE_KEY}")
    return {"disposition": disposition}


def _normalize_authority(value: Any) -> dict[str, bool]:
    mapping = _require_mapping(value, "authority")
    extra = {str(key) for key in mapping.keys()} - set(AUTHORITY)
    if extra:
        raise WeaverHandoffControlError(
            "unsupported authority field: " + ", ".join(sorted(extra))
        )
    missing = [key for key in AUTHORITY if key not in mapping]
    if missing:
        raise WeaverHandoffControlError("missing authority field: " + ", ".join(missing))
    for key in _AUTHORITY_FALSE_KEYS:
        if mapping.get(key) is not False:
            raise WeaverHandoffControlError(f"invalid {key}")
    if mapping.get(_AUTHORITY_TRUE_KEY) is not True:
        raise WeaverHandoffControlError(f"invalid {_AUTHORITY_TRUE_KEY}")
    return dict(AUTHORITY)


def _require_target_system(value: Any) -> str:
    target = _require_non_empty_string(value, "target_system")
    if target != TARGET_WEAVER_FORGE:
        raise WeaverHandoffControlError("target must be WEAVER_FORGE")
    return target


def _require_requested_operation(value: Any) -> str:
    operation = _require_non_empty_string(value, "requested_operation")
    if operation not in SUPPORTED_OPERATIONS:
        raise WeaverHandoffControlError("unsupported operation")
    return operation


def _decision_trace_id(trace: Mapping[str, Any]) -> str:
    identity = trace.get("identity")
    if not isinstance(identity, Mapping):
        raise WeaverHandoffControlError("decision_trace.identity must be a mapping")
    return _require_non_empty_string(
        identity.get("decision_trace_id"), "decision_trace_id"
    )


def _request_id_from_payload(payload: Mapping[str, Any]) -> str:
    digest = _sha256_canonical({key: payload[key] for key in _IDENTITY_KEYS})
    return REQUEST_ID_PREFIX + digest[:REQUEST_ID_DIGEST_LEN]


def _locator_from_request_id(request_id: str) -> str:
    return f"{LOCATOR_SCHEME}:{request_id}"


def _filename_for_request_id(request_id: str) -> str:
    return f"{request_id}.json"


def _parse_locator(locator: Any) -> str:
    if not isinstance(locator, str) or locator == "":
        raise WeaverHandoffControlError("locator must be a non-empty string")
    if ".." in locator:
        raise WeaverHandoffControlError("path traversal locator is not authorized")
    if any(char in locator for char in ("\\", "/", "\n", "\r", "\0")):
        raise WeaverHandoffControlError("locator contains unsupported characters")
    prefix = LOCATOR_SCHEME + ":"
    if not locator.startswith(prefix):
        raise WeaverHandoffControlError("malformed locator")
    return _require_request_id(locator[len(prefix) :])


def _require_request_id(value: Any) -> str:
    if not isinstance(value, str) or not value.startswith(REQUEST_ID_PREFIX):
        raise WeaverHandoffControlError("invalid request_id")
    digest = value[len(REQUEST_ID_PREFIX) :]
    if len(digest) != REQUEST_ID_DIGEST_LEN or any(
        char not in HEX_DIGITS for char in digest
    ):
        raise WeaverHandoffControlError("invalid request_id")
    if any(char in value for char in ("\\", "/", "..", "\n", "\r", "\0")):
        raise WeaverHandoffControlError("invalid request_id")
    return value


def _require_locator(value: Any) -> str:
    request_id = _parse_locator(value)
    return _locator_from_request_id(request_id)


def _require_core02_record_id(value: Any) -> str:
    if not isinstance(value, str) or not value.startswith(CORE02_RECORD_ID_PREFIX):
        raise WeaverHandoffControlError("invalid verification result record_id")
    digest = value[len(CORE02_RECORD_ID_PREFIX) :]
    if len(digest) != ID_DIGEST_LEN or any(char not in HEX_DIGITS for char in digest):
        raise WeaverHandoffControlError("invalid verification result record_id")
    return value


def _require_core02_locator(value: Any) -> str:
    if not isinstance(value, str) or value == "":
        raise WeaverHandoffControlError("malformed verification locator")
    if any(char in value for char in ("\\", "/", "\n", "\r", "\0")):
        raise WeaverHandoffControlError("malformed verification locator")
    if ".." in value:
        raise WeaverHandoffControlError("path traversal locator is not authorized")
    prefix = CORE02_LOCATOR_SCHEME + ":"
    if not value.startswith(prefix):
        raise WeaverHandoffControlError("malformed verification locator")
    record_id = _require_core02_record_id(value[len(prefix) :])
    return f"{CORE02_LOCATOR_SCHEME}:{record_id}"


def _require_core03_contract_id(value: Any) -> str:
    if not isinstance(value, str) or not value.startswith(CORE03_CONTRACT_ID_PREFIX):
        raise WeaverHandoffControlError("invalid replay_contract_id")
    digest = value[len(CORE03_CONTRACT_ID_PREFIX) :]
    if len(digest) != ID_DIGEST_LEN or any(char not in HEX_DIGITS for char in digest):
        raise WeaverHandoffControlError("invalid replay_contract_id")
    return value


def _require_core03_locator(value: Any) -> str:
    if not isinstance(value, str) or value == "":
        raise WeaverHandoffControlError("malformed replay contract locator")
    if any(char in value for char in ("\\", "/", "\n", "\r", "\0")):
        raise WeaverHandoffControlError("malformed replay contract locator")
    if ".." in value:
        raise WeaverHandoffControlError("path traversal locator is not authorized")
    prefix = CORE03_LOCATOR_SCHEME + ":"
    if not value.startswith(prefix):
        raise WeaverHandoffControlError("malformed replay contract locator")
    contract_id = _require_core03_contract_id(value[len(prefix) :])
    return f"{CORE03_LOCATOR_SCHEME}:{contract_id}"


def _require_sha256_hex(value: Any, label: str) -> str:
    if (
        not isinstance(value, str)
        or len(value) != SHA256_HEX_LEN
        or any(char not in HEX_DIGITS for char in value)
    ):
        raise WeaverHandoffControlError(f"invalid {label}")
    return value


def _validate_handoff_root(handoff_root: Any) -> Path:
    if handoff_root is None:
        raise WeaverHandoffControlError(
            "handoff_root must be an explicit local directory"
        )
    if not isinstance(handoff_root, (str, os.PathLike, Path)):
        raise WeaverHandoffControlError("handoff_root must be a path-like directory")
    if isinstance(handoff_root, str) and not handoff_root.strip():
        raise WeaverHandoffControlError("handoff_root must not be empty")
    path = Path(handoff_root)
    if path.parts == () or path == Path("."):
        raise WeaverHandoffControlError(
            "handoff_root must be an explicit directory, not cwd discovery"
        )
    if ".." in path.parts:
        raise WeaverHandoffControlError(
            "handoff_root must not contain path traversal components"
        )
    try:
        is_file = path.is_file()
    except OSError as exc:
        raise WeaverHandoffControlError(
            "handoff_root could not be examined as a directory"
        ) from exc
    if is_file:
        raise WeaverHandoffControlError("handoff_root must be a directory, not a file")
    return path


def _canonical_json_bytes(value: Any) -> bytes:
    blob = json.dumps(
        value,
        ensure_ascii=True,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    )
    return (blob + _JSON_NEWLINE).encode("utf-8")


def _sha256_canonical(value: Any) -> str:
    return hashlib.sha256(_canonical_json_bytes(value)).hexdigest()


def _dump(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def _write_result(
    *,
    disposition: str,
    dry_run: bool,
    request_id: str,
    locator: str,
    filename: str,
    target_path: str,
    content_sha256: str,
    bytes_length: int,
    readiness_disposition: str,
) -> dict[str, Any]:
    return {
        "disposition": disposition,
        "dry_run": dry_run,
        "request_id": request_id,
        "locator": locator,
        "filename": filename,
        "target_path": target_path,
        "content_sha256": content_sha256,
        "bytes_length": bytes_length,
        "readiness_disposition": readiness_disposition,
        "human_handoff_authorization_required": True,
        "human_handoff_authorized": False,
        "weaver_invocation_authorized": False,
        "execution_authorized": False,
        "evidence_admitted": False,
        "truth_verified": False,
        "replay_execution_authorized": False,
        "stage6_entered": False,
    }


def _existing_dest_disposition(dest: Path, payload: bytes) -> str | None:
    if not dest.exists():
        return None
    if dest.is_dir():
        raise WeaverHandoffControlError("target filename already exists as a directory")
    existing = dest.read_bytes()
    if existing == payload:
        return DISPOSITION_ALREADY_PRESENT
    return DISPOSITION_OUTPUT_COLLISION


def _write_temp_payload(temp_path: Path, payload: bytes) -> None:
    _unlink_quietly(temp_path)
    with open(temp_path, "wb") as handle:
        handle.write(payload)
        handle.flush()
        os.fsync(handle.fileno())


def _publish_exclusive(temp_path: Path, dest_path: Path) -> None:
    if dest_path.exists():
        raise FileExistsError(os.fspath(dest_path))
    try:
        os.link(os.fspath(temp_path), os.fspath(dest_path))
    except FileExistsError:
        raise
    except OSError as exc:
        if getattr(exc, "errno", None) == errno.EEXIST:
            raise FileExistsError(os.fspath(dest_path)) from exc
        _rename_absent(temp_path, dest_path)
        return
    _unlink_quietly(temp_path)


def _rename_absent(temp_path: Path, dest_path: Path) -> None:
    if dest_path.exists():
        raise FileExistsError(os.fspath(dest_path))
    if os.name == "nt":
        os.rename(temp_path, dest_path)
        return
    flags = os.O_CREAT | os.O_EXCL | os.O_RDONLY
    fd = os.open(os.fspath(dest_path), flags)
    os.close(fd)
    os.replace(os.fspath(temp_path), os.fspath(dest_path))


def _unlink_quietly(path: Path) -> None:
    try:
        path.unlink()
    except FileNotFoundError:
        return
    except OSError:
        return


def _reject_true_authority_inflation(extra: Mapping[str, Any]) -> None:
    found: list[str] = []
    _collect_true_authority_flags(extra, found)
    if found:
        raise WeaverHandoffControlError(
            "authority inflation is not authorized: " + ", ".join(sorted(set(found)))
        )


def _collect_true_authority_flags(value: Any, found: list[str]) -> None:
    if isinstance(value, Mapping):
        for key, nested in value.items():
            name = str(key)
            if name in _AUTHORITY_INFLATION_KEYS and nested is True:
                found.append(name)
            if name == _AUTHORITY_TRUE_KEY and nested is False:
                found.append(name)
            _collect_true_authority_flags(nested, found)
    elif isinstance(value, list):
        for nested in value:
            _collect_true_authority_flags(nested, found)


def _require_mapping(value: Any, label: str) -> Mapping[str, Any]:
    if value is None:
        raise WeaverHandoffControlError(f"missing {label}")
    if not isinstance(value, Mapping):
        raise WeaverHandoffControlError(f"{label} must be a mapping")
    return value


def _require_const(document: Mapping[str, Any], key: str, expected: Any) -> None:
    actual = document.get(key)
    if expected is True or expected is False:
        if actual is not expected:
            raise WeaverHandoffControlError(f"invalid {key}")
        return
    if actual != expected:
        raise WeaverHandoffControlError(f"invalid {key}")


def _require_string_list(value: Any, label: str) -> list[str]:
    if not isinstance(value, list):
        raise WeaverHandoffControlError(f"{label} must be a list")
    result: list[str] = []
    for index, item in enumerate(value):
        if not isinstance(item, str) or item == "":
            raise WeaverHandoffControlError(
                f"{label}[{index}] must be a non-empty string"
            )
        result.append(item)
    return result


def _require_non_empty_string(value: Any, label: str) -> str:
    if not isinstance(value, str) or value == "":
        raise WeaverHandoffControlError(f"{label} must be a non-empty string")
    if any(char in value for char in ("\n", "\r", "\0")):
        raise WeaverHandoffControlError(f"{label} contains unsupported characters")
    return value


def _optional_string(value: Any) -> str:
    if not _is_non_empty_string(value):
        return ""
    return value


def _is_non_empty_string(value: Any) -> bool:
    return isinstance(value, str) and value != ""


def _json_copy(value: Any) -> Any:
    if isinstance(value, Mapping):
        return {str(key): _json_copy(nested) for key, nested in value.items()}
    if isinstance(value, list):
        return [_json_copy(nested) for nested in value]
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value
    raise WeaverHandoffControlError("value is not JSON-serializable")
