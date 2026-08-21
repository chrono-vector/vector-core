"""VECTOR Portability Manifest v0.

Path-independent description of the exact repositories, commits, local
artifact identities, hashes, schemas, and logical registry classes that
define a portable bounded VECTOR state.

Semantic identity is not a machine path. Absolute Windows paths, usernames,
hostnames, and local staging roots may be recorded only as operational
metadata and never enter the deterministic manifest ID.

This is not restore authorization, not execution authorization, not
evidence admission, not Weaver invocation, not replay, and not Stage 6.
"""

from __future__ import annotations

import copy
import errno
import hashlib
import json
import os
from pathlib import Path
from typing import Any, Mapping, Sequence, Union

SCHEMA_ID = "vector-portability-manifest-v0"
SCHEMA_VERSION = "0"
ARTIFACT_CLASS = "vector_portability_manifest"

LOCATOR_SCHEME = "vector-portability-manifest-local-v0"
MANIFEST_ID_PREFIX = "vpm-v0-"
MANIFEST_ID_DIGEST_LEN = 32
HEX_DIGITS = frozenset("0123456789abcdef")
SHA256_HEX_LEN = 64
COMMIT_HEX_LEN = 40

DISPOSITION_DRY_RUN_READY = "DRY_RUN_READY"
DISPOSITION_WRITTEN = "PORTABILITY_MANIFEST_WRITTEN"
DISPOSITION_ALREADY_PRESENT = "ALREADY_PRESENT"
DISPOSITION_OUTPUT_COLLISION = "OUTPUT_COLLISION"

PORTABILITY_CLASS_P1 = "P1"
PORTABILITY_CLASS_P2 = "P2"
PORTABILITY_CLASS_P3 = "P3"
PORTABILITY_CLASS_P4 = "P4"
PORTABILITY_CLASS_P5 = "P5"
PORTABILITY_CLASS_P6 = "P6"
ALLOWED_PORTABILITY_CLASSES = frozenset(
    {
        PORTABILITY_CLASS_P1,
        PORTABILITY_CLASS_P2,
        PORTABILITY_CLASS_P3,
        PORTABILITY_CLASS_P4,
        PORTABILITY_CLASS_P5,
        PORTABILITY_CLASS_P6,
    }
)

AVAILABILITY_DECLARED = "declared"
AVAILABILITY_PRESENT = "present"
AVAILABILITY_MISSING = "missing"
AVAILABILITY_NOT_INSPECTED = "not_inspected"
ALLOWED_AVAILABILITY = frozenset(
    {
        AVAILABILITY_DECLARED,
        AVAILABILITY_PRESENT,
        AVAILABILITY_MISSING,
        AVAILABILITY_NOT_INSPECTED,
    }
)

APPROVED_REGISTRY_CLASSES = frozenset(
    {
        "era_provenance",
        "verification_results",
        "replay_contracts",
        "weaver_handoff_requests",
        "weaver_handoff_packages",
        "replay_results",
        "ig02",
        "human_promotion_review",
    }
)

LOGICAL_ID_PATTERN_CHARS = frozenset("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_")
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
    "semantic identity is not a machine path",
    "read-only description only",
    "no restore authorization",
    "no execution authorization",
    "no Weaver invocation",
    "no evidence admission",
    "no Stage 6",
    "no network",
    "no real migration",
    "human authorization still required after READY preflight",
)

NON_CLAIMS = {
    "manifest_is_not_restore_authorization": True,
    "manifest_is_not_execution_authorization": True,
    "manifest_is_not_evidence_admission": True,
    "manifest_is_not_truth_verification": True,
    "does_not_claim_weaver_authorization": True,
    "does_not_claim_stage6_authority": True,
    "does_not_claim_replay_authorization": True,
    "absolute_path_is_not_semantic_identity": True,
    "destination_ready_is_not_automatic_authorization": True,
    "manifest_is_not_a_migration_bundle": True,
}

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

_MANIFEST_REQUIRED_KEYS = (
    "schema_id",
    "schema_version",
    "artifact_class",
    "manifest_id",
    "locator",
    "repositories",
    "local_artifacts",
    "canonical_records",
    "path_mappings",
    "machine_specific_configuration",
    "exclusions",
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
_MANIFEST_ALLOWED_KEYS = frozenset(_MANIFEST_REQUIRED_KEYS)

_REPOSITORY_REQUIRED_KEYS = (
    "logical_id",
    "repository_identity",
    "commit",
    "branch",
    "portability_class",
    "required",
    "availability_status",
)
_ARTIFACT_REQUIRED_KEYS = (
    "logical_registry_class",
    "relative_path",
    "artifact_id",
    "sha256",
    "schema_id",
    "schema_version",
    "portability_class",
    "required",
    "availability_status",
)
_CANONICAL_REQUIRED_KEYS = (
    "logical_id",
    "repository_logical_id",
    "relative_path",
    "pin",
    "portability_class",
    "required",
    "availability_status",
)
_PATH_MAPPING_REQUIRED_KEYS = (
    "logical_id",
    "source_absolute_path",
)
_MACHINE_CONFIG_REQUIRED_KEYS = (
    "logical_id",
    "configuration_class",
    "portability_class",
    "required",
)
_EXCLUSION_REQUIRED_KEYS = (
    "item",
    "portability_class",
)
_SEMANTIC_REPOSITORY_KEYS = (
    "logical_id",
    "repository_identity",
    "commit",
    "portability_class",
    "required",
)
_SEMANTIC_ARTIFACT_KEYS = (
    "logical_registry_class",
    "relative_path",
    "artifact_id",
    "sha256",
    "schema_id",
    "schema_version",
    "portability_class",
    "required",
)
_SEMANTIC_CANONICAL_KEYS = (
    "logical_id",
    "repository_logical_id",
    "relative_path",
    "pin",
    "portability_class",
    "required",
)
_SEMANTIC_MACHINE_CONFIG_KEYS = (
    "logical_id",
    "configuration_class",
    "portability_class",
    "required",
)
_SEMANTIC_EXCLUSION_KEYS = ("item", "portability_class")
_JSON_NEWLINE = "\n"

PathLike = Union[str, os.PathLike, Path]


class PortabilityManifestError(Exception):
    """Fail-closed error for Portability Manifest v0."""


def build_portability_manifest_v0(
    *,
    repositories: Sequence[Mapping[str, Any]],
    local_artifacts: Sequence[Mapping[str, Any]],
    canonical_records: Sequence[Mapping[str, Any]] | None = None,
    path_mappings: Sequence[Mapping[str, Any]] | None = None,
    machine_specific_configuration: Sequence[Mapping[str, Any]] | None = None,
    exclusions: Sequence[Mapping[str, Any]] | None = None,
    source_roots: Mapping[str, PathLike] | None = None,
) -> dict[str, Any]:
    """Build one deterministic Portability Manifest v0.

    Does not copy files. Does not restore. Does not use the network.
    Does not mutate Git. Absolute source paths never enter the
    deterministic manifest ID.
    """
    _reject_true_authority_inflation(repositories)
    _reject_true_authority_inflation(local_artifacts)
    repos = _normalize_repositories(
        _sorted_mappings(copy.deepcopy(list(repositories)), "logical_id")
    )
    artifacts = _normalize_artifacts(
        _sorted_mappings(
            copy.deepcopy(list(local_artifacts)),
            "logical_registry_class",
            "relative_path",
        )
    )
    records = _normalize_canonical_records(
        _sorted_mappings(copy.deepcopy(list(canonical_records or ())), "logical_id")
    )
    mappings = _normalize_path_mappings(
        _sorted_mappings(copy.deepcopy(list(path_mappings or ())), "logical_id")
    )
    machine_config = _normalize_machine_config(
        _sorted_mappings(
            copy.deepcopy(list(machine_specific_configuration or ())),
            "logical_id",
        )
    )
    excluded = _normalize_exclusions(
        _sorted_mappings(copy.deepcopy(list(exclusions or ())), "item")
    )
    roots = _normalize_source_roots(source_roots)
    if roots:
        _apply_source_availability(artifacts, records, roots)
    _reject_artifact_id_collisions(artifacts)
    manifest = {
        "schema_id": SCHEMA_ID,
        "schema_version": SCHEMA_VERSION,
        "artifact_class": ARTIFACT_CLASS,
        "repositories": repos,
        "local_artifacts": artifacts,
        "canonical_records": records,
        "path_mappings": mappings,
        "machine_specific_configuration": machine_config,
        "exclusions": excluded,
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
    manifest_id = _manifest_id_from_identity(manifest)
    manifest["manifest_id"] = manifest_id
    manifest["locator"] = _locator_from_manifest_id(manifest_id)
    _reject_true_authority_inflation(manifest)
    return validate_portability_manifest_v0(manifest)


def validate_portability_manifest_v0(
    manifest: Mapping[str, Any],
) -> dict[str, Any]:
    """Validate one in-memory Portability Manifest v0. Does not write."""
    document = _require_mapping(manifest, "portability manifest")
    extra = set(document) - _MANIFEST_ALLOWED_KEYS
    if extra:
        raise PortabilityManifestError(
            "unsupported portability manifest field: " + ", ".join(sorted(extra))
        )
    missing = [key for key in _MANIFEST_REQUIRED_KEYS if key not in document]
    if missing:
        raise PortabilityManifestError(
            "portability manifest missing field: " + ", ".join(missing)
        )
    _reject_true_authority_inflation(document)
    _require_const(document, "schema_id", SCHEMA_ID)
    _require_const(document, "schema_version", SCHEMA_VERSION)
    _require_const(document, "artifact_class", ARTIFACT_CLASS)
    for key in _AUTHORITY_FALSE_KEYS:
        _require_const(document, key, False)
    repos = _normalize_repositories(document.get("repositories"))
    artifacts = _normalize_artifacts(document.get("local_artifacts"))
    records = _normalize_canonical_records(document.get("canonical_records"))
    mappings = _normalize_path_mappings(document.get("path_mappings"))
    machine_config = _normalize_machine_config(
        document.get("machine_specific_configuration")
    )
    excluded = _normalize_exclusions(document.get("exclusions"))
    _reject_artifact_id_collisions(artifacts)
    limitations = _require_string_list(document.get("limitations"), "limitations")
    if limitations != list(LIMITATIONS):
        raise PortabilityManifestError("limitations mismatch")
    non_claims = _require_mapping(document.get("non_claims"), "non_claims")
    if dict(non_claims) != dict(NON_CLAIMS):
        raise PortabilityManifestError("non_claims mismatch")
    normalized = {
        "schema_id": SCHEMA_ID,
        "schema_version": SCHEMA_VERSION,
        "artifact_class": ARTIFACT_CLASS,
        "repositories": repos,
        "local_artifacts": artifacts,
        "canonical_records": records,
        "path_mappings": mappings,
        "machine_specific_configuration": machine_config,
        "exclusions": excluded,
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
    manifest_id = _require_manifest_id(document.get("manifest_id"))
    locator = _require_non_empty_string(document.get("locator"), "locator")
    expected_id = _manifest_id_from_identity(normalized)
    if manifest_id != expected_id:
        raise PortabilityManifestError(
            "manifest_id does not match semantic content identity"
        )
    if locator != _locator_from_manifest_id(manifest_id):
        raise PortabilityManifestError("locator does not match manifest_id")
    normalized["manifest_id"] = manifest_id
    normalized["locator"] = locator
    return normalized


def write_portability_manifest_v0(
    manifest: Mapping[str, Any],
    *,
    output_dir: PathLike,
    dry_run: bool = True,
) -> dict[str, Any]:
    """Persist one validated Portability Manifest v0 under an explicit directory.

    Default dry_run=True writes nothing. Different existing bytes are never
    overwritten. This is not a migration bundle and not a restore.
    """
    validated = validate_portability_manifest_v0(manifest)
    dest_dir = _validate_output_dir(output_dir)
    filename = f"{validated['manifest_id']}.json"
    payload = _canonical_json_bytes(validated)
    digest = hashlib.sha256(payload).hexdigest()
    dest = dest_dir / filename
    result_kwargs = {
        "manifest_id": validated["manifest_id"],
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

    dest_dir.mkdir(parents=True, exist_ok=True)
    existing = _existing_dest_disposition(dest, payload)
    if existing is not None:
        return _write_result(disposition=existing, dry_run=False, **result_kwargs)

    temp_path = dest_dir / f".{filename}.partial"
    try:
        _write_temp_payload(temp_path, payload)
        existing = _existing_dest_disposition(dest, payload)
        if existing is not None:
            _unlink_quietly(temp_path)
            return _write_result(
                disposition=existing, dry_run=False, **result_kwargs
            )
        try:
            _publish_exclusive(temp_path, dest)
        except FileExistsError:
            _unlink_quietly(temp_path)
            existing = _existing_dest_disposition(dest, payload)
            if existing is None:
                return _write_result(
                    disposition=DISPOSITION_OUTPUT_COLLISION,
                    dry_run=False,
                    **result_kwargs,
                )
            return _write_result(
                disposition=existing, dry_run=False, **result_kwargs
            )
    except Exception:
        _unlink_quietly(temp_path)
        raise
    return _write_result(
        disposition=DISPOSITION_WRITTEN, dry_run=False, **result_kwargs
    )


def semantic_identity_payload_v0(manifest: Mapping[str, Any]) -> dict[str, Any]:
    """Return the path-independent identity payload used for manifest_id."""
    document = _require_mapping(manifest, "portability manifest")
    return {
        "schema_id": SCHEMA_ID,
        "schema_version": SCHEMA_VERSION,
        "artifact_class": ARTIFACT_CLASS,
        "repositories": [
            {key: repo[key] for key in _SEMANTIC_REPOSITORY_KEYS}
            for repo in document.get("repositories", ())
        ],
        "local_artifacts": [
            {key: item[key] for key in _SEMANTIC_ARTIFACT_KEYS}
            for item in document.get("local_artifacts", ())
        ],
        "canonical_records": [
            {key: item[key] for key in _SEMANTIC_CANONICAL_KEYS}
            for item in document.get("canonical_records", ())
        ],
        "machine_specific_configuration": [
            {key: item[key] for key in _SEMANTIC_MACHINE_CONFIG_KEYS}
            for item in document.get("machine_specific_configuration", ())
        ],
        "exclusions": [
            {key: item[key] for key in _SEMANTIC_EXCLUSION_KEYS}
            for item in document.get("exclusions", ())
        ],
        "limitations": list(LIMITATIONS),
        "non_claims": dict(NON_CLAIMS),
    }


def _normalize_repositories(value: Any) -> list[dict[str, Any]]:
    if not isinstance(value, list):
        raise PortabilityManifestError("repositories must be a list")
    entries: list[dict[str, Any]] = []
    seen: set[str] = set()
    for index, item in enumerate(value):
        entry = _require_mapping(item, f"repositories[{index}]")
        extra = set(entry) - frozenset(_REPOSITORY_REQUIRED_KEYS)
        if extra:
            raise PortabilityManifestError(
                "unsupported repository field: " + ", ".join(sorted(extra))
            )
        missing = [key for key in _REPOSITORY_REQUIRED_KEYS if key not in entry]
        if missing:
            raise PortabilityManifestError(
                "repository missing field: " + ", ".join(missing)
            )
        logical_id = _require_logical_id(entry.get("logical_id"))
        if logical_id in seen:
            raise PortabilityManifestError("duplicate repository logical_id")
        seen.add(logical_id)
        portability_class = _require_portability_class(entry.get("portability_class"))
        required = _require_bool(entry.get("required"), "required")
        if required and portability_class not in {PORTABILITY_CLASS_P1}:
            raise PortabilityManifestError(
                "required repository must be portability class P1"
            )
        if (not required) and portability_class == PORTABILITY_CLASS_P1:
            raise PortabilityManifestError("P1 repository must be required")
        normalized = {
            "logical_id": logical_id,
            "repository_identity": _require_repository_identity(
                entry.get("repository_identity")
            ),
            "commit": _require_commit_hex(entry.get("commit"), "commit"),
            "branch": _optional_string(entry.get("branch"), "branch"),
            "portability_class": portability_class,
            "required": required,
            "availability_status": _require_availability(
                entry.get("availability_status")
            ),
        }
        entries.append(normalized)
    expected = sorted(entries, key=lambda item: item["logical_id"])
    if entries != expected:
        raise PortabilityManifestError("repositories are not in deterministic order")
    return entries


def _normalize_artifacts(value: Any) -> list[dict[str, Any]]:
    if not isinstance(value, list):
        raise PortabilityManifestError("local_artifacts must be a list")
    entries: list[dict[str, Any]] = []
    seen: set[tuple[str, str]] = set()
    for index, item in enumerate(value):
        entry = _require_mapping(item, f"local_artifacts[{index}]")
        extra = set(entry) - frozenset(_ARTIFACT_REQUIRED_KEYS)
        if extra:
            raise PortabilityManifestError(
                "unsupported local artifact field: " + ", ".join(sorted(extra))
            )
        missing = [key for key in _ARTIFACT_REQUIRED_KEYS if key not in entry]
        if missing:
            raise PortabilityManifestError(
                "local artifact missing field: " + ", ".join(missing)
            )
        registry = _require_registry_class(entry.get("logical_registry_class"))
        relative_path = _require_relative_path(entry.get("relative_path"))
        key = (registry, relative_path)
        if key in seen:
            raise PortabilityManifestError("duplicate local artifact path")
        seen.add(key)
        portability_class = _require_portability_class(entry.get("portability_class"))
        required = _require_bool(entry.get("required"), "required")
        if required and portability_class not in {PORTABILITY_CLASS_P2}:
            raise PortabilityManifestError(
                "required local artifact must be portability class P2"
            )
        normalized = {
            "logical_registry_class": registry,
            "relative_path": relative_path,
            "artifact_id": _optional_string(entry.get("artifact_id"), "artifact_id"),
            "sha256": _require_sha256(entry.get("sha256"), "sha256"),
            "schema_id": _optional_string(entry.get("schema_id"), "schema_id"),
            "schema_version": _optional_schema_version(entry.get("schema_version")),
            "portability_class": portability_class,
            "required": required,
            "availability_status": _require_availability(
                entry.get("availability_status")
            ),
        }
        entries.append(normalized)
    expected = sorted(
        entries,
        key=lambda item: (item["logical_registry_class"], item["relative_path"]),
    )
    if entries != expected:
        raise PortabilityManifestError(
            "local_artifacts are not in deterministic order"
        )
    return entries


def _normalize_canonical_records(value: Any) -> list[dict[str, Any]]:
    if not isinstance(value, list):
        raise PortabilityManifestError("canonical_records must be a list")
    entries: list[dict[str, Any]] = []
    seen: set[str] = set()
    for index, item in enumerate(value):
        entry = _require_mapping(item, f"canonical_records[{index}]")
        extra = set(entry) - frozenset(_CANONICAL_REQUIRED_KEYS)
        if extra:
            raise PortabilityManifestError(
                "unsupported canonical record field: " + ", ".join(sorted(extra))
            )
        missing = [key for key in _CANONICAL_REQUIRED_KEYS if key not in entry]
        if missing:
            raise PortabilityManifestError(
                "canonical record missing field: " + ", ".join(missing)
            )
        logical_id = _require_logical_id(entry.get("logical_id"))
        if logical_id in seen:
            raise PortabilityManifestError("duplicate canonical record logical_id")
        seen.add(logical_id)
        portability_class = _require_portability_class(entry.get("portability_class"))
        required = _require_bool(entry.get("required"), "required")
        if required and portability_class not in {PORTABILITY_CLASS_P3}:
            raise PortabilityManifestError(
                "required canonical record must be portability class P3"
            )
        pin = _require_non_empty_string(entry.get("pin"), "pin")
        _reject_machine_specific_identity(pin, "pin")
        normalized = {
            "logical_id": logical_id,
            "repository_logical_id": _require_logical_id(
                entry.get("repository_logical_id")
            ),
            "relative_path": _require_relative_path(entry.get("relative_path")),
            "pin": pin,
            "portability_class": portability_class,
            "required": required,
            "availability_status": _require_availability(
                entry.get("availability_status")
            ),
        }
        entries.append(normalized)
    expected = sorted(entries, key=lambda item: item["logical_id"])
    if entries != expected:
        raise PortabilityManifestError(
            "canonical_records are not in deterministic order"
        )
    return entries


def _normalize_path_mappings(value: Any) -> list[dict[str, Any]]:
    if not isinstance(value, list):
        raise PortabilityManifestError("path_mappings must be a list")
    entries: list[dict[str, Any]] = []
    seen: set[str] = set()
    for index, item in enumerate(value):
        entry = _require_mapping(item, f"path_mappings[{index}]")
        extra = set(entry) - frozenset(_PATH_MAPPING_REQUIRED_KEYS)
        if extra:
            raise PortabilityManifestError(
                "unsupported path mapping field: " + ", ".join(sorted(extra))
            )
        missing = [key for key in _PATH_MAPPING_REQUIRED_KEYS if key not in entry]
        if missing:
            raise PortabilityManifestError(
                "path mapping missing field: " + ", ".join(missing)
            )
        logical_id = _require_mapping_logical_id(entry.get("logical_id"))
        if logical_id in seen:
            raise PortabilityManifestError("duplicate path mapping logical_id")
        seen.add(logical_id)
        source = entry.get("source_absolute_path")
        if source is not None:
            source = _require_non_empty_string(source, "source_absolute_path")
        entries.append(
            {
                "logical_id": logical_id,
                "source_absolute_path": source,
            }
        )
    expected = sorted(entries, key=lambda item: item["logical_id"])
    if entries != expected:
        raise PortabilityManifestError("path_mappings are not in deterministic order")
    return entries


def _normalize_machine_config(value: Any) -> list[dict[str, Any]]:
    if not isinstance(value, list):
        raise PortabilityManifestError(
            "machine_specific_configuration must be a list"
        )
    entries: list[dict[str, Any]] = []
    seen: set[str] = set()
    for index, item in enumerate(value):
        entry = _require_mapping(item, f"machine_specific_configuration[{index}]")
        extra = set(entry) - frozenset(_MACHINE_CONFIG_REQUIRED_KEYS)
        if extra:
            raise PortabilityManifestError(
                "unsupported machine-specific configuration field: "
                + ", ".join(sorted(extra))
            )
        missing = [key for key in _MACHINE_CONFIG_REQUIRED_KEYS if key not in entry]
        if missing:
            raise PortabilityManifestError(
                "machine-specific configuration missing field: " + ", ".join(missing)
            )
        logical_id = _require_logical_id(entry.get("logical_id"))
        if logical_id in seen:
            raise PortabilityManifestError(
                "duplicate machine-specific configuration logical_id"
            )
        seen.add(logical_id)
        portability_class = _require_portability_class(entry.get("portability_class"))
        if portability_class != PORTABILITY_CLASS_P5:
            raise PortabilityManifestError(
                "machine-specific configuration must be portability class P5"
            )
        required = _require_bool(entry.get("required"), "required")
        if required:
            raise PortabilityManifestError(
                "machine-specific configuration must not be semantically required"
            )
        entries.append(
            {
                "logical_id": logical_id,
                "configuration_class": _require_non_empty_string(
                    entry.get("configuration_class"), "configuration_class"
                ),
                "portability_class": PORTABILITY_CLASS_P5,
                "required": False,
            }
        )
    expected = sorted(entries, key=lambda item: item["logical_id"])
    if entries != expected:
        raise PortabilityManifestError(
            "machine_specific_configuration is not in deterministic order"
        )
    return entries


def _normalize_exclusions(value: Any) -> list[dict[str, Any]]:
    if not isinstance(value, list):
        raise PortabilityManifestError("exclusions must be a list")
    entries: list[dict[str, Any]] = []
    seen: set[str] = set()
    for index, item in enumerate(value):
        entry = _require_mapping(item, f"exclusions[{index}]")
        extra = set(entry) - frozenset(_EXCLUSION_REQUIRED_KEYS)
        if extra:
            raise PortabilityManifestError(
                "unsupported exclusion field: " + ", ".join(sorted(extra))
            )
        missing = [key for key in _EXCLUSION_REQUIRED_KEYS if key not in entry]
        if missing:
            raise PortabilityManifestError(
                "exclusion missing field: " + ", ".join(missing)
            )
        name = _require_non_empty_string(entry.get("item"), "item")
        _reject_machine_specific_identity(name, "item")
        if name in seen:
            raise PortabilityManifestError("duplicate exclusion item")
        seen.add(name)
        portability_class = _require_portability_class(entry.get("portability_class"))
        if portability_class != PORTABILITY_CLASS_P6:
            raise PortabilityManifestError("exclusion must be portability class P6")
        entries.append({"item": name, "portability_class": PORTABILITY_CLASS_P6})
    expected = sorted(entries, key=lambda item: item["item"])
    if entries != expected:
        raise PortabilityManifestError("exclusions are not in deterministic order")
    return entries


def _sorted_mappings(
    values: list[Any], *keys: str
) -> list[Any]:
    def sort_key(item: Any) -> tuple[str, ...]:
        if not isinstance(item, Mapping):
            return tuple("" for _ in keys)
        return tuple(str(item.get(key) or "") for key in keys)

    return sorted(values, key=sort_key)


def _normalize_source_roots(
    source_roots: Mapping[str, PathLike] | None,
) -> dict[str, Path]:
    if source_roots is None:
        return {}
    mapping = _require_mapping(source_roots, "source_roots")
    roots: dict[str, Path] = {}
    for raw_key, raw_path in mapping.items():
        logical_id = _require_mapping_logical_id(raw_key)
        path = _require_path(raw_path, "source_root")
        roots[logical_id] = path
    return roots


def _apply_source_availability(
    artifacts: list[dict[str, Any]],
    records: list[dict[str, Any]],
    roots: Mapping[str, Path],
) -> None:
    for artifact in artifacts:
        root = roots.get(artifact["logical_registry_class"])
        if root is None:
            artifact["availability_status"] = AVAILABILITY_NOT_INSPECTED
            continue
        path = root / Path(artifact["relative_path"])
        if not path.is_file():
            artifact["availability_status"] = AVAILABILITY_MISSING
            continue
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest != artifact["sha256"]:
            raise PortabilityManifestError(
                "source artifact SHA-256 does not match declared identity: "
                + artifact["relative_path"]
            )
        artifact["availability_status"] = AVAILABILITY_PRESENT
    for record in records:
        root = roots.get(record["repository_logical_id"])
        if root is None:
            record["availability_status"] = AVAILABILITY_NOT_INSPECTED
            continue
        path = root / Path(record["relative_path"])
        record["availability_status"] = (
            AVAILABILITY_PRESENT if path.is_file() else AVAILABILITY_MISSING
        )


def _reject_artifact_id_collisions(artifacts: Sequence[Mapping[str, Any]]) -> None:
    seen: dict[str, str] = {}
    for artifact in artifacts:
        artifact_id = artifact.get("artifact_id")
        if not artifact_id:
            continue
        digest = artifact["sha256"]
        previous = seen.get(artifact_id)
        if previous is not None and previous != digest:
            raise PortabilityManifestError(
                "artifact deterministic ID collision: " + artifact_id
            )
        seen[artifact_id] = digest


def _manifest_id_from_identity(manifest: Mapping[str, Any]) -> str:
    digest = hashlib.sha256(
        _canonical_json_bytes(semantic_identity_payload_v0(manifest))
    ).hexdigest()
    return MANIFEST_ID_PREFIX + digest[:MANIFEST_ID_DIGEST_LEN]


def _locator_from_manifest_id(manifest_id: str) -> str:
    return f"{LOCATOR_SCHEME}:{manifest_id}"


def _write_result(
    *,
    disposition: str,
    dry_run: bool,
    manifest_id: str,
    locator: str,
    filename: str,
    target_path: str,
    content_sha256: str,
    bytes_length: int,
) -> dict[str, Any]:
    return {
        "disposition": disposition,
        "dry_run": dry_run,
        "manifest_id": manifest_id,
        "locator": locator,
        "filename": filename,
        "target_path": target_path,
        "content_sha256": content_sha256,
        "bytes_length": bytes_length,
        "copied": False,
        "restored": False,
        "truth_verified": False,
        "evidence_admitted": False,
        "execution_authorized": False,
        "restore_authorized": False,
        "weaver_invocation_authorized": False,
        "stage6_entered": False,
        "network_used": False,
        "source_mutated": False,
        "git_mutated": False,
    }


def _existing_dest_disposition(dest: Path, payload: bytes) -> str | None:
    if not dest.exists():
        return None
    if dest.is_dir():
        return DISPOSITION_OUTPUT_COLLISION
    try:
        existing = dest.read_bytes()
    except OSError:
        return DISPOSITION_OUTPUT_COLLISION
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
    os.rename(temp_path, dest_path)


def _unlink_quietly(path: Path) -> None:
    try:
        path.unlink()
    except FileNotFoundError:
        return
    except OSError:
        return


def _validate_output_dir(value: PathLike) -> Path:
    path = _require_path(value, "output_dir")
    if path.exists() and path.is_file():
        raise PortabilityManifestError("output_dir must be a directory, not a file")
    if path.name == ".git" or ".git" in path.parts:
        raise PortabilityManifestError("output_dir must not include .git")
    return path


def _require_path(value: PathLike, label: str) -> Path:
    if value is None or isinstance(value, (bytes, bytearray)):
        raise PortabilityManifestError(f"{label} must be a filesystem path")
    try:
        path = Path(value)
    except TypeError as exc:
        raise PortabilityManifestError(f"{label} must be a filesystem path") from exc
    if not str(path):
        raise PortabilityManifestError(f"{label} must be a filesystem path")
    if ".." in path.parts:
        raise PortabilityManifestError(
            f"{label} must not contain path traversal components"
        )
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


def _require_mapping(value: Any, label: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise PortabilityManifestError(f"{label} must be a mapping")
    return value


def _require_const(document: Mapping[str, Any], key: str, expected: Any) -> None:
    actual = document.get(key)
    if expected is True or expected is False:
        if actual is not expected:
            raise PortabilityManifestError(f"invalid {key}")
        return
    if actual != expected:
        raise PortabilityManifestError(f"invalid {key}")


def _require_bool(value: Any, label: str) -> bool:
    if value is True or value is False:
        return value
    raise PortabilityManifestError(f"{label} must be a boolean")


def _require_string_list(value: Any, label: str) -> list[str]:
    if not isinstance(value, list):
        raise PortabilityManifestError(f"{label} must be a list")
    result: list[str] = []
    for index, item in enumerate(value):
        if not isinstance(item, str) or item == "":
            raise PortabilityManifestError(
                f"{label}[{index}] must be a non-empty string"
            )
        result.append(item)
    return result


def _require_non_empty_string(value: Any, label: str) -> str:
    if not isinstance(value, str) or value == "":
        raise PortabilityManifestError(f"{label} must be a non-empty string")
    if any(char in value for char in ("\n", "\r", "\0")):
        raise PortabilityManifestError(f"{label} contains unsupported characters")
    return value


def _optional_string(value: Any, label: str) -> str | None:
    if value is None:
        return None
    return _require_non_empty_string(value, label)


def _optional_schema_version(value: Any) -> str | None:
    if value is None:
        return None
    if isinstance(value, bool):
        raise PortabilityManifestError("invalid schema_version")
    if isinstance(value, int):
        if value < 0:
            raise PortabilityManifestError("invalid schema_version")
        return str(value)
    return _require_non_empty_string(value, "schema_version")


def _require_logical_id(value: Any) -> str:
    logical_id = _require_non_empty_string(value, "logical_id")
    _reject_machine_specific_identity(logical_id, "logical_id")
    if logical_id[0] not in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
        raise PortabilityManifestError("invalid logical_id")
    if any(char not in LOGICAL_ID_PATTERN_CHARS for char in logical_id):
        raise PortabilityManifestError("invalid logical_id")
    return logical_id


def _require_mapping_logical_id(value: Any) -> str:
    text = _require_non_empty_string(value, "logical_id")
    _reject_machine_specific_identity(text, "logical_id")
    if text in APPROVED_REGISTRY_CLASSES:
        return text
    return _require_logical_id(text)


def _require_registry_class(value: Any) -> str:
    registry = _require_non_empty_string(value, "logical_registry_class")
    if registry not in APPROVED_REGISTRY_CLASSES:
        raise PortabilityManifestError(
            "logical_registry_class is not an approved VECTOR local registry class"
        )
    return registry


def _require_repository_identity(value: Any) -> str:
    identity = _require_non_empty_string(value, "repository_identity")
    _reject_machine_specific_identity(identity, "repository_identity")
    return identity


def _require_portability_class(value: Any) -> str:
    name = _require_non_empty_string(value, "portability_class")
    if name not in ALLOWED_PORTABILITY_CLASSES:
        raise PortabilityManifestError("unsupported portability_class")
    return name


def _require_availability(value: Any) -> str:
    status = _require_non_empty_string(value, "availability_status")
    if status not in ALLOWED_AVAILABILITY:
        raise PortabilityManifestError("unsupported availability_status")
    return status


def _require_commit_hex(value: Any, label: str) -> str:
    commit = _require_non_empty_string(value, label)
    if len(commit) != COMMIT_HEX_LEN:
        raise PortabilityManifestError(f"invalid {label}")
    if any(char not in HEX_DIGITS for char in commit):
        raise PortabilityManifestError(f"invalid {label}")
    return commit


def _require_sha256(value: Any, label: str) -> str:
    digest = _require_non_empty_string(value, label)
    if len(digest) != SHA256_HEX_LEN:
        raise PortabilityManifestError(f"invalid {label}")
    if any(char not in HEX_DIGITS for char in digest):
        raise PortabilityManifestError(f"invalid {label}")
    return digest


def _require_manifest_id(value: Any) -> str:
    manifest_id = _require_non_empty_string(value, "manifest_id")
    prefix = MANIFEST_ID_PREFIX
    if not manifest_id.startswith(prefix):
        raise PortabilityManifestError("invalid manifest_id")
    digest = manifest_id[len(prefix) :]
    if len(digest) != MANIFEST_ID_DIGEST_LEN:
        raise PortabilityManifestError("invalid manifest_id")
    if any(char not in HEX_DIGITS for char in digest):
        raise PortabilityManifestError("invalid manifest_id")
    return manifest_id


def _require_relative_path(value: Any) -> str:
    relative_path = _require_non_empty_string(value, "relative_path")
    _reject_machine_specific_identity(relative_path, "relative_path")
    if relative_path.startswith("/") or relative_path.startswith("\\"):
        raise PortabilityManifestError("relative_path must not be absolute")
    if "\\" in relative_path:
        raise PortabilityManifestError("relative_path must use posix separators")
    if relative_path != Path(relative_path).as_posix():
        raise PortabilityManifestError("relative_path is not normalized")
    parts = Path(relative_path).parts
    if any(part in (".", "..") for part in parts):
        raise PortabilityManifestError("relative_path must not contain traversal")
    return relative_path


def _reject_machine_specific_identity(value: str, label: str) -> None:
    lowered = value.lower()
    if "\\" in value:
        raise PortabilityManifestError(
            f"{label} must not contain a machine-specific path"
        )
    if len(value) >= 2 and value[1] == ":" and value[0].isalpha():
        raise PortabilityManifestError(
            f"{label} must not contain a machine-specific path"
        )
    if lowered.startswith("c:") or "/users/" in lowered or "/home/" in lowered:
        raise PortabilityManifestError(
            f"{label} must not contain a machine-specific path"
        )


def _reject_true_authority_inflation(extra: Any) -> None:
    found: list[str] = []
    _collect_true_authority_flags(extra, found)
    if found:
        raise PortabilityManifestError(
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
