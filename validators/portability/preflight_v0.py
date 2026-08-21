"""VECTOR Destination Portability Preflight v0.

Read-only evaluation of whether a destination machine contains the
exact portable VECTOR state described by a Portability Manifest v0.

Destination evaluation uses logical identities plus explicit target
path mappings. Absolute source paths are never compared as semantic
identity.

This callable does not copy files, clone repositories, checkout
commits, restore artifacts, install dependencies, use the network,
invoke Weaver, admit evidence, or enter Stage 6.

PORTABILITY_READY still requires human authorization.
"""

from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path
from typing import Any, Mapping, Union

from portability.manifest_v0 import (
    APPROVED_REGISTRY_CLASSES,
    validate_portability_manifest_v0,
)

SCHEMA_ID = "vector-portability-preflight-result-v0"
SCHEMA_VERSION = "0"
ARTIFACT_CLASS = "vector_portability_preflight_result"

LOCATOR_SCHEME = "vector-portability-preflight-result-local-v0"
RESULT_ID_PREFIX = "vpp-v0-"
RESULT_ID_DIGEST_LEN = 32
HEX_DIGITS = frozenset("0123456789abcdef")
SHA256_HEX_LEN = 64

DISPOSITION_READY = "PORTABILITY_READY"
DISPOSITION_HOLD = "PORTABILITY_HOLD"
DISPOSITION_REJECT = "PORTABILITY_REJECT"
ALLOWED_DISPOSITIONS = frozenset(
    {DISPOSITION_READY, DISPOSITION_HOLD, DISPOSITION_REJECT}
)
STOP_HUMAN_AUTHORIZATION_REQUIRED = "HUMAN AUTHORIZATION STILL REQUIRED"

CHECK_PASSED = "passed"
CHECK_HOLD = "hold"
CHECK_REJECT = "reject"
ALLOWED_CHECK_STATUSES = frozenset({CHECK_PASSED, CHECK_HOLD, CHECK_REJECT})

CHECK_NAMES = (
    "repository_existence",
    "repository_identity",
    "repository_commit_pin",
    "artifact_existence",
    "artifact_content_address",
    "artifact_id",
    "artifact_schema",
    "logical_registry_mapping",
    "canonical_record_existence",
    "path_mapping_semantic_separation",
    "identity_collision",
    "required_file_readability",
    "artifact_byte_identity",
    "stage6_exclusion",
    "execution_unauthorized",
)

_ARTIFACT_ID_KEYS = (
    "record_id",
    "replay_contract_id",
    "request_id",
    "replay_result_id",
    "package_id",
    "observation_candidate_id",
    "index_id",
)

LIMITATIONS = (
    "read-only destination preflight only",
    "PORTABILITY_READY is not restore authorization",
    "PORTABILITY_READY is not execution authority",
    "no copy",
    "no restore",
    "no network",
    "no Git mutation",
    "no Weaver invocation",
    "no evidence admission",
    "no Stage 6",
)

NON_CLAIMS = {
    "portability_ready_is_not_restore_authorization": True,
    "portability_ready_is_not_execution_authority": True,
    "does_not_admit_evidence": True,
    "does_not_verify_truth": True,
    "does_not_copy_files": True,
    "does_not_restore": True,
    "does_not_invoke_weaver": True,
    "does_not_enter_stage6": True,
    "does_not_use_network": True,
    "does_not_mutate_git": True,
}

_RESULT_REQUIRED_KEYS = (
    "schema_id",
    "schema_version",
    "artifact_class",
    "preflight_result_id",
    "locator",
    "manifest_id",
    "disposition",
    "stop",
    "checks",
    "reasons",
    "limitations",
    "non_claims",
    "truth_verified",
    "evidence_admitted",
    "execution_authorized",
    "restore_authorized",
    "weaver_invocation_authorized",
    "stage6_entered",
    "network_used",
    "source_mutated",
    "git_mutated",
    "copied",
    "restored",
)
_RESULT_ALLOWED_KEYS = frozenset(_RESULT_REQUIRED_KEYS)
_AUTHORITY_FALSE_KEYS = (
    "truth_verified",
    "evidence_admitted",
    "execution_authorized",
    "restore_authorized",
    "weaver_invocation_authorized",
    "stage6_entered",
    "network_used",
    "source_mutated",
    "git_mutated",
    "copied",
    "restored",
)
_AUTHORITY_INFLATION_KEYS = frozenset(
    _AUTHORITY_FALSE_KEYS
    + (
        "truth_claimed",
        "execution_authority_granted",
        "chronicle_mutation_authorized",
        "replay_authorized",
        "replay_executed",
        "source_deleted",
    )
)
_CHECK_ENTRY_KEYS = ("status", "matched")
_JSON_NEWLINE = "\n"
_OBSERVED_REPO_REQUIRED_KEYS = ("exists", "commit", "repository_identity")
_OBSERVED_REPO_OPTIONAL_KEYS = frozenset({"branch"})

PathLike = Union[str, Path]


class PortabilityPreflightError(Exception):
    """Fail-closed error for Destination Portability Preflight v0."""


def evaluate_portability_preflight_v0(
    manifest: Mapping[str, Any],
    *,
    destination_path_mappings: Mapping[str, PathLike],
    observed_repositories: Mapping[str, Mapping[str, Any]] | None = None,
) -> dict[str, Any]:
    """Evaluate one read-only destination portability preflight.

    Does not copy, restore, clone, checkout, install, or use the network.
    """
    _reject_true_authority_inflation(manifest)
    _reject_true_authority_inflation(destination_path_mappings)
    _reject_true_authority_inflation(observed_repositories)
    validated = validate_portability_manifest_v0(copy.deepcopy(dict(manifest)))
    mappings = _normalize_destination_mappings(destination_path_mappings)
    observations = _normalize_observed_repositories(observed_repositories)
    reasons: list[str] = []
    statuses: dict[str, str] = {name: CHECK_PASSED for name in CHECK_NAMES}

    _check_path_mapping_semantic_separation(validated, mappings, statuses, reasons)
    _check_required_path_mappings(validated, mappings, statuses, reasons)
    _check_repositories(validated, mappings, observations, statuses, reasons)
    _check_artifacts(validated, mappings, statuses, reasons)
    _check_canonical_records(validated, mappings, statuses, reasons)

    statuses["stage6_exclusion"] = CHECK_PASSED
    statuses["execution_unauthorized"] = CHECK_PASSED
    disposition = _derive_disposition(statuses)
    stop = (
        STOP_HUMAN_AUTHORIZATION_REQUIRED
        if disposition == DISPOSITION_READY
        else disposition
    )
    checks = {
        name: {
            "status": statuses[name],
            "matched": statuses[name] == CHECK_PASSED,
        }
        for name in CHECK_NAMES
    }
    identity_payload = {
        "schema_id": SCHEMA_ID,
        "schema_version": SCHEMA_VERSION,
        "artifact_class": ARTIFACT_CLASS,
        "manifest_id": validated["manifest_id"],
        "disposition": disposition,
        "stop": stop,
        "checks": checks,
        "reasons": reasons,
        "limitations": list(LIMITATIONS),
        "non_claims": dict(NON_CLAIMS),
        "truth_verified": False,
        "evidence_admitted": False,
        "execution_authorized": False,
        "restore_authorized": False,
        "weaver_invocation_authorized": False,
        "stage6_entered": False,
        "network_used": False,
        "source_mutated": False,
        "git_mutated": False,
        "copied": False,
        "restored": False,
    }
    result_id = _result_id_from_payload(identity_payload)
    result = {
        **identity_payload,
        "preflight_result_id": result_id,
        "locator": _locator_from_result_id(result_id),
    }
    return validate_portability_preflight_result_v0(result)


def validate_portability_preflight_result_v0(
    result: Mapping[str, Any],
) -> dict[str, Any]:
    """Validate one in-memory Destination Portability Preflight Result v0."""
    mapping = _require_mapping(result, "portability preflight result")
    extra = set(mapping) - _RESULT_ALLOWED_KEYS
    if extra:
        raise PortabilityPreflightError(
            "unsupported preflight result field: " + ", ".join(sorted(extra))
        )
    missing = [key for key in _RESULT_REQUIRED_KEYS if key not in mapping]
    if missing:
        raise PortabilityPreflightError(
            "preflight result missing field: " + ", ".join(missing)
        )
    _reject_true_authority_inflation(mapping)
    _require_const(mapping, "schema_id", SCHEMA_ID)
    _require_const(mapping, "schema_version", SCHEMA_VERSION)
    _require_const(mapping, "artifact_class", ARTIFACT_CLASS)
    for key in _AUTHORITY_FALSE_KEYS:
        _require_const(mapping, key, False)
    result_id = _require_result_id(mapping.get("preflight_result_id"))
    locator = _require_non_empty_string(mapping.get("locator"), "locator")
    if locator != _locator_from_result_id(result_id):
        raise PortabilityPreflightError("locator does not match preflight_result_id")
    manifest_id = _require_non_empty_string(mapping.get("manifest_id"), "manifest_id")
    if not manifest_id.startswith("vpm-v0-"):
        raise PortabilityPreflightError("invalid manifest_id")
    disposition = _require_non_empty_string(mapping.get("disposition"), "disposition")
    if disposition not in ALLOWED_DISPOSITIONS:
        raise PortabilityPreflightError("unsupported portability disposition")
    stop = _require_non_empty_string(mapping.get("stop"), "stop")
    if disposition == DISPOSITION_READY:
        if stop != STOP_HUMAN_AUTHORIZATION_REQUIRED:
            raise PortabilityPreflightError("invalid stop for PORTABILITY_READY")
    elif stop != disposition:
        raise PortabilityPreflightError("invalid stop for portability disposition")
    checks = _normalize_checks(mapping.get("checks"))
    reasons = _require_string_list(mapping.get("reasons"), "reasons")
    limitations = _require_string_list(mapping.get("limitations"), "limitations")
    if limitations != list(LIMITATIONS):
        raise PortabilityPreflightError("limitations mismatch")
    non_claims = _require_mapping(mapping.get("non_claims"), "non_claims")
    if dict(non_claims) != dict(NON_CLAIMS):
        raise PortabilityPreflightError("non_claims mismatch")
    identity_payload = {
        "schema_id": SCHEMA_ID,
        "schema_version": SCHEMA_VERSION,
        "artifact_class": ARTIFACT_CLASS,
        "manifest_id": manifest_id,
        "disposition": disposition,
        "stop": stop,
        "checks": checks,
        "reasons": reasons,
        "limitations": list(LIMITATIONS),
        "non_claims": dict(NON_CLAIMS),
        "truth_verified": False,
        "evidence_admitted": False,
        "execution_authorized": False,
        "restore_authorized": False,
        "weaver_invocation_authorized": False,
        "stage6_entered": False,
        "network_used": False,
        "source_mutated": False,
        "git_mutated": False,
        "copied": False,
        "restored": False,
    }
    expected_id = _result_id_from_payload(identity_payload)
    if result_id != expected_id:
        raise PortabilityPreflightError(
            "preflight_result_id does not match semantic content identity"
        )
    return {
        **identity_payload,
        "preflight_result_id": result_id,
        "locator": locator,
    }


def _normalize_destination_mappings(
    value: Mapping[str, PathLike],
) -> dict[str, Path]:
    mapping = _require_mapping(value, "destination_path_mappings")
    result: dict[str, Path] = {}
    for raw_key, raw_path in mapping.items():
        logical_id = _require_mapping_logical_id(raw_key)
        if logical_id in result:
            raise PortabilityPreflightError("duplicate destination path mapping")
        path = _require_path(raw_path, "destination_path_mapping")
        result[logical_id] = path
    return result


def _normalize_observed_repositories(
    value: Mapping[str, Mapping[str, Any]] | None,
) -> dict[str, dict[str, Any]]:
    if value is None:
        return {}
    mapping = _require_mapping(value, "observed_repositories")
    result: dict[str, dict[str, Any]] = {}
    for raw_key, raw_item in mapping.items():
        logical_id = _require_logical_id(raw_key)
        item = _require_mapping(raw_item, f"observed_repositories.{logical_id}")
        extra = set(item) - (set(_OBSERVED_REPO_REQUIRED_KEYS) | _OBSERVED_REPO_OPTIONAL_KEYS)
        if extra:
            raise PortabilityPreflightError(
                "unsupported observed repository field: " + ", ".join(sorted(extra))
            )
        missing = [key for key in _OBSERVED_REPO_REQUIRED_KEYS if key not in item]
        if missing:
            raise PortabilityPreflightError(
                "observed repository missing field: " + ", ".join(missing)
            )
        exists = _require_bool(item.get("exists"), "exists")
        observed = {
            "exists": exists,
            "commit": item.get("commit"),
            "repository_identity": item.get("repository_identity"),
            "branch": item.get("branch"),
        }
        if exists:
            observed["commit"] = _require_commit_hex(item.get("commit"), "commit")
            observed["repository_identity"] = _require_non_empty_string(
                item.get("repository_identity"), "repository_identity"
            )
            _reject_machine_specific_identity(
                observed["repository_identity"], "repository_identity"
            )
            if observed["branch"] is not None:
                observed["branch"] = _require_non_empty_string(
                    observed["branch"], "branch"
                )
        result[logical_id] = observed
    return result


def _check_path_mapping_semantic_separation(
    manifest: Mapping[str, Any],
    mappings: Mapping[str, Path],
    statuses: dict[str, str],
    reasons: list[str],
) -> None:
    source_by_logical = {
        item["logical_id"]: item.get("source_absolute_path")
        for item in manifest["path_mappings"]
    }
    for logical_id, target in mappings.items():
        source = source_by_logical.get(logical_id)
        if source is None:
            continue
        if _paths_equal(source, target):
            continue
        # Different target is the intended portable case.
        continue
    statuses["path_mapping_semantic_separation"] = CHECK_PASSED


def _check_required_path_mappings(
    manifest: Mapping[str, Any],
    mappings: Mapping[str, Path],
    statuses: dict[str, str],
    reasons: list[str],
) -> None:
    required_ids: list[str] = []
    for repo in manifest["repositories"]:
        if repo["required"]:
            required_ids.append(repo["logical_id"])
    for artifact in manifest["local_artifacts"]:
        if artifact["required"]:
            required_ids.append(artifact["logical_registry_class"])
    for record in manifest["canonical_records"]:
        if record["required"]:
            required_ids.append(record["repository_logical_id"])
    missing = []
    for logical_id in required_ids:
        if logical_id not in mappings:
            missing.append(logical_id)
    if missing:
        statuses["logical_registry_mapping"] = CHECK_HOLD
        for logical_id in _unique_sorted(missing):
            reasons.append(f"path mapping missing: {logical_id}")
        return
    statuses["logical_registry_mapping"] = CHECK_PASSED


def _check_repositories(
    manifest: Mapping[str, Any],
    mappings: Mapping[str, Path],
    observations: Mapping[str, Mapping[str, Any]],
    statuses: dict[str, str],
    reasons: list[str],
) -> None:
    existence = CHECK_PASSED
    identity = CHECK_PASSED
    commit_status = CHECK_PASSED
    for repo in manifest["repositories"]:
        if not repo["required"]:
            continue
        logical_id = repo["logical_id"]
        if logical_id not in mappings:
            existence = _worse(existence, CHECK_HOLD)
            reasons.append(f"required repository path mapping missing: {logical_id}")
            continue
        observed = observations.get(logical_id)
        if observed is None:
            existence = _worse(existence, CHECK_HOLD)
            reasons.append(f"required repository observation missing: {logical_id}")
            continue
        if not observed["exists"]:
            existence = _worse(existence, CHECK_HOLD)
            reasons.append(f"required repository missing: {logical_id}")
            continue
        if observed["repository_identity"] != repo["repository_identity"]:
            identity = _worse(identity, CHECK_REJECT)
            reasons.append(f"repository identity mismatch: {logical_id}")
        if observed["commit"] != repo["commit"]:
            commit_status = _worse(commit_status, CHECK_REJECT)
            reasons.append(f"repository commit pin mismatch: {logical_id}")
    statuses["repository_existence"] = existence
    statuses["repository_identity"] = identity
    statuses["repository_commit_pin"] = commit_status


def _check_artifacts(
    manifest: Mapping[str, Any],
    mappings: Mapping[str, Path],
    statuses: dict[str, str],
    reasons: list[str],
) -> None:
    existence = CHECK_PASSED
    content = CHECK_PASSED
    artifact_id_status = CHECK_PASSED
    schema_status = CHECK_PASSED
    readability = CHECK_PASSED
    byte_identity = CHECK_PASSED
    collision = CHECK_PASSED
    observed_ids: dict[str, dict[str, str]] = {}
    for artifact in manifest["local_artifacts"]:
        registry = artifact["logical_registry_class"]
        relative_path = artifact["relative_path"]
        label = f"{registry}/{relative_path}"
        root = mappings.get(registry)
        if root is None:
            if artifact["required"]:
                existence = _worse(existence, CHECK_HOLD)
                reasons.append(f"required artifact registry mapping missing: {label}")
            continue
        path = root / Path(relative_path)
        if not path.exists() or not path.is_file():
            if artifact["required"]:
                existence = _worse(existence, CHECK_HOLD)
                reasons.append(f"required artifact missing: {label}")
            continue
        try:
            payload = path.read_bytes()
        except OSError:
            if artifact["required"]:
                readability = _worse(readability, CHECK_HOLD)
                reasons.append(f"required artifact unreadable: {label}")
            continue
        digest = hashlib.sha256(payload).hexdigest()
        extracted_id, schema_id, schema_version = _extract_artifact_metadata(payload)
        if digest != artifact["sha256"]:
            content = _worse(content, CHECK_REJECT)
            byte_identity = _worse(byte_identity, CHECK_REJECT)
            reasons.append(f"required artifact SHA-256 mismatch: {label}")
        if artifact["artifact_id"] is not None:
            if extracted_id is None:
                if artifact["required"]:
                    artifact_id_status = _worse(artifact_id_status, CHECK_REJECT)
                    reasons.append(f"artifact ID missing at destination: {label}")
            elif extracted_id != artifact["artifact_id"]:
                artifact_id_status = _worse(artifact_id_status, CHECK_REJECT)
                reasons.append(f"artifact ID mismatch: {label}")
            else:
                previous = observed_ids.get(extracted_id)
                if previous is not None and previous["sha256"] != digest:
                    collision = _worse(collision, CHECK_REJECT)
                    reasons.append(
                        "artifact deterministic ID collision: " + extracted_id
                    )
                observed_ids[extracted_id] = {
                    "sha256": digest,
                    "path": label,
                }
        if artifact["schema_id"] is not None and schema_id != artifact["schema_id"]:
            schema_status = _worse(schema_status, CHECK_REJECT)
            reasons.append(f"artifact schema identity mismatch: {label}")
        if (
            artifact["schema_version"] is not None
            and schema_version != artifact["schema_version"]
        ):
            schema_status = _worse(schema_status, CHECK_REJECT)
            reasons.append(f"artifact schema version mismatch: {label}")
    collision = _worse(
        collision,
        _scan_registry_id_collisions(manifest, mappings, observed_ids, reasons),
    )
    statuses["artifact_existence"] = existence
    statuses["artifact_content_address"] = content
    statuses["artifact_id"] = artifact_id_status
    statuses["artifact_schema"] = schema_status
    statuses["required_file_readability"] = readability
    statuses["artifact_byte_identity"] = byte_identity
    statuses["identity_collision"] = collision


def _scan_registry_id_collisions(
    manifest: Mapping[str, Any],
    mappings: Mapping[str, Path],
    observed_ids: dict[str, dict[str, str]],
    reasons: list[str],
) -> str:
    status = CHECK_PASSED
    scanned: set[Path] = set()
    for artifact in manifest["local_artifacts"]:
        root = mappings.get(artifact["logical_registry_class"])
        if root is None or not root.exists() or not root.is_dir():
            continue
        resolved = root.resolve() if root.exists() else root
        if resolved in scanned:
            continue
        scanned.add(resolved)
        for path in sorted(root.rglob("*")):
            if not path.is_file() or path.suffix.lower() != ".json":
                continue
            try:
                payload = path.read_bytes()
            except OSError:
                continue
            extracted_id, _, _ = _extract_artifact_metadata(payload)
            if not extracted_id:
                continue
            digest = hashlib.sha256(payload).hexdigest()
            previous = observed_ids.get(extracted_id)
            if previous is None:
                observed_ids[extracted_id] = {
                    "sha256": digest,
                    "path": path.as_posix(),
                }
                continue
            if previous["sha256"] != digest:
                status = CHECK_REJECT
                reasons.append(
                    "artifact deterministic ID collision: " + extracted_id
                )
    return status


def _check_canonical_records(
    manifest: Mapping[str, Any],
    mappings: Mapping[str, Path],
    statuses: dict[str, str],
    reasons: list[str],
) -> None:
    status = CHECK_PASSED
    for record in manifest["canonical_records"]:
        if not record["required"]:
            continue
        logical_id = record["repository_logical_id"]
        root = mappings.get(logical_id)
        if root is None:
            status = _worse(status, CHECK_HOLD)
            reasons.append(
                "canonical record repository mapping missing: " + record["logical_id"]
            )
            continue
        path = root / Path(record["relative_path"])
        if not path.is_file():
            status = _worse(status, CHECK_HOLD)
            reasons.append("required canonical record missing: " + record["logical_id"])
            continue
        try:
            path.read_bytes()
        except OSError:
            status = _worse(status, CHECK_HOLD)
            reasons.append(
                "required canonical record unreadable: " + record["logical_id"]
            )
    statuses["canonical_record_existence"] = status


def _extract_artifact_metadata(
    payload: bytes,
) -> tuple[str | None, str | None, str | None]:
    try:
        parsed = json.loads(payload.decode("utf-8"))
    except (UnicodeError, json.JSONDecodeError):
        return None, None, None
    if not isinstance(parsed, Mapping):
        return None, None, None
    artifact_id = None
    for key in _ARTIFACT_ID_KEYS:
        value = parsed.get(key)
        if isinstance(value, str) and value:
            artifact_id = value
            break
    identity = parsed.get("identity")
    if artifact_id is None and isinstance(identity, Mapping):
        nested = identity.get("decision_trace_id")
        if isinstance(nested, str) and nested:
            artifact_id = nested
    schema_id = parsed.get("schema_id")
    if not isinstance(schema_id, str) or schema_id == "":
        schema_id = None
    schema_version = parsed.get("schema_version")
    if schema_version is None:
        normalized_version = None
    elif isinstance(schema_version, bool):
        normalized_version = None
    elif isinstance(schema_version, int):
        normalized_version = str(schema_version)
    elif isinstance(schema_version, str) and schema_version:
        normalized_version = schema_version
    else:
        normalized_version = None
    return artifact_id, schema_id, normalized_version


def _derive_disposition(statuses: Mapping[str, str]) -> str:
    values = [statuses[name] for name in CHECK_NAMES]
    if CHECK_REJECT in values:
        return DISPOSITION_REJECT
    if CHECK_HOLD in values:
        return DISPOSITION_HOLD
    return DISPOSITION_READY


def _worse(current: str, candidate: str) -> str:
    rank = {CHECK_PASSED: 0, CHECK_HOLD: 1, CHECK_REJECT: 2}
    if rank[candidate] > rank[current]:
        return candidate
    return current


def _unique_sorted(values: list[str]) -> list[str]:
    return sorted(set(values))


def _paths_equal(source: str, target: Path) -> bool:
    try:
        return Path(source) == target
    except (OSError, TypeError, ValueError):
        return False


def _normalize_checks(value: Any) -> dict[str, dict[str, Any]]:
    mapping = _require_mapping(value, "checks")
    extra = set(mapping) - set(CHECK_NAMES)
    if extra:
        raise PortabilityPreflightError(
            "unsupported checks field: " + ", ".join(sorted(extra))
        )
    missing = [name for name in CHECK_NAMES if name not in mapping]
    if missing:
        raise PortabilityPreflightError(
            "missing checks field: " + ", ".join(missing)
        )
    return {name: _normalize_check_entry(mapping[name], name) for name in CHECK_NAMES}


def _normalize_check_entry(value: Any, label: str) -> dict[str, Any]:
    mapping = _require_mapping(value, label)
    extra = set(mapping) - set(_CHECK_ENTRY_KEYS)
    if extra:
        raise PortabilityPreflightError(
            f"{label} has unsupported field: " + ", ".join(sorted(extra))
        )
    missing = [key for key in _CHECK_ENTRY_KEYS if key not in mapping]
    if missing:
        raise PortabilityPreflightError(
            f"{label} missing field: " + ", ".join(missing)
        )
    status = _require_non_empty_string(mapping.get("status"), "status")
    if status not in ALLOWED_CHECK_STATUSES:
        raise PortabilityPreflightError(f"unsupported check status: {label}")
    matched = _require_bool(mapping.get("matched"), "matched")
    expected_matched = status == CHECK_PASSED
    if matched is not expected_matched:
        raise PortabilityPreflightError(f"invalid matched flag: {label}")
    return {"status": status, "matched": matched}


def _result_id_from_payload(payload: Mapping[str, Any]) -> str:
    digest = hashlib.sha256(_canonical_json_bytes(payload)).hexdigest()
    return RESULT_ID_PREFIX + digest[:RESULT_ID_DIGEST_LEN]


def _locator_from_result_id(result_id: str) -> str:
    return f"{LOCATOR_SCHEME}:{result_id}"


def _canonical_json_bytes(value: Any) -> bytes:
    blob = json.dumps(
        value,
        ensure_ascii=True,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    )
    return (blob + _JSON_NEWLINE).encode("utf-8")


def _require_mapping(value: Any, label: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise PortabilityPreflightError(f"{label} must be a mapping")
    return value


def _require_const(document: Mapping[str, Any], key: str, expected: Any) -> None:
    actual = document.get(key)
    if expected is True or expected is False:
        if actual is not expected:
            raise PortabilityPreflightError(f"invalid {key}")
        return
    if actual != expected:
        raise PortabilityPreflightError(f"invalid {key}")


def _require_bool(value: Any, label: str) -> bool:
    if value is True or value is False:
        return value
    raise PortabilityPreflightError(f"{label} must be a boolean")


def _require_string_list(value: Any, label: str) -> list[str]:
    if not isinstance(value, list):
        raise PortabilityPreflightError(f"{label} must be a list")
    result: list[str] = []
    for index, item in enumerate(value):
        if not isinstance(item, str) or item == "":
            raise PortabilityPreflightError(
                f"{label}[{index}] must be a non-empty string"
            )
        result.append(item)
    return result


def _require_non_empty_string(value: Any, label: str) -> str:
    if not isinstance(value, str) or value == "":
        raise PortabilityPreflightError(f"{label} must be a non-empty string")
    if any(char in value for char in ("\n", "\r", "\0")):
        raise PortabilityPreflightError(f"{label} contains unsupported characters")
    return value


def _require_logical_id(value: Any) -> str:
    logical_id = _require_non_empty_string(value, "logical_id")
    _reject_machine_specific_identity(logical_id, "logical_id")
    if logical_id[0] not in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
        raise PortabilityPreflightError("invalid logical_id")
    if any(char not in "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_" for char in logical_id):
        raise PortabilityPreflightError("invalid logical_id")
    return logical_id


def _require_mapping_logical_id(value: Any) -> str:
    text = _require_non_empty_string(value, "logical_id")
    _reject_machine_specific_identity(text, "logical_id")
    if text in APPROVED_REGISTRY_CLASSES:
        return text
    return _require_logical_id(text)


def _require_path(value: PathLike, label: str) -> Path:
    if value is None or isinstance(value, (bytes, bytearray)):
        raise PortabilityPreflightError(f"{label} must be a filesystem path")
    try:
        path = Path(value)
    except TypeError as exc:
        raise PortabilityPreflightError(f"{label} must be a filesystem path") from exc
    if not str(path):
        raise PortabilityPreflightError(f"{label} must be a filesystem path")
    if ".." in path.parts:
        raise PortabilityPreflightError(
            f"{label} must not contain path traversal components"
        )
    return path


def _require_commit_hex(value: Any, label: str) -> str:
    commit = _require_non_empty_string(value, label)
    if len(commit) != 40:
        raise PortabilityPreflightError(f"invalid {label}")
    if any(char not in HEX_DIGITS for char in commit):
        raise PortabilityPreflightError(f"invalid {label}")
    return commit


def _require_result_id(value: Any) -> str:
    result_id = _require_non_empty_string(value, "preflight_result_id")
    prefix = RESULT_ID_PREFIX
    if not result_id.startswith(prefix):
        raise PortabilityPreflightError("invalid preflight_result_id")
    digest = result_id[len(prefix) :]
    if len(digest) != RESULT_ID_DIGEST_LEN:
        raise PortabilityPreflightError("invalid preflight_result_id")
    if any(char not in HEX_DIGITS for char in digest):
        raise PortabilityPreflightError("invalid preflight_result_id")
    return result_id


def _reject_machine_specific_identity(value: str, label: str) -> None:
    lowered = value.lower()
    if "\\" in value:
        raise PortabilityPreflightError(
            f"{label} must not contain a machine-specific path"
        )
    if len(value) >= 2 and value[1] == ":" and value[0].isalpha():
        raise PortabilityPreflightError(
            f"{label} must not contain a machine-specific path"
        )
    if lowered.startswith("c:") or "/users/" in lowered or "/home/" in lowered:
        raise PortabilityPreflightError(
            f"{label} must not contain a machine-specific path"
        )


def _reject_true_authority_inflation(extra: Any) -> None:
    found: list[str] = []
    _collect_true_authority_flags(extra, found)
    if found:
        raise PortabilityPreflightError(
            "authority inflation is not authorized: " + ", ".join(sorted(set(found)))
        )


def _collect_true_authority_flags(value: Any, found: list[str]) -> None:
    if isinstance(value, Mapping):
        for key, nested in value.items():
            name = str(key)
            if name in _AUTHORITY_INFLATION_KEYS and nested is True:
                found.append(name)
            _collect_true_authority_flags(nested, found)
    elif isinstance(value, (list, tuple)):
        for nested in value:
            _collect_true_authority_flags(nested, found)
