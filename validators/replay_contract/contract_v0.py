"""VECTOR Replay Contract v0.

Deterministic, bounded explicit contract that identifies what a future
Decision Trace reconstruction/replay would mean and what must match.

This is not replay execution, not replay authorization, not evidence
admission, not truth verification, not Weaver invocation, and not Stage 6.

Replay Contract v0 defines what a replay would mean and what must match;
it does not authorize or execute that replay.
"""

from __future__ import annotations

import errno
import hashlib
import json
import os
from pathlib import Path
from typing import Any, Mapping, Union

SCHEMA_ID = "vector-replay-contract-v0"
SCHEMA_VERSION = "0"
ARTIFACT_CLASS = "vector_replay_contract"

REPLAY_SCOPE_RECONSTRUCT_DECISION_TRACE_AND_STRUCTURAL_VERIFICATION = (
    "RECONSTRUCT_DECISION_TRACE_AND_STRUCTURAL_VERIFICATION"
)
REPLAY_SCOPE_RECONSTRUCT_DECISION_TRACE_ONLY = "RECONSTRUCT_DECISION_TRACE_ONLY"
SUPPORTED_REPLAY_SCOPES = frozenset(
    {
        REPLAY_SCOPE_RECONSTRUCT_DECISION_TRACE_AND_STRUCTURAL_VERIFICATION,
        REPLAY_SCOPE_RECONSTRUCT_DECISION_TRACE_ONLY,
    }
)

LOCATOR_SCHEME = "vector-replay-contract-local-v0"
CONTRACT_ID_PREFIX = "vrc-v0-"
CONTRACT_ID_DIGEST_LEN = 32
HEX_DIGITS = frozenset("0123456789abcdef")
SHA256_HEX_LEN = 64
COMMIT_HEX_LEN = 40

DISPOSITION_DRY_RUN_READY = "DRY_RUN_READY"
DISPOSITION_WRITTEN = "REPLAY_CONTRACT_WRITTEN"
DISPOSITION_ALREADY_PRESENT = "ALREADY_PRESENT"
DISPOSITION_OUTPUT_COLLISION = "OUTPUT_COLLISION"

IG05_A_DISPOSITION_PASSED = "STRUCTURAL_CHECK_PASSED"
CORE02_SCHEMA_ID = "vector-verification-result-record-v0"
CORE02_LOCATOR_SCHEME = "vector-verification-result-local-v0"
CORE02_RECORD_ID_PREFIX = "vvr-v0-"
CONTENT_ADDRESS_ALGORITHM = "sha256"
IG05_C_CONTRACT_VERSION = "0"
IG05_C_INPUT_BINDING_MODE = "explicit_pinned_references"
IG05_C_PROCESS_IMPLEMENTATION_ID = "vector-decision-process-v0"
IG05_C_PROCESS_IMPLEMENTATION_ROLE = "decision_process_implementation"
IG05_C_AVAILABILITY_DECLARATION = "explicitly_named"
DECISION_PROCESS_CRITERIA_VERSION = "vector-decision-process-v0"

REPLAY_PROCEDURE_IDS = {
    REPLAY_SCOPE_RECONSTRUCT_DECISION_TRACE_AND_STRUCTURAL_VERIFICATION: (
        "vector-replay-procedure-reconstruct-dt-and-structural-verification-v0"
    ),
    REPLAY_SCOPE_RECONSTRUCT_DECISION_TRACE_ONLY: (
        "vector-replay-procedure-reconstruct-dt-v0"
    ),
}
REPLAY_PROCEDURE_VERSION = "0"

COMPARISON_REQUIREMENTS = (
    "decision_process_disposition_equality",
    "decision_trace_semantic_identity_equality",
    "decision_trace_content_hash_equality",
    "structural_verification_high_level_result_equality",
    "structural_verification_subcheck_equality",
    "authority_nonclaim_invariant_equality",
    "persisted_verification_result_semantic_identity_equality",
)
COMPARISON_EXCLUSIONS = (
    "wall_clock_timestamp",
    "machine_path",
    "hostname",
    "nondeterministic_metadata",
)
PIN_KEYS = (
    "ai_lab_commit",
    "chronicle_commit",
    "chronicle_signal_locator",
    "decision_trace_schema_id",
    "decision_trace_schema_version",
    "decision_process_schema_id",
    "decision_process_schema_version",
    "verification_result_record_schema_id",
    "verification_result_record_schema_version",
)
ELIGIBILITY_PREREQUISITE_KEYS = (
    "human_selected_chronicle_input_reference",
    "core01_decision_process_result",
    "valid_decision_trace",
    "ig05_a_structural_verification_successful",
    "core02_verification_result_reference",
    "repository_software_pins_present",
    "supported_replay_scope",
    "comparison_contract_present",
    "authority_flags_safe",
)
_INPUT_REFERENCE_SLOTS = (
    "admitted_inputs",
    "observation_references",
    "interpretation_references",
    "prior_context_references",
)
AUTHORITY = {
    "replay_execution_authorized": False,
    "execution_authorized": False,
    "evidence_admitted": False,
    "truth_verified": False,
    "weaver_invocation_authorized": False,
    "stage6_entered": False,
    "human_replay_authorization_required": True,
}
LIMITATIONS = (
    "contract and eligibility only",
    "no replay executor",
    "no automatic replay authorization",
    "human authorization required",
    "local-only contract persistence",
    "no external refetch",
    "no Weaver",
    "no Stage 6",
)
NON_CLAIMS = {
    "replay_contract_is_not_replay_execution": True,
    "replay_eligibility_is_not_replay_authorization": True,
    "replay_authorization_is_not_execution_authorization": True,
    "deterministic_reconstruction_is_not_replay": True,
    "does_not_admit_evidence": True,
    "does_not_verify_truth": True,
    "does_not_invoke_weaver": True,
    "does_not_enter_stage6": True,
    "does_not_refetch_network": True,
    "does_not_mutate_chronicle": True,
}
IG05_C_NON_CLAIMS = {
    "replay_not_executed": True,
    "process_implementation_availability_not_checked": True,
    "external_dependency_availability_not_checked": True,
    "outcome_not_reproduced": True,
    "truth_not_verified": True,
    "execution_not_authorized": True,
    "human_replay_authorization_required": True,
}

_CONTRACT_REQUIRED_KEYS = (
    "schema_id",
    "schema_version",
    "artifact_class",
    "replay_contract_id",
    "locator",
    "decision_trace_id",
    "decision_trace_content_sha256",
    "verification_result_reference",
    "repository_pins",
    "replay_scope",
    "comparison_contract",
    "eligibility_prerequisites",
    "authority",
    "limitations",
    "non_claims",
)
_CONTRACT_ALLOWED_KEYS = frozenset(_CONTRACT_REQUIRED_KEYS)
_VERIFICATION_REFERENCE_KEYS = (
    "record_id",
    "locator",
    "content_address",
    "content_address_algorithm",
    "structural_disposition",
)
_AUTHORITY_TRUE_KEY = "human_replay_authorization_required"
_AUTHORITY_FALSE_KEYS = (
    "replay_execution_authorized",
    "execution_authorized",
    "evidence_admitted",
    "truth_verified",
    "weaver_invocation_authorized",
    "stage6_entered",
)
_AUTHORITY_INFLATION_KEYS = frozenset(
    {
        *_AUTHORITY_FALSE_KEYS,
        "replay_authorized",
        "weaver_authorized",
        "stage_6_entered",
        "execute",
        "approved",
        "admitted",
        "replay",
        "weaver_invocation",
        "truth_verified",
    }
)
_JSON_NEWLINE = "\n"

PathLike = Union[str, os.PathLike[str], Path]


class ReplayContractError(ValueError):
    """Fail-closed rejection of an unusable Replay Contract v0 request."""


def build_replay_contract_v0(
    *,
    decision_trace: Any,
    verification_result_reference: Any,
    repository_pins: Any,
    replay_scope: Any,
    comparison_contract: Any,
    **extra: Any,
) -> dict[str, Any]:
    """Return one bounded Replay Contract v0.

    Does not mutate caller-supplied inputs. Does not invent wall-clock time,
    UUIDs, machine identity, or absolute paths. Does not authorize or
    execute replay.
    """
    _reject_true_authority_inflation(extra)
    if extra:
        raise ReplayContractError(
            "unsupported field: " + ", ".join(sorted(str(key) for key in extra))
        )
    trace_copy = _json_copy(_require_mapping(decision_trace, "decision_trace"))
    decision_trace_id = _decision_trace_id(trace_copy)
    trace_digest = _sha256_canonical(trace_copy)
    verification_reference = _normalize_verification_result_reference(
        verification_result_reference
    )
    pins = _normalize_repository_pins(repository_pins)
    scope = _require_replay_scope(replay_scope)
    comparison = _normalize_comparison_contract(comparison_contract)
    eligibility = _derive_eligibility_prerequisites(
        trace_copy,
        verification_reference,
        pins,
        scope,
        comparison,
    )
    identity_payload = {
        "schema_id": SCHEMA_ID,
        "schema_version": SCHEMA_VERSION,
        "artifact_class": ARTIFACT_CLASS,
        "decision_trace_id": decision_trace_id,
        "decision_trace_content_sha256": trace_digest,
        "verification_result_reference": verification_reference,
        "repository_pins": pins,
        "replay_scope": scope,
        "comparison_contract": comparison,
        "eligibility_prerequisites": eligibility,
        "authority": dict(AUTHORITY),
        "limitations": list(LIMITATIONS),
        "non_claims": dict(NON_CLAIMS),
    }
    contract_id = _contract_id_from_payload(identity_payload)
    contract = {
        **identity_payload,
        "replay_contract_id": contract_id,
        "locator": _locator_from_contract_id(contract_id),
    }
    return validate_replay_contract_v0(contract)


def validate_replay_contract_v0(contract: Mapping[str, Any]) -> dict[str, Any]:
    """Validate one in-memory Replay Contract v0. Fail closed.

    Returns a new mapping containing only schema-authorized keys.
    Authority flags remain frozen. Contract ID and locator must match
    the deterministic derivation from semantic content.
    """
    if not isinstance(contract, Mapping):
        raise ReplayContractError("replay contract must be a mapping")
    extra = {str(key) for key in contract.keys()} - _CONTRACT_ALLOWED_KEYS
    if extra:
        raise ReplayContractError("unsupported field: " + ", ".join(sorted(extra)))
    missing = [key for key in _CONTRACT_REQUIRED_KEYS if key not in contract]
    if missing:
        raise ReplayContractError("missing field: " + ", ".join(missing))

    _require_const(contract, "schema_id", SCHEMA_ID)
    _require_const(contract, "schema_version", SCHEMA_VERSION)
    _require_const(contract, "artifact_class", ARTIFACT_CLASS)

    authority = _normalize_authority(contract.get("authority"))
    decision_trace_id = _require_non_empty_string(
        contract.get("decision_trace_id"), "decision_trace_id"
    )
    trace_digest = _require_sha256_hex(
        contract.get("decision_trace_content_sha256"),
        "decision_trace_content_sha256",
    )
    verification_reference = _normalize_verification_result_reference(
        contract.get("verification_result_reference")
    )
    pins = _normalize_repository_pins(contract.get("repository_pins"))
    scope = _require_replay_scope(contract.get("replay_scope"))
    comparison = _normalize_comparison_contract(contract.get("comparison_contract"))
    eligibility = _normalize_eligibility_prerequisites(
        contract.get("eligibility_prerequisites")
    )
    limitations = _require_string_list(contract.get("limitations"), "limitations")
    if limitations != list(LIMITATIONS):
        raise ReplayContractError("invalid limitations")
    non_claims = contract.get("non_claims")
    if not isinstance(non_claims, Mapping) or dict(non_claims) != dict(NON_CLAIMS):
        raise ReplayContractError("invalid non_claims")

    contract_id = _require_contract_id(contract.get("replay_contract_id"))
    locator = _require_locator(contract.get("locator"))
    expected_locator = _locator_from_contract_id(contract_id)
    if locator != expected_locator:
        raise ReplayContractError("locator does not match replay_contract_id")

    identity_payload = {
        "schema_id": SCHEMA_ID,
        "schema_version": SCHEMA_VERSION,
        "artifact_class": ARTIFACT_CLASS,
        "decision_trace_id": decision_trace_id,
        "decision_trace_content_sha256": trace_digest,
        "verification_result_reference": verification_reference,
        "repository_pins": pins,
        "replay_scope": scope,
        "comparison_contract": comparison,
        "eligibility_prerequisites": eligibility,
        "authority": authority,
        "limitations": list(LIMITATIONS),
        "non_claims": dict(NON_CLAIMS),
    }
    expected_contract_id = _contract_id_from_payload(identity_payload)
    if contract_id != expected_contract_id:
        raise ReplayContractError(
            "replay_contract_id does not match semantic content identity"
        )
    return {
        **identity_payload,
        "replay_contract_id": contract_id,
        "locator": expected_locator,
    }


def build_ig05_c_compatible_replay_contract(
    contract: Mapping[str, Any],
    *,
    decision_trace: Mapping[str, Any],
) -> dict[str, Any]:
    """Shape an existing IG-05-C replay-contract mapping from Core-03.

    Does not call IG-05-C. Does not mutate the Core-03 contract or the
    Decision Trace. Omits Core-03 authority key names so the existing
    IG-05-C forbidden-claim and execution-permission checks remain
    unchanged.
    """
    validated = validate_replay_contract_v0(contract)
    trace_copy = _json_copy(_require_mapping(decision_trace, "decision_trace"))
    trace_id = _decision_trace_id(trace_copy)
    if trace_id != validated["decision_trace_id"]:
        raise ReplayContractError(
            "decision_trace_id does not match identity.decision_trace_id"
        )
    process_version = _trace_criteria_value(trace_copy, "decision_process_version")
    rule_set_version = _trace_criteria_value(trace_copy, "rule_set_version")
    if not _is_non_empty_string(process_version):
        raise ReplayContractError("decision_trace criteria.decision_process_version is missing")
    if not _is_non_empty_string(rule_set_version):
        raise ReplayContractError("decision_trace criteria.rule_set_version is missing")
    return {
        "contract_id": validated["replay_contract_id"],
        "contract_version": IG05_C_CONTRACT_VERSION,
        "decision_trace_id": validated["decision_trace_id"],
        "decision_process_version": process_version,
        "rule_set_version": rule_set_version,
        "replay_procedure_id": REPLAY_PROCEDURE_IDS[validated["replay_scope"]],
        "replay_procedure_version": REPLAY_PROCEDURE_VERSION,
        "input_binding_mode": IG05_C_INPUT_BINDING_MODE,
        "expected_comparison_scope": ",".join(
            validated["comparison_contract"]["requirements"]
        ),
        "required_input_references": _collect_input_reference_ids(trace_copy),
        "required_evidence_references": _collect_evidence_reference_ids(trace_copy),
        "external_dependencies": [
            {
                "dependency_id": IG05_C_PROCESS_IMPLEMENTATION_ID,
                "dependency_role": IG05_C_PROCESS_IMPLEMENTATION_ROLE,
                "availability_declaration": IG05_C_AVAILABILITY_DECLARATION,
            }
        ],
        "non_claims": dict(IG05_C_NON_CLAIMS),
    }


def write_replay_contract_v0(
    contract: Mapping[str, Any],
    *,
    contract_root: PathLike,
    dry_run: bool = True,
) -> dict[str, Any]:
    """Persist one validated contract under an explicit local root.

    Default dry_run=True performs no directory or file creation.
    Byte-identical existing contracts return ALREADY_PRESENT. Different
    existing bytes return OUTPUT_COLLISION and are not overwritten.
    """
    validated = validate_replay_contract_v0(contract)
    root = _validate_contract_root(contract_root)
    filename = _filename_for_contract_id(validated["replay_contract_id"])
    payload = _canonical_json_bytes(validated)
    digest = hashlib.sha256(payload).hexdigest()
    dest = root / filename
    result_kwargs = {
        "replay_contract_id": validated["replay_contract_id"],
        "locator": validated["locator"],
        "filename": filename,
        "target_path": str(dest),
        "content_sha256": digest,
        "bytes_length": len(payload),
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


def resolve_replay_contract_v0(
    locator: Any,
    *,
    contract_root: PathLike,
) -> dict[str, Any]:
    """Resolve one local locator to a validated contract under contract_root.

    Rejects malformed locators, path traversal, missing files, corrupted
    JSON, schema-invalid contracts, and locator/contract mismatch.
    """
    contract_id = _parse_locator(locator)
    root = _validate_contract_root(contract_root)
    filename = _filename_for_contract_id(contract_id)
    dest = (root / filename).resolve()
    try:
        dest.relative_to(root.resolve())
    except ValueError as exc:
        raise ReplayContractError(
            "locator resolution escaped contract_root"
        ) from exc
    if not dest.is_file():
        raise ReplayContractError("replay contract not found")
    try:
        raw = dest.read_text(encoding="utf-8")
        parsed = json.loads(raw)
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ReplayContractError(
            "stored replay contract is not valid JSON"
        ) from exc
    if not isinstance(parsed, Mapping):
        raise ReplayContractError("stored replay contract must be a JSON object")
    validated = validate_replay_contract_v0(parsed)
    if validated["replay_contract_id"] != contract_id:
        raise ReplayContractError("locator/replay_contract_id mismatch")
    if validated["locator"] != locator:
        raise ReplayContractError("locator/contract mismatch")
    stored_digest = hashlib.sha256(dest.read_bytes()).hexdigest()
    expected_digest = hashlib.sha256(_canonical_json_bytes(validated)).hexdigest()
    if stored_digest != expected_digest:
        raise ReplayContractError("stored replay contract content identity mismatch")
    return validated


def _normalize_verification_result_reference(value: Any) -> dict[str, str]:
    mapping = _require_mapping(value, "verification_result_reference")
    if mapping.get("schema_id") == CORE02_SCHEMA_ID:
        record_id = _require_core02_record_id(mapping.get("record_id"))
        locator = _require_core02_locator(mapping.get("locator"))
        if locator != f"{CORE02_LOCATOR_SCHEME}:{record_id}":
            raise ReplayContractError(
                "verification result locator does not match record_id"
            )
        verification_result = mapping.get("verification_result")
        if not isinstance(verification_result, Mapping):
            raise ReplayContractError(
                "verification_result_reference.verification_result must be a mapping"
            )
        disposition = verification_result.get("structural_disposition")
        if disposition != IG05_A_DISPOSITION_PASSED:
            raise ReplayContractError(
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
        raise ReplayContractError(
            "unsupported verification_result_reference field: "
            + ", ".join(sorted(extra))
        )
    missing = [key for key in _VERIFICATION_REFERENCE_KEYS if key not in mapping]
    if missing:
        raise ReplayContractError(
            "missing verification_result_reference field: " + ", ".join(missing)
        )
    record_id = _require_core02_record_id(
        mapping.get("record_id") or mapping.get("reference_id")
    )
    locator = _require_core02_locator(mapping.get("locator"))
    if locator != f"{CORE02_LOCATOR_SCHEME}:{record_id}":
        raise ReplayContractError(
            "verification result locator does not match record_id"
        )
    content_address = _require_sha256_hex(
        mapping.get("content_address"), "content_address"
    )
    algorithm = _require_non_empty_string(
        mapping.get("content_address_algorithm"), "content_address_algorithm"
    )
    if algorithm != CONTENT_ADDRESS_ALGORITHM:
        raise ReplayContractError("unsupported content_address_algorithm")
    disposition = mapping.get("structural_disposition")
    if disposition != IG05_A_DISPOSITION_PASSED:
        raise ReplayContractError(
            "IG-05-A structural verification was not successful"
        )
    return {
        "record_id": record_id,
        "locator": locator,
        "content_address": content_address,
        "content_address_algorithm": CONTENT_ADDRESS_ALGORITHM,
        "structural_disposition": IG05_A_DISPOSITION_PASSED,
    }


def _normalize_repository_pins(value: Any) -> dict[str, str]:
    mapping = _require_mapping(value, "repository_pins")
    extra = {str(key) for key in mapping.keys()} - set(PIN_KEYS)
    if extra:
        raise ReplayContractError(
            "unsupported repository_pins field: " + ", ".join(sorted(extra))
        )
    missing = [key for key in PIN_KEYS if key not in mapping]
    if missing:
        raise ReplayContractError("missing pins: " + ", ".join(missing))
    pins: dict[str, str] = {}
    for key in PIN_KEYS:
        item = _require_non_empty_string(mapping.get(key), f"repository_pins.{key}")
        _reject_machine_specific_identity(item, f"repository_pins.{key}")
        pins[key] = item
    pins["ai_lab_commit"] = _require_commit_hex(
        pins["ai_lab_commit"], "repository_pins.ai_lab_commit"
    )
    pins["chronicle_commit"] = _require_commit_hex(
        pins["chronicle_commit"], "repository_pins.chronicle_commit"
    )
    _require_chronicle_signal_locator(pins["chronicle_signal_locator"])
    return pins


def _normalize_comparison_contract(value: Any) -> dict[str, list[str]]:
    if value is None:
        raise ReplayContractError("missing comparison contract")
    mapping = _require_mapping(value, "comparison_contract")
    extra = {str(key) for key in mapping.keys()} - {
        "requirements",
        "excluded_from_comparison",
    }
    if extra:
        raise ReplayContractError(
            "unsupported comparison_contract field: " + ", ".join(sorted(extra))
        )
    if "requirements" not in mapping:
        raise ReplayContractError("missing comparison contract")
    requirements = _require_string_list(mapping.get("requirements"), "requirements")
    canonical_requirements = sorted(set(requirements))
    expected = sorted(COMPARISON_REQUIREMENTS)
    if canonical_requirements != expected:
        raise ReplayContractError("unsupported comparison contract requirements")
    exclusions = mapping.get("excluded_from_comparison", list(COMPARISON_EXCLUSIONS))
    exclusion_list = _require_string_list(exclusions, "excluded_from_comparison")
    if sorted(set(exclusion_list)) != sorted(COMPARISON_EXCLUSIONS):
        raise ReplayContractError("unsupported comparison contract exclusions")
    return {
        "requirements": list(COMPARISON_REQUIREMENTS),
        "excluded_from_comparison": list(COMPARISON_EXCLUSIONS),
    }


def _normalize_authority(value: Any) -> dict[str, bool]:
    mapping = _require_mapping(value, "authority")
    extra = {str(key) for key in mapping.keys()} - set(AUTHORITY)
    if extra:
        raise ReplayContractError(
            "unsupported authority field: " + ", ".join(sorted(extra))
        )
    missing = [key for key in AUTHORITY if key not in mapping]
    if missing:
        raise ReplayContractError("missing authority field: " + ", ".join(missing))
    for key in _AUTHORITY_FALSE_KEYS:
        if mapping.get(key) is not False:
            raise ReplayContractError(f"invalid {key}")
    if mapping.get(_AUTHORITY_TRUE_KEY) is not True:
        raise ReplayContractError(f"invalid {_AUTHORITY_TRUE_KEY}")
    return dict(AUTHORITY)


def _normalize_eligibility_prerequisites(value: Any) -> dict[str, bool]:
    mapping = _require_mapping(value, "eligibility_prerequisites")
    extra = {str(key) for key in mapping.keys()} - set(ELIGIBILITY_PREREQUISITE_KEYS)
    if extra:
        raise ReplayContractError(
            "unsupported eligibility_prerequisites field: "
            + ", ".join(sorted(extra))
        )
    missing = [key for key in ELIGIBILITY_PREREQUISITE_KEYS if key not in mapping]
    if missing:
        raise ReplayContractError(
            "missing eligibility prerequisite: " + ", ".join(missing)
        )
    result: dict[str, bool] = {}
    for key in ELIGIBILITY_PREREQUISITE_KEYS:
        flag = mapping.get(key)
        if flag is not True:
            raise ReplayContractError(
                f"eligibility prerequisite is not established: {key}"
            )
        result[key] = True
    return result


def _derive_eligibility_prerequisites(
    trace: Mapping[str, Any],
    verification_reference: Mapping[str, str],
    pins: Mapping[str, str],
    scope: str,
    comparison: Mapping[str, list[str]],
) -> dict[str, bool]:
    if not _collect_input_reference_ids(trace):
        raise ReplayContractError(
            "human-selected Chronicle input reference is missing"
        )
    process_version = _trace_criteria_value(trace, "decision_process_version")
    if process_version != DECISION_PROCESS_CRITERIA_VERSION:
        raise ReplayContractError("valid Core-01 Decision Process result is missing")
    _decision_trace_id(trace)
    schema_id = trace.get("schema_id")
    if not _is_non_empty_string(schema_id):
        raise ReplayContractError("valid Decision Trace is missing")
    if (
        verification_reference.get("structural_disposition")
        != IG05_A_DISPOSITION_PASSED
    ):
        raise ReplayContractError(
            "successful IG-05-A structural verification is missing"
        )
    if not pins:
        raise ReplayContractError("exact repository/software pins are missing")
    if scope not in SUPPORTED_REPLAY_SCOPES:
        raise ReplayContractError("supported replay scope is missing")
    if comparison.get("requirements") != list(COMPARISON_REQUIREMENTS):
        raise ReplayContractError("comparison contract is missing")
    return {key: True for key in ELIGIBILITY_PREREQUISITE_KEYS}


def _decision_trace_id(trace: Mapping[str, Any]) -> str:
    identity = trace.get("identity")
    if not isinstance(identity, Mapping):
        raise ReplayContractError("decision_trace.identity must be a mapping")
    return _require_non_empty_string(
        identity.get("decision_trace_id"), "decision_trace_id"
    )


def _trace_criteria_value(trace: Mapping[str, Any], key: str) -> Any:
    criteria = trace.get("criteria")
    if not isinstance(criteria, Mapping):
        return None
    return criteria.get(key)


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


def _require_replay_scope(value: Any) -> str:
    scope = _require_non_empty_string(value, "replay_scope")
    if scope not in SUPPORTED_REPLAY_SCOPES:
        raise ReplayContractError("unsupported replay scope")
    return scope


def _contract_id_from_payload(payload: Mapping[str, Any]) -> str:
    digest = _sha256_canonical(payload)
    return CONTRACT_ID_PREFIX + digest[:CONTRACT_ID_DIGEST_LEN]


def _locator_from_contract_id(contract_id: str) -> str:
    return f"{LOCATOR_SCHEME}:{contract_id}"


def _filename_for_contract_id(contract_id: str) -> str:
    return f"{contract_id}.json"


def _parse_locator(locator: Any) -> str:
    if not isinstance(locator, str) or locator == "":
        raise ReplayContractError("locator must be a non-empty string")
    if any(char in locator for char in ("\\", "/", "\n", "\r", "\0")):
        raise ReplayContractError("locator contains unsupported characters")
    if ".." in locator:
        raise ReplayContractError("path traversal locator is not authorized")
    prefix = LOCATOR_SCHEME + ":"
    if not locator.startswith(prefix):
        raise ReplayContractError("malformed locator")
    return _require_contract_id(locator[len(prefix) :])


def _require_contract_id(value: Any) -> str:
    if not isinstance(value, str) or not value.startswith(CONTRACT_ID_PREFIX):
        raise ReplayContractError("invalid replay_contract_id")
    digest = value[len(CONTRACT_ID_PREFIX) :]
    if len(digest) != CONTRACT_ID_DIGEST_LEN or any(
        char not in HEX_DIGITS for char in digest
    ):
        raise ReplayContractError("invalid replay_contract_id")
    if any(char in value for char in ("\\", "/", "..", "\n", "\r", "\0")):
        raise ReplayContractError("invalid replay_contract_id")
    return value


def _require_locator(value: Any) -> str:
    contract_id = _parse_locator(value)
    return _locator_from_contract_id(contract_id)


def _require_core02_record_id(value: Any) -> str:
    if not isinstance(value, str) or not value.startswith(CORE02_RECORD_ID_PREFIX):
        raise ReplayContractError("invalid verification result record_id")
    digest = value[len(CORE02_RECORD_ID_PREFIX) :]
    if len(digest) != CONTRACT_ID_DIGEST_LEN or any(
        char not in HEX_DIGITS for char in digest
    ):
        raise ReplayContractError("invalid verification result record_id")
    return value


def _require_core02_locator(value: Any) -> str:
    if not isinstance(value, str) or value == "":
        raise ReplayContractError("malformed verification locator")
    if any(char in value for char in ("\\", "/", "\n", "\r", "\0")):
        raise ReplayContractError("malformed verification locator")
    if ".." in value:
        raise ReplayContractError("path traversal locator is not authorized")
    prefix = CORE02_LOCATOR_SCHEME + ":"
    if not value.startswith(prefix):
        raise ReplayContractError("malformed verification locator")
    record_id = _require_core02_record_id(value[len(prefix) :])
    return f"{CORE02_LOCATOR_SCHEME}:{record_id}"


def _require_sha256_hex(value: Any, label: str) -> str:
    if (
        not isinstance(value, str)
        or len(value) != SHA256_HEX_LEN
        or any(char not in HEX_DIGITS for char in value)
    ):
        raise ReplayContractError(f"invalid {label}")
    return value


def _require_commit_hex(value: str, label: str) -> str:
    if len(value) != COMMIT_HEX_LEN or any(char not in HEX_DIGITS for char in value):
        raise ReplayContractError(f"invalid {label}")
    return value


def _require_chronicle_signal_locator(value: str) -> str:
    if "@" not in value or value.startswith("@") or value.endswith("@"):
        raise ReplayContractError("invalid chronicle_signal_locator")
    _reject_machine_specific_identity(value, "chronicle_signal_locator")
    return value


def _reject_machine_specific_identity(value: str, label: str) -> None:
    lowered = value.lower()
    if "\\" in value or ":" in value and lowered[1:3] == ":\\":
        raise ReplayContractError(f"{label} must not contain a machine-specific path")
    if lowered.startswith("c:") or "/users/" in lowered or "/home/" in lowered:
        raise ReplayContractError(f"{label} must not contain a machine-specific path")


def _validate_contract_root(contract_root: Any) -> Path:
    if contract_root is None:
        raise ReplayContractError(
            "contract_root must be an explicit local directory"
        )
    if not isinstance(contract_root, (str, os.PathLike, Path)):
        raise ReplayContractError("contract_root must be a path-like directory")
    if isinstance(contract_root, str) and not contract_root.strip():
        raise ReplayContractError("contract_root must not be empty")
    path = Path(contract_root)
    if path.parts == () or path == Path("."):
        raise ReplayContractError(
            "contract_root must be an explicit directory, not cwd discovery"
        )
    if ".." in path.parts:
        raise ReplayContractError(
            "contract_root must not contain path traversal components"
        )
    try:
        is_file = path.is_file()
    except OSError as exc:
        raise ReplayContractError(
            "contract_root could not be examined as a directory"
        ) from exc
    if is_file:
        raise ReplayContractError("contract_root must be a directory, not a file")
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


def _write_result(
    *,
    disposition: str,
    dry_run: bool,
    replay_contract_id: str,
    locator: str,
    filename: str,
    target_path: str,
    content_sha256: str,
    bytes_length: int,
) -> dict[str, Any]:
    return {
        "disposition": disposition,
        "dry_run": dry_run,
        "replay_contract_id": replay_contract_id,
        "locator": locator,
        "filename": filename,
        "target_path": target_path,
        "content_sha256": content_sha256,
        "bytes_length": bytes_length,
        "replay_execution_authorized": False,
        "execution_authorized": False,
        "evidence_admitted": False,
        "truth_verified": False,
        "weaver_invocation_authorized": False,
        "stage6_entered": False,
        "human_replay_authorization_required": True,
    }


def _existing_dest_disposition(dest: Path, payload: bytes) -> str | None:
    if not dest.exists():
        return None
    if dest.is_dir():
        raise ReplayContractError("target filename already exists as a directory")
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
        raise ReplayContractError(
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
    if not isinstance(value, Mapping):
        raise ReplayContractError(f"{label} must be a mapping")
    return value


def _require_const(document: Mapping[str, Any], key: str, expected: Any) -> None:
    actual = document.get(key)
    if expected is True or expected is False:
        if actual is not expected:
            raise ReplayContractError(f"invalid {key}")
        return
    if actual != expected:
        raise ReplayContractError(f"invalid {key}")


def _require_string_list(value: Any, label: str) -> list[str]:
    if not isinstance(value, list):
        raise ReplayContractError(f"{label} must be a list")
    result: list[str] = []
    for index, item in enumerate(value):
        if not isinstance(item, str) or item == "":
            raise ReplayContractError(
                f"{label}[{index}] must be a non-empty string"
            )
        result.append(item)
    return result


def _require_non_empty_string(value: Any, label: str) -> str:
    if not isinstance(value, str) or value == "":
        raise ReplayContractError(f"{label} must be a non-empty string")
    if any(char in value for char in ("\n", "\r", "\0")):
        raise ReplayContractError(f"{label} contains unsupported characters")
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
    raise ReplayContractError("value is not JSON-serializable")
