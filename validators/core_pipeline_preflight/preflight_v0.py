"""VECTOR Core Pipeline Preflight / Operator Guard v0.

Read-only operator preflight for the already accepted Core-01 through
Core-05 bounded pipeline. It verifies caller-supplied pins, local
artifact existence/content-address, lightweight schema identity, and
preserved human gates. It reports readiness. It does not execute replay,
admit evidence, invoke Weaver, mutate repositories, use the network, or
enter Stage 6.

Preflight readiness is not execution authority.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Mapping

SCHEMA_ID = "vector-core-pipeline-preflight-v0"
SCHEMA_VERSION = "0"
ARTIFACT_CLASS = "vector_core_pipeline_preflight_result"

LOCATOR_SCHEME = "vector-core-pipeline-preflight-local-v0"
RESULT_ID_PREFIX = "vpf-v0-"
RESULT_ID_DIGEST_LEN = 32
HEX_DIGITS = frozenset("0123456789abcdef")
SHA256_HEX_LEN = 64
COMMIT_HEX_LEN = 40

DISPOSITION_READY = "PREFLIGHT_READY"
DISPOSITION_HOLD = "PREFLIGHT_HOLD"
DISPOSITION_REJECT = "PREFLIGHT_REJECT"
ALLOWED_DISPOSITIONS = frozenset(
    {DISPOSITION_READY, DISPOSITION_HOLD, DISPOSITION_REJECT}
)
STOP_HUMAN_AUTHORIZATION_REQUIRED = "HUMAN AUTHORIZATION STILL REQUIRED"

CHECK_PASSED = "passed"
CHECK_FAILED = "failed"
CHECK_NOT_CHECKED = "not_checked"
ALLOWED_CHECK_STATUSES = frozenset(
    {CHECK_PASSED, CHECK_FAILED, CHECK_NOT_CHECKED}
)

REQUIRED_PIN_KEYS = ("ai_lab_commit", "chronicle_commit")
OPTIONAL_PIN_KEYS = ("chronicle_signal_locator",)
ALLOWED_PIN_KEYS = frozenset(REQUIRED_PIN_KEYS + OPTIONAL_PIN_KEYS)

REQUIRED_HUMAN_GATE_TRUE_KEYS = (
    "chronicle_promotion_human_required",
    "replay_execution_human_required",
    "weaver_handoff_human_required",
    "weaver_response_acceptance_human_required",
)
HUMAN_GATE_STAGE6_KEY = "stage6_entered"
ALLOWED_HUMAN_GATE_KEYS = frozenset(
    REQUIRED_HUMAN_GATE_TRUE_KEYS + (HUMAN_GATE_STAGE6_KEY,)
)

REQUIRED_REQUEST_KEYS = (
    "expected_pins",
    "observed_pins",
    "local_artifacts",
    "human_gates",
    "network_allowed",
    "repository_mutation_allowed",
)
OPTIONAL_REQUEST_KEYS = frozenset()
REQUIRED_ARTIFACT_KEYS = ("artifact_class", "path")
OPTIONAL_ARTIFACT_KEYS = frozenset({"locator", "expected_content_sha256"})

ARTIFACT_CLASS_TO_SCHEMA_ID = {
    "vector_decision_process_result": "vector-decision-process-result-v0",
    "vector_verification_result_record": "vector-verification-result-record-v0",
    "vector_replay_contract": "vector-replay-contract-v0",
    "vector_weaver_handoff_request": "vector-weaver-handoff-request-v0",
    "vector_replay_execution_result": "vector-replay-execution-result-v0",
}
ALLOWED_ARTIFACT_CLASSES = frozenset(ARTIFACT_CLASS_TO_SCHEMA_ID)

CHECK_NAMES = (
    "pin_validation",
    "local_artifact_existence",
    "local_artifact_content_address",
    "local_artifact_schema_structure",
    "human_gate_preservation",
    "no_network_enforcement",
    "no_repository_mutation_enforcement",
    "stage6_exclusion",
)

FROZEN_AUTHORITY = {
    "truth_verified": False,
    "evidence_admitted": False,
    "execution_authority_granted": False,
    "weaver_invocation_authorized": False,
    "chronicle_mutation_authorized": False,
    "stage6_entered": False,
    "network_used": False,
    "repository_mutated": False,
    "replay_executed": False,
}

LIMITATIONS = (
    "read-only preflight only",
    "preflight readiness is not execution authority",
    "no replay execution",
    "no evidence admission",
    "no Weaver invocation",
    "no Chronicle mutation",
    "no network",
    "no repository mutation",
    "human authorization required for any later execution",
    "no Stage 6",
)

NON_CLAIMS = {
    "preflight_ready_is_not_execution_authority": True,
    "does_not_admit_evidence": True,
    "does_not_verify_truth": True,
    "does_not_execute_replay": True,
    "does_not_invoke_weaver": True,
    "does_not_mutate_chronicle": True,
    "does_not_enter_stage6": True,
    "does_not_use_network": True,
    "does_not_mutate_repository": True,
    "does_not_replace_core_01_through_core_05": True,
}

_RESULT_REQUIRED_KEYS = (
    "schema_id",
    "schema_version",
    "artifact_class",
    "preflight_result_id",
    "locator",
    "disposition",
    "stop",
    "checks",
    "artifact_checks",
    "reasons",
    "limitations",
    "non_claims",
    "truth_verified",
    "evidence_admitted",
    "execution_authority_granted",
    "weaver_invocation_authorized",
    "chronicle_mutation_authorized",
    "stage6_entered",
    "network_used",
    "repository_mutated",
    "replay_executed",
)
_RESULT_ALLOWED_KEYS = frozenset(_RESULT_REQUIRED_KEYS)
_AUTHORITY_FALSE_KEYS = (
    "truth_verified",
    "evidence_admitted",
    "execution_authority_granted",
    "weaver_invocation_authorized",
    "chronicle_mutation_authorized",
    "stage6_entered",
    "network_used",
    "repository_mutated",
    "replay_executed",
)
_AUTHORITY_INFLATION_KEYS = frozenset(
    {
        *_AUTHORITY_FALSE_KEYS,
        "execution_authorized",
        "replay_authorized",
        "replay_execution_authorized",
        "weaver_authorized",
        "stage_6_entered",
        "execute",
        "approved",
        "admitted",
        "replay",
        "weaver_invocation",
        "human_replay_authorized",
        "human_handoff_authorized",
    }
)
_HUMAN_REQUIRED_TRUE_KEYS = frozenset(REQUIRED_HUMAN_GATE_TRUE_KEYS)
_ARTIFACT_AUTHORITY_FALSE_KEYS = frozenset(
    {
        "truth_verified",
        "evidence_admitted",
        "execution_authority_granted",
        "execution_authorized",
        "replay_authorized",
        "replay_execution_authorized",
        "weaver_invocation_authorized",
        "chronicle_mutation_authorized",
        "stage6_entered",
        "network_used",
        "repository_mutated",
        "chronicle_mutated",
    }
)
_JSON_NEWLINE = "\n"
_CHECK_ENTRY_KEYS = ("status", "matched")


class CorePipelinePreflightError(ValueError):
    """Fail-closed rejection of an unusable Core Pipeline Preflight v0 request."""


def evaluate_core_pipeline_preflight_v0(request: Any) -> dict[str, Any]:
    """Evaluate one read-only Core pipeline preflight request.

    Does not execute replay. Does not write files. Does not use the
    network. Does not mutate repositories. Does not admit evidence,
    invoke Weaver, or enter Stage 6.
    """
    _reject_true_authority_inflation(request)
    normalized = _normalize_request(request)
    pin_check, pin_reasons = _check_pins(normalized)
    artifact_rows, existence, content, schema, artifact_reasons = (
        _check_artifacts(normalized["local_artifacts"])
    )
    gate_check, gate_reasons = _check_human_gates(normalized["human_gates"])
    network_check = _passed_check()
    mutation_check = _passed_check()
    stage6_check = _passed_check()
    checks = {
        "pin_validation": pin_check,
        "local_artifact_existence": existence,
        "local_artifact_content_address": content,
        "local_artifact_schema_structure": schema,
        "human_gate_preservation": gate_check,
        "no_network_enforcement": network_check,
        "no_repository_mutation_enforcement": mutation_check,
        "stage6_exclusion": stage6_check,
    }
    reasons = pin_reasons + artifact_reasons + gate_reasons
    disposition = _derive_disposition(checks)
    stop = (
        STOP_HUMAN_AUTHORIZATION_REQUIRED
        if disposition == DISPOSITION_READY
        else disposition
    )
    identity_payload = {
        "schema_id": SCHEMA_ID,
        "schema_version": SCHEMA_VERSION,
        "artifact_class": ARTIFACT_CLASS,
        "disposition": disposition,
        "stop": stop,
        "checks": checks,
        "artifact_checks": artifact_rows,
        "reasons": reasons,
        "limitations": list(LIMITATIONS),
        "non_claims": dict(NON_CLAIMS),
        "truth_verified": False,
        "evidence_admitted": False,
        "execution_authority_granted": False,
        "weaver_invocation_authorized": False,
        "chronicle_mutation_authorized": False,
        "stage6_entered": False,
        "network_used": False,
        "repository_mutated": False,
        "replay_executed": False,
    }
    result_id = _result_id_from_payload(identity_payload)
    result = {
        **identity_payload,
        "preflight_result_id": result_id,
        "locator": _locator_from_result_id(result_id),
    }
    return validate_core_pipeline_preflight_result_v0(result)


def validate_core_pipeline_preflight_result_v0(
    result: Mapping[str, Any],
) -> dict[str, Any]:
    """Validate one in-memory Core Pipeline Preflight Result v0. Fail closed."""
    mapping = _require_mapping(result, "preflight result")
    extra = {str(key) for key in mapping.keys()} - _RESULT_ALLOWED_KEYS
    if extra:
        raise CorePipelinePreflightError(
            "unsupported preflight result field: " + ", ".join(sorted(extra))
        )
    missing = [key for key in _RESULT_REQUIRED_KEYS if key not in mapping]
    if missing:
        raise CorePipelinePreflightError(
            "missing preflight result field: " + ", ".join(missing)
        )
    _require_const(mapping, "schema_id", SCHEMA_ID)
    _require_const(mapping, "schema_version", SCHEMA_VERSION)
    _require_const(mapping, "artifact_class", ARTIFACT_CLASS)
    result_id = _require_result_id(mapping.get("preflight_result_id"))
    locator = _require_locator(mapping.get("locator"))
    if locator != _locator_from_result_id(result_id):
        raise CorePipelinePreflightError("locator/result_id mismatch")
    disposition = _require_non_empty_string(mapping.get("disposition"), "disposition")
    if disposition not in ALLOWED_DISPOSITIONS:
        raise CorePipelinePreflightError("unsupported preflight disposition")
    stop = _require_non_empty_string(mapping.get("stop"), "stop")
    if disposition == DISPOSITION_READY:
        if stop != STOP_HUMAN_AUTHORIZATION_REQUIRED:
            raise CorePipelinePreflightError("invalid stop for PREFLIGHT_READY")
    elif stop != disposition:
        raise CorePipelinePreflightError("invalid stop for preflight disposition")
    checks = _normalize_checks(mapping.get("checks"))
    artifact_checks = _normalize_artifact_checks(mapping.get("artifact_checks"))
    reasons = _require_string_list(mapping.get("reasons"), "reasons")
    limitations = _require_string_list(mapping.get("limitations"), "limitations")
    if limitations != list(LIMITATIONS):
        raise CorePipelinePreflightError("invalid limitations")
    non_claims = _require_mapping(mapping.get("non_claims"), "non_claims")
    if dict(non_claims) != dict(NON_CLAIMS):
        raise CorePipelinePreflightError("invalid non_claims")
    for key in _AUTHORITY_FALSE_KEYS:
        _require_const(mapping, key, False)
    identity_payload = {
        "schema_id": SCHEMA_ID,
        "schema_version": SCHEMA_VERSION,
        "artifact_class": ARTIFACT_CLASS,
        "disposition": disposition,
        "stop": stop,
        "checks": checks,
        "artifact_checks": artifact_checks,
        "reasons": reasons,
        "limitations": list(LIMITATIONS),
        "non_claims": dict(NON_CLAIMS),
        "truth_verified": False,
        "evidence_admitted": False,
        "execution_authority_granted": False,
        "weaver_invocation_authorized": False,
        "chronicle_mutation_authorized": False,
        "stage6_entered": False,
        "network_used": False,
        "repository_mutated": False,
        "replay_executed": False,
    }
    expected_id = _result_id_from_payload(identity_payload)
    if result_id != expected_id:
        raise CorePipelinePreflightError("preflight_result_id does not match content")
    return {
        **identity_payload,
        "preflight_result_id": result_id,
        "locator": locator,
    }


def _normalize_request(request: Any) -> dict[str, Any]:
    mapping = _require_mapping(request, "preflight request")
    extra = {str(key) for key in mapping.keys()} - (
        set(REQUIRED_REQUEST_KEYS) | OPTIONAL_REQUEST_KEYS
    )
    if extra:
        raise CorePipelinePreflightError(
            "unsupported preflight request field: " + ", ".join(sorted(extra))
        )
    missing = [key for key in REQUIRED_REQUEST_KEYS if key not in mapping]
    if missing:
        raise CorePipelinePreflightError(
            "missing preflight request field: " + ", ".join(missing)
        )
    if mapping.get("network_allowed") is not False:
        raise CorePipelinePreflightError("network_allowed must be false")
    if mapping.get("repository_mutation_allowed") is not False:
        raise CorePipelinePreflightError("repository_mutation_allowed must be false")
    return {
        "expected_pins": _normalize_pins(mapping.get("expected_pins"), "expected_pins"),
        "observed_pins": _normalize_pins(mapping.get("observed_pins"), "observed_pins"),
        "local_artifacts": _normalize_artifacts(mapping.get("local_artifacts")),
        "human_gates": _normalize_human_gates(mapping.get("human_gates")),
        "network_allowed": False,
        "repository_mutation_allowed": False,
    }


def _normalize_pins(value: Any, label: str) -> dict[str, str]:
    mapping = _require_mapping(value, label)
    extra = {str(key) for key in mapping.keys()} - ALLOWED_PIN_KEYS
    if extra:
        raise CorePipelinePreflightError(
            f"unsupported {label} field: " + ", ".join(sorted(extra))
        )
    missing = [key for key in REQUIRED_PIN_KEYS if key not in mapping]
    if missing:
        raise CorePipelinePreflightError(
            f"missing {label} field: " + ", ".join(missing)
        )
    normalized = {
        "ai_lab_commit": _require_commit_hex(
            mapping.get("ai_lab_commit"), f"{label}.ai_lab_commit"
        ),
        "chronicle_commit": _require_commit_hex(
            mapping.get("chronicle_commit"), f"{label}.chronicle_commit"
        ),
    }
    locator = mapping.get("chronicle_signal_locator")
    if locator is not None:
        normalized["chronicle_signal_locator"] = _require_non_empty_string(
            locator, f"{label}.chronicle_signal_locator"
        )
    return normalized


def _normalize_artifacts(value: Any) -> list[dict[str, str]]:
    if not isinstance(value, list):
        raise CorePipelinePreflightError("local_artifacts must be a list")
    artifacts: list[dict[str, str]] = []
    for index, item in enumerate(value):
        mapping = _require_mapping(item, f"local_artifacts[{index}]")
        extra = {str(key) for key in mapping.keys()} - (
            set(REQUIRED_ARTIFACT_KEYS) | OPTIONAL_ARTIFACT_KEYS
        )
        if extra:
            raise CorePipelinePreflightError(
                f"unsupported local_artifacts[{index}] field: "
                + ", ".join(sorted(extra))
            )
        missing = [key for key in REQUIRED_ARTIFACT_KEYS if key not in mapping]
        if missing:
            raise CorePipelinePreflightError(
                f"missing local_artifacts[{index}] field: " + ", ".join(missing)
            )
        artifact_class = _require_non_empty_string(
            mapping.get("artifact_class"),
            f"local_artifacts[{index}].artifact_class",
        )
        if artifact_class not in ALLOWED_ARTIFACT_CLASSES:
            raise CorePipelinePreflightError(
                f"unsupported local_artifacts[{index}].artifact_class"
            )
        path = _require_non_empty_string(
            mapping.get("path"), f"local_artifacts[{index}].path"
        )
        if ".." in path or any(char in path for char in ("\n", "\r", "\0")):
            raise CorePipelinePreflightError(
                f"local_artifacts[{index}].path contains unsupported characters"
            )
        artifact = {
            "artifact_class": artifact_class,
            "path": path,
        }
        locator = mapping.get("locator")
        if locator is not None:
            artifact["locator"] = _require_non_empty_string(
                locator, f"local_artifacts[{index}].locator"
            )
        expected_hash = mapping.get("expected_content_sha256")
        if expected_hash is not None:
            artifact["expected_content_sha256"] = _require_sha256_hex(
                expected_hash,
                f"local_artifacts[{index}].expected_content_sha256",
            )
        artifacts.append(artifact)
    return artifacts


def _normalize_human_gates(value: Any) -> dict[str, bool]:
    mapping = _require_mapping(value, "human_gates")
    extra = {str(key) for key in mapping.keys()} - ALLOWED_HUMAN_GATE_KEYS
    if extra:
        raise CorePipelinePreflightError(
            "unsupported human_gates field: " + ", ".join(sorted(extra))
        )
    missing = [key for key in ALLOWED_HUMAN_GATE_KEYS if key not in mapping]
    if missing:
        raise CorePipelinePreflightError(
            "missing human_gates field: " + ", ".join(missing)
        )
    normalized: dict[str, bool] = {}
    for key in REQUIRED_HUMAN_GATE_TRUE_KEYS:
        flag = mapping.get(key)
        if not isinstance(flag, bool):
            raise CorePipelinePreflightError(f"human_gates.{key} must be a boolean")
        normalized[key] = flag
    stage6 = mapping.get(HUMAN_GATE_STAGE6_KEY)
    if not isinstance(stage6, bool):
        raise CorePipelinePreflightError("human_gates.stage6_entered must be a boolean")
    normalized[HUMAN_GATE_STAGE6_KEY] = stage6
    return normalized


def _check_pins(
    request: Mapping[str, Any],
) -> tuple[dict[str, Any], list[str]]:
    expected = request["expected_pins"]
    observed = request["observed_pins"]
    reasons: list[str] = []
    for key in REQUIRED_PIN_KEYS:
        if expected[key] != observed[key]:
            reasons.append(f"{key} pin mismatch")
    expected_locator = expected.get("chronicle_signal_locator")
    observed_locator = observed.get("chronicle_signal_locator")
    if expected_locator is not None and observed_locator is None:
        reasons.append("chronicle_signal_locator observed pin is missing")
    elif (
        expected_locator is not None
        and observed_locator is not None
        and expected_locator != observed_locator
    ):
        reasons.append("chronicle_signal_locator pin mismatch")
    if reasons:
        return _failed_check(), reasons
    return _passed_check(), []


def _check_artifacts(
    artifacts: list[Mapping[str, str]],
) -> tuple[
    list[dict[str, Any]],
    dict[str, Any],
    dict[str, Any],
    dict[str, Any],
    list[str],
]:
    if not artifacts:
        empty = _passed_check()
        return [], empty, empty, empty, []
    rows: list[dict[str, Any]] = []
    reasons: list[str] = []
    existence_failed = False
    content_failed = False
    content_not_checked = False
    schema_failed = False
    for index, artifact in enumerate(artifacts):
        row, row_reasons = _check_one_artifact(index, artifact)
        rows.append(row)
        reasons.extend(row_reasons)
        if row["existence"]["status"] == CHECK_FAILED:
            existence_failed = True
        if row["content_address"]["status"] == CHECK_FAILED:
            content_failed = True
        elif row["content_address"]["status"] == CHECK_NOT_CHECKED:
            content_not_checked = True
        if row["schema_structure"]["status"] == CHECK_FAILED:
            schema_failed = True
    existence = _failed_check() if existence_failed else _passed_check()
    if content_failed:
        content = _failed_check()
    elif content_not_checked:
        content = _not_checked()
    else:
        content = _passed_check()
    schema = _failed_check() if schema_failed else _passed_check()
    return rows, existence, content, schema, reasons


def _check_one_artifact(
    index: int,
    artifact: Mapping[str, str],
) -> tuple[dict[str, Any], list[str]]:
    reasons: list[str] = []
    path = Path(artifact["path"])
    label = f"local_artifacts[{index}]"
    if not path.is_file():
        reasons.append(f"{label} file not found")
        return (
            {
                "artifact_class": artifact["artifact_class"],
                "path": artifact["path"],
                "existence": _failed_check(),
                "content_address": _not_checked(),
                "schema_structure": _not_checked(),
            },
            reasons,
        )
    try:
        payload = path.read_bytes()
    except OSError as exc:
        reasons.append(f"{label} could not be read: {exc}")
        return (
            {
                "artifact_class": artifact["artifact_class"],
                "path": artifact["path"],
                "existence": _failed_check(),
                "content_address": _not_checked(),
                "schema_structure": _not_checked(),
            },
            reasons,
        )
    existence = _passed_check()
    expected_hash = artifact.get("expected_content_sha256")
    actual_hash = hashlib.sha256(payload).hexdigest()
    if expected_hash is None:
        content = _not_checked()
    elif expected_hash != actual_hash:
        content = _failed_check()
        reasons.append(f"{label} content SHA-256 mismatch")
    else:
        content = _passed_check()
    schema, schema_reasons = _check_schema_structure(label, artifact, payload)
    reasons.extend(schema_reasons)
    return (
        {
            "artifact_class": artifact["artifact_class"],
            "path": artifact["path"],
            "existence": existence,
            "content_address": content,
            "schema_structure": schema,
        },
        reasons,
    )


def _check_schema_structure(
    label: str,
    artifact: Mapping[str, str],
    payload: bytes,
) -> tuple[dict[str, Any], list[str]]:
    reasons: list[str] = []
    try:
        parsed = json.loads(payload.decode("utf-8"))
    except (UnicodeError, json.JSONDecodeError):
        return _failed_check(), [f"{label} is not valid JSON"]
    if not isinstance(parsed, Mapping):
        return _failed_check(), [f"{label} JSON must be an object"]
    expected_schema_id = ARTIFACT_CLASS_TO_SCHEMA_ID[artifact["artifact_class"]]
    if parsed.get("schema_id") != expected_schema_id:
        reasons.append(f"{label} schema_id mismatch")
    if parsed.get("artifact_class") != artifact["artifact_class"]:
        reasons.append(f"{label} artifact_class mismatch")
    declared_locator = artifact.get("locator")
    if declared_locator is not None and parsed.get("locator") != declared_locator:
        reasons.append(f"{label} locator mismatch")
    for key in _ARTIFACT_AUTHORITY_FALSE_KEYS:
        if key in parsed and parsed.get(key) is not False:
            reasons.append(f"{label} authority inflation: {key}")
    if reasons:
        return _failed_check(), reasons
    return _passed_check(), []


def _check_human_gates(
    gates: Mapping[str, bool],
) -> tuple[dict[str, Any], list[str]]:
    reasons: list[str] = []
    for key in REQUIRED_HUMAN_GATE_TRUE_KEYS:
        if gates.get(key) is not True:
            reasons.append(f"human gate {key} must remain required")
    if gates.get(HUMAN_GATE_STAGE6_KEY) is not False:
        reasons.append("Stage 6 must remain unentered")
    if reasons:
        return _failed_check(), reasons
    return _passed_check(), []


def _derive_disposition(checks: Mapping[str, Mapping[str, Any]]) -> str:
    statuses = [checks[name]["status"] for name in CHECK_NAMES]
    if CHECK_FAILED in statuses:
        return DISPOSITION_REJECT
    if CHECK_NOT_CHECKED in statuses:
        return DISPOSITION_HOLD
    return DISPOSITION_READY


def _passed_check() -> dict[str, Any]:
    return {"status": CHECK_PASSED, "matched": True}


def _failed_check() -> dict[str, Any]:
    return {"status": CHECK_FAILED, "matched": False}


def _not_checked() -> dict[str, Any]:
    return {"status": CHECK_NOT_CHECKED, "matched": False}


def _normalize_checks(value: Any) -> dict[str, dict[str, Any]]:
    mapping = _require_mapping(value, "checks")
    extra = {str(key) for key in mapping.keys()} - set(CHECK_NAMES)
    if extra:
        raise CorePipelinePreflightError(
            "unsupported checks field: " + ", ".join(sorted(extra))
        )
    missing = [name for name in CHECK_NAMES if name not in mapping]
    if missing:
        raise CorePipelinePreflightError(
            "missing checks field: " + ", ".join(missing)
        )
    return {name: _normalize_check_entry(mapping[name], name) for name in CHECK_NAMES}


def _normalize_check_entry(value: Any, label: str) -> dict[str, Any]:
    mapping = _require_mapping(value, label)
    extra = {str(key) for key in mapping.keys()} - set(_CHECK_ENTRY_KEYS)
    if extra:
        raise CorePipelinePreflightError(
            f"unsupported {label} field: " + ", ".join(sorted(extra))
        )
    missing = [key for key in _CHECK_ENTRY_KEYS if key not in mapping]
    if missing:
        raise CorePipelinePreflightError(
            f"missing {label} field: " + ", ".join(missing)
        )
    status = _require_non_empty_string(mapping.get("status"), f"{label}.status")
    if status not in ALLOWED_CHECK_STATUSES:
        raise CorePipelinePreflightError(f"unsupported {label}.status")
    matched = mapping.get("matched")
    if not isinstance(matched, bool):
        raise CorePipelinePreflightError(f"{label}.matched must be a boolean")
    if status == CHECK_PASSED and matched is not True:
        raise CorePipelinePreflightError(f"invalid {label} matched flag")
    if status != CHECK_PASSED and matched is not False:
        raise CorePipelinePreflightError(f"invalid {label} matched flag")
    return {"status": status, "matched": matched}


def _normalize_artifact_checks(value: Any) -> list[dict[str, Any]]:
    if not isinstance(value, list):
        raise CorePipelinePreflightError("artifact_checks must be a list")
    rows: list[dict[str, Any]] = []
    for index, item in enumerate(value):
        mapping = _require_mapping(item, f"artifact_checks[{index}]")
        allowed = {
            "artifact_class",
            "path",
            "existence",
            "content_address",
            "schema_structure",
        }
        extra = {str(key) for key in mapping.keys()} - allowed
        if extra:
            raise CorePipelinePreflightError(
                f"unsupported artifact_checks[{index}] field: "
                + ", ".join(sorted(extra))
            )
        missing = [key for key in allowed if key not in mapping]
        if missing:
            raise CorePipelinePreflightError(
                f"missing artifact_checks[{index}] field: " + ", ".join(missing)
            )
        artifact_class = _require_non_empty_string(
            mapping.get("artifact_class"),
            f"artifact_checks[{index}].artifact_class",
        )
        if artifact_class not in ALLOWED_ARTIFACT_CLASSES:
            raise CorePipelinePreflightError(
                f"unsupported artifact_checks[{index}].artifact_class"
            )
        rows.append(
            {
                "artifact_class": artifact_class,
                "path": _require_non_empty_string(
                    mapping.get("path"), f"artifact_checks[{index}].path"
                ),
                "existence": _normalize_check_entry(
                    mapping.get("existence"),
                    f"artifact_checks[{index}].existence",
                ),
                "content_address": _normalize_check_entry(
                    mapping.get("content_address"),
                    f"artifact_checks[{index}].content_address",
                ),
                "schema_structure": _normalize_check_entry(
                    mapping.get("schema_structure"),
                    f"artifact_checks[{index}].schema_structure",
                ),
            }
        )
    return rows


def _result_id_from_payload(payload: Mapping[str, Any]) -> str:
    digest = _sha256_canonical(payload)
    return RESULT_ID_PREFIX + digest[:RESULT_ID_DIGEST_LEN]


def _locator_from_result_id(result_id: str) -> str:
    return f"{LOCATOR_SCHEME}:{result_id}"


def _require_result_id(value: Any) -> str:
    result_id = _require_non_empty_string(value, "preflight_result_id")
    prefix = RESULT_ID_PREFIX
    if not result_id.startswith(prefix):
        raise CorePipelinePreflightError("malformed preflight_result_id")
    digest = result_id[len(prefix) :]
    if len(digest) != RESULT_ID_DIGEST_LEN:
        raise CorePipelinePreflightError("malformed preflight_result_id")
    if any(char not in HEX_DIGITS for char in digest):
        raise CorePipelinePreflightError("malformed preflight_result_id")
    return result_id


def _require_locator(value: Any) -> str:
    locator = _require_non_empty_string(value, "locator")
    if any(char in locator for char in ("\\", "/", "\n", "\r", "\0")):
        raise CorePipelinePreflightError("locator contains unsupported characters")
    if ".." in locator:
        raise CorePipelinePreflightError("path traversal locator is not authorized")
    prefix = LOCATOR_SCHEME + ":"
    if not locator.startswith(prefix):
        raise CorePipelinePreflightError("malformed locator")
    _require_result_id(locator[len(prefix) :])
    return locator


def _require_commit_hex(value: Any, label: str) -> str:
    text = _require_non_empty_string(value, label)
    if len(text) != COMMIT_HEX_LEN:
        raise CorePipelinePreflightError(f"{label} must be a 40-character commit")
    if any(char not in HEX_DIGITS for char in text):
        raise CorePipelinePreflightError(f"{label} must be lowercase hex")
    return text


def _require_sha256_hex(value: Any, label: str) -> str:
    text = _require_non_empty_string(value, label)
    if len(text) != SHA256_HEX_LEN:
        raise CorePipelinePreflightError(f"{label} must be a SHA-256 hex digest")
    if any(char not in HEX_DIGITS for char in text):
        raise CorePipelinePreflightError(f"{label} must be lowercase hex")
    return text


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


def _reject_true_authority_inflation(extra: Any) -> None:
    found: list[str] = []
    _collect_true_authority_flags(extra, found)
    if found:
        raise CorePipelinePreflightError(
            "authority inflation is not authorized: " + ", ".join(sorted(set(found)))
        )


def _collect_true_authority_flags(value: Any, found: list[str]) -> None:
    if isinstance(value, Mapping):
        for key, nested in value.items():
            name = str(key)
            if name in _HUMAN_REQUIRED_TRUE_KEYS or name == HUMAN_GATE_STAGE6_KEY:
                continue
            if name in _AUTHORITY_INFLATION_KEYS and nested is True:
                found.append(name)
            _collect_true_authority_flags(nested, found)
    elif isinstance(value, list):
        for nested in value:
            _collect_true_authority_flags(nested, found)


def _require_mapping(value: Any, label: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise CorePipelinePreflightError(f"{label} must be a mapping")
    return value


def _require_const(document: Mapping[str, Any], key: str, expected: Any) -> None:
    actual = document.get(key)
    if expected is True or expected is False:
        if actual is not expected:
            raise CorePipelinePreflightError(f"invalid {key}")
        return
    if actual != expected:
        raise CorePipelinePreflightError(f"invalid {key}")


def _require_string_list(value: Any, label: str) -> list[str]:
    if not isinstance(value, list):
        raise CorePipelinePreflightError(f"{label} must be a list")
    result: list[str] = []
    for index, item in enumerate(value):
        if not isinstance(item, str) or item == "":
            raise CorePipelinePreflightError(
                f"{label}[{index}] must be a non-empty string"
            )
        result.append(item)
    return result


def _require_non_empty_string(value: Any, label: str) -> str:
    if not isinstance(value, str) or value == "":
        raise CorePipelinePreflightError(f"{label} must be a non-empty string")
    if any(char in value for char in ("\n", "\r", "\0")):
        raise CorePipelinePreflightError(f"{label} contains unsupported characters")
    return value
