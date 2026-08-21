"""VECTOR Registry Migration Plan / Preflight v0.

Read-only planning of a possible later schema-version migration.
This callable never writes production artifacts, never overwrites
source bytes, never downgrades, and never auto-migrates.

A production migration writer is not implemented: no target-version
storage convention exists yet, and no production v1 schema is invented.
"""

from __future__ import annotations

import copy
import hashlib
import json
from typing import Any, Mapping, Sequence

from registry_versioning.version_registry_v0 import (
    CLASSIFICATION_CURRENT,
    CLASSIFICATION_FUTURE_UNKNOWN,
    CLASSIFICATION_INCOMPATIBLE,
    CLASSIFICATION_MIGRATION_AVAILABLE,
    CLASSIFICATION_MIGRATION_REQUIRED,
    CLASSIFICATION_SUPPORTED_LEGACY,
    CLASSIFICATION_UNRESOLVED,
    IDENTITY_RECOMPUTE,
    LOSSLESS_ONLY,
    RegistryVersioningError,
    build_registry_version_catalog_v0,
    classify_registry_artifact_version_v0,
    validate_registry_version_catalog_v0,
)

SCHEMA_ID = "vector-registry-migration-plan-v0"
SCHEMA_VERSION = "0"
ARTIFACT_CLASS = "vector_registry_migration_plan"

LOCATOR_SCHEME = "vector-registry-migration-plan-local-v0"
PLAN_ID_PREFIX = "vrmp-v0-"
PLAN_ID_DIGEST_LEN = 32
HEX_DIGITS = frozenset("0123456789abcdef")
SHA256_HEX_LEN = 64

DISPOSITION_NOT_REQUIRED = "MIGRATION_NOT_REQUIRED"
DISPOSITION_READY = "MIGRATION_READY"
DISPOSITION_HOLD = "MIGRATION_HOLD"
DISPOSITION_REJECT = "MIGRATION_REJECT"
ALLOWED_DISPOSITIONS = frozenset(
    {
        DISPOSITION_NOT_REQUIRED,
        DISPOSITION_READY,
        DISPOSITION_HOLD,
        DISPOSITION_REJECT,
    }
)

COLLISION_NONE = "none"
COLLISION_SAME_BYTES = "same_bytes"
COLLISION_DIFFERENT_BYTES = "different_bytes"
ALLOWED_COLLISIONS = frozenset(
    {COLLISION_NONE, COLLISION_SAME_BYTES, COLLISION_DIFFERENT_BYTES}
)

_ARTIFACT_ID_KEYS = (
    "record_id",
    "replay_contract_id",
    "request_id",
    "replay_result_id",
    "package_id",
    "observation_candidate_id",
    "index_id",
    "manifest_id",
    "preflight_result_id",
    "snapshot_id",
    "result_id",
    "artifact_id",
    "catalog_id",
    "plan_id",
    "selection_reference_id",
)

LIMITATIONS = (
    "read-only migration preflight only",
    "old artifact bytes remain immutable",
    "no automatic migration",
    "no production migration writer",
    "no production v1 schema invented",
    "downgrade is not supported",
    "unknown future version fails closed",
    "no evidence admission",
    "no Weaver invocation",
    "no Stage 6",
)

NON_CLAIMS = {
    "preflight_is_not_migration_authorization": True,
    "ready_is_not_execution_authorization": True,
    "does_not_admit_evidence": True,
    "does_not_verify_truth": True,
    "does_not_overwrite_source": True,
    "does_not_delete_source": True,
    "does_not_invoke_weaver": True,
    "does_not_enter_stage6": True,
    "does_not_use_network": True,
    "does_not_mutate_git": True,
}

_PLAN_REQUIRED_KEYS = (
    "schema_id",
    "schema_version",
    "artifact_class",
    "plan_id",
    "locator",
    "disposition",
    "classification",
    "catalog_id",
    "source",
    "target",
    "adapter",
    "collision",
    "reasons",
    "automatic_migration",
    "source_bytes_immutable",
    "source_retained",
    "overwrite",
    "production_migration_executed",
    "downgrade",
    "backup_preserves_source_bytes",
    "migration_creates_new_versioned_bytes",
    "limitations",
    "non_claims",
    "truth_verified",
    "evidence_admitted",
    "execution_authorized",
    "weaver_invocation_authorized",
    "stage6_entered",
    "network_used",
    "source_mutated",
    "git_mutated",
)
_PLAN_ALLOWED_KEYS = frozenset(_PLAN_REQUIRED_KEYS)
_SOURCE_KEYS = (
    "artifact_class",
    "schema_id",
    "schema_version",
    "artifact_id",
    "sha256",
)
_TARGET_KEYS = _SOURCE_KEYS
_ADAPTER_KEYS = (
    "adapter_id",
    "adapter_version",
    "lossy_status",
    "deterministic_transform_id",
)
_COLLISION_KEYS = ("status", "existing_sha256")
_AUTHORITY_FALSE_KEYS = (
    "truth_verified",
    "evidence_admitted",
    "execution_authorized",
    "weaver_invocation_authorized",
    "stage6_entered",
    "network_used",
    "source_mutated",
    "git_mutated",
    "automatic_migration",
    "overwrite",
    "production_migration_executed",
    "downgrade",
)
_AUTHORITY_INFLATION_KEYS = frozenset(
    _AUTHORITY_FALSE_KEYS
    + (
        "truth_claimed",
        "execution_authority_granted",
        "chronicle_mutation_authorized",
        "replay_authorized",
        "replay_executed",
        "restore_authorized",
        "source_deleted",
        "downgrade_supported",
    )
)
_JSON_NEWLINE = "\n"


class RegistryMigrationPreflightError(Exception):
    """Fail-closed error for Registry Migration Plan / Preflight v0."""


def evaluate_registry_migration_preflight_v0(
    artifact: Mapping[str, Any],
    *,
    catalog: Mapping[str, Any] | None = None,
    requested_target_version: Any = None,
    source_bytes: bytes | None = None,
    source_sha256: str | None = None,
    existing_target_artifacts: Sequence[Mapping[str, Any]] | None = None,
    adapter_id: str | None = None,
    auto_migrate: bool = False,
    execute: bool = False,
) -> dict[str, Any]:
    """Evaluate one read-only migration preflight and return a plan.

    Does not write. Does not overwrite source. Does not use the network.
    """
    return build_registry_migration_plan_v0(
        artifact,
        catalog=catalog,
        requested_target_version=requested_target_version,
        source_bytes=source_bytes,
        source_sha256=source_sha256,
        existing_target_artifacts=existing_target_artifacts,
        adapter_id=adapter_id,
        auto_migrate=auto_migrate,
        execute=execute,
    )


def build_registry_migration_plan_v0(
    artifact: Mapping[str, Any],
    *,
    catalog: Mapping[str, Any] | None = None,
    requested_target_version: Any = None,
    source_bytes: bytes | None = None,
    source_sha256: str | None = None,
    existing_target_artifacts: Sequence[Mapping[str, Any]] | None = None,
    adapter_id: str | None = None,
    auto_migrate: bool = False,
    execute: bool = False,
) -> dict[str, Any]:
    """Build one deterministic Migration Plan v0. Never writes."""
    _reject_true_authority_inflation(artifact)
    _reject_true_authority_inflation(catalog)
    _reject_true_authority_inflation(existing_target_artifacts)
    original_artifact = artifact
    document = copy.deepcopy(dict(_require_mapping(artifact, "artifact")))
    if original_artifact is not document and isinstance(original_artifact, dict):
        # deepcopy already isolated the working copy
        pass
    resolved_catalog = (
        validate_registry_version_catalog_v0(catalog)
        if catalog is not None
        else build_registry_version_catalog_v0()
    )
    classification = classify_registry_artifact_version_v0(
        document,
        catalog=resolved_catalog,
        requested_target_version=requested_target_version,
    )
    reasons: list[str] = list(classification["reasons"])
    source_ref = _source_reference(document, source_bytes, source_sha256, reasons)
    adapter = None
    target_ref = None
    collision = {"status": COLLISION_NONE, "existing_sha256": None}
    disposition = DISPOSITION_HOLD

    if auto_migrate is True:
        disposition = DISPOSITION_REJECT
        reasons.append("automatic migration is not authorized")
    elif execute is True:
        disposition = DISPOSITION_REJECT
        reasons.append("production migration writer is not implemented")
    elif classification["classification"] == CLASSIFICATION_UNRESOLVED:
        disposition = DISPOSITION_REJECT
        reasons.append("source artifact version is unresolved")
    elif classification["classification"] == CLASSIFICATION_FUTURE_UNKNOWN:
        disposition = DISPOSITION_REJECT
        reasons.append("unknown future version fails closed")
    elif classification["classification"] == CLASSIFICATION_INCOMPATIBLE:
        disposition = DISPOSITION_REJECT
        reasons.append("unsupported source to target path")
    elif "source hash mismatch" in reasons:
        disposition = DISPOSITION_REJECT
    elif not _source_schema_valid(document, resolved_catalog, reasons):
        disposition = DISPOSITION_REJECT
    elif source_ref["sha256"] is None:
        disposition = DISPOSITION_HOLD
        reasons.append("source content hash is missing")
    elif classification["classification"] == CLASSIFICATION_CURRENT:
        disposition = DISPOSITION_NOT_REQUIRED
        target_ref = dict(source_ref)
    elif classification["classification"] == CLASSIFICATION_SUPPORTED_LEGACY:
        disposition = DISPOSITION_HOLD
        reasons.append("no registered adapter for source to preferred version")
    elif classification["classification"] in {
        CLASSIFICATION_MIGRATION_AVAILABLE,
        CLASSIFICATION_MIGRATION_REQUIRED,
    }:
        adapter = _select_adapter(
            resolved_catalog,
            classification,
            adapter_id,
            reasons,
        )
        if "unknown adapter" in reasons:
            disposition = DISPOSITION_REJECT
        elif adapter is None:
            disposition = DISPOSITION_HOLD
            reasons.append("missing target mapping")
        else:
            try:
                transformed = apply_registry_migration_adapter_v0(
                    document, adapter
                )
            except (RegistryMigrationPreflightError, RegistryVersioningError) as exc:
                disposition = DISPOSITION_REJECT
                reasons.append(str(exc))
            else:
                target_bytes = _canonical_json_bytes(transformed)
                target_ref = {
                    "artifact_class": transformed.get("artifact_class"),
                    "schema_id": transformed.get("schema_id"),
                    "schema_version": _version_token(
                        transformed.get("schema_version")
                    ),
                    "artifact_id": _extract_artifact_id(transformed),
                    "sha256": hashlib.sha256(target_bytes).hexdigest(),
                }
                collision = _collision_status(
                    target_ref, existing_target_artifacts
                )
                if collision["status"] == COLLISION_DIFFERENT_BYTES:
                    disposition = DISPOSITION_REJECT
                    reasons.append(
                        "deterministic target identity collision with different bytes"
                    )
                elif (
                    source_ref["artifact_id"]
                    and target_ref["artifact_id"]
                    and source_ref["artifact_id"] == target_ref["artifact_id"]
                    and source_ref["sha256"] != target_ref["sha256"]
                ):
                    disposition = DISPOSITION_REJECT
                    reasons.append(
                        "deterministic ID reuse across incompatible bytes is not authorized"
                    )
                else:
                    disposition = DISPOSITION_READY
    else:
        disposition = DISPOSITION_REJECT
        reasons.append("migration path is not authorized")

    plan = {
        "schema_id": SCHEMA_ID,
        "schema_version": SCHEMA_VERSION,
        "artifact_class": ARTIFACT_CLASS,
        "disposition": disposition,
        "classification": classification["classification"],
        "catalog_id": resolved_catalog["catalog_id"],
        "source": source_ref,
        "target": target_ref,
        "adapter": None
        if adapter is None
        else {
            "adapter_id": adapter["adapter_id"],
            "adapter_version": adapter["adapter_version"],
            "lossy_status": adapter["lossy_status"],
            "deterministic_transform_id": adapter["deterministic_transform_id"],
        },
        "collision": collision,
        "reasons": reasons,
        "automatic_migration": False,
        "source_bytes_immutable": True,
        "source_retained": True,
        "overwrite": False,
        "production_migration_executed": False,
        "downgrade": False,
        "backup_preserves_source_bytes": True,
        "migration_creates_new_versioned_bytes": True,
        "limitations": list(LIMITATIONS),
        "non_claims": dict(NON_CLAIMS),
        "truth_verified": False,
        "evidence_admitted": False,
        "execution_authorized": False,
        "weaver_invocation_authorized": False,
        "stage6_entered": False,
        "network_used": False,
        "source_mutated": False,
        "git_mutated": False,
    }
    plan_id = _plan_id_from_identity(plan)
    plan["plan_id"] = plan_id
    plan["locator"] = _locator_from_plan_id(plan_id)
    return validate_registry_migration_plan_v0(plan)


def validate_registry_migration_plan_v0(
    plan: Mapping[str, Any],
) -> dict[str, Any]:
    """Validate one in-memory Migration Plan v0. Does not write."""
    mapping = _require_mapping(plan, "migration plan")
    extra = set(mapping) - _PLAN_ALLOWED_KEYS
    if extra:
        raise RegistryMigrationPreflightError(
            "unsupported migration plan field: " + ", ".join(sorted(extra))
        )
    missing = [key for key in _PLAN_REQUIRED_KEYS if key not in mapping]
    if missing:
        raise RegistryMigrationPreflightError(
            "migration plan missing field: " + ", ".join(missing)
        )
    _reject_true_authority_inflation(mapping)
    _require_const(mapping, "schema_id", SCHEMA_ID)
    _require_const(mapping, "schema_version", SCHEMA_VERSION)
    _require_const(mapping, "artifact_class", ARTIFACT_CLASS)
    for key in _AUTHORITY_FALSE_KEYS:
        _require_const(mapping, key, False)
    _require_const(mapping, "source_bytes_immutable", True)
    _require_const(mapping, "source_retained", True)
    _require_const(mapping, "backup_preserves_source_bytes", True)
    _require_const(mapping, "migration_creates_new_versioned_bytes", True)
    disposition = _require_non_empty_string(mapping.get("disposition"), "disposition")
    if disposition not in ALLOWED_DISPOSITIONS:
        raise RegistryMigrationPreflightError("unsupported migration disposition")
    classification = _require_non_empty_string(
        mapping.get("classification"), "classification"
    )
    allowed_classifications = {
        CLASSIFICATION_CURRENT,
        CLASSIFICATION_SUPPORTED_LEGACY,
        CLASSIFICATION_MIGRATION_AVAILABLE,
        CLASSIFICATION_MIGRATION_REQUIRED,
        CLASSIFICATION_FUTURE_UNKNOWN,
        CLASSIFICATION_INCOMPATIBLE,
        CLASSIFICATION_UNRESOLVED,
    }
    if classification not in allowed_classifications:
        raise RegistryMigrationPreflightError("unsupported classification")
    catalog_id = _require_non_empty_string(mapping.get("catalog_id"), "catalog_id")
    if not catalog_id.startswith("vrvr-v0-"):
        raise RegistryMigrationPreflightError("invalid catalog_id")
    source = _normalize_identity_ref(mapping.get("source"), "source")
    target = mapping.get("target")
    if target is not None:
        target = _normalize_identity_ref(target, "target")
    adapter = mapping.get("adapter")
    if adapter is not None:
        adapter = _normalize_adapter_ref(adapter)
    collision = _normalize_collision(mapping.get("collision"))
    reasons = _require_string_list(mapping.get("reasons"), "reasons")
    limitations = _require_string_list(mapping.get("limitations"), "limitations")
    if limitations != list(LIMITATIONS):
        raise RegistryMigrationPreflightError("limitations mismatch")
    non_claims = _require_mapping(mapping.get("non_claims"), "non_claims")
    if dict(non_claims) != dict(NON_CLAIMS):
        raise RegistryMigrationPreflightError("non_claims mismatch")
    identity_payload = {
        "schema_id": SCHEMA_ID,
        "schema_version": SCHEMA_VERSION,
        "artifact_class": ARTIFACT_CLASS,
        "disposition": disposition,
        "classification": classification,
        "catalog_id": catalog_id,
        "source": source,
        "target": target,
        "adapter": adapter,
        "collision": collision,
        "reasons": reasons,
        "automatic_migration": False,
        "source_bytes_immutable": True,
        "source_retained": True,
        "overwrite": False,
        "production_migration_executed": False,
        "downgrade": False,
        "backup_preserves_source_bytes": True,
        "migration_creates_new_versioned_bytes": True,
        "limitations": list(LIMITATIONS),
        "non_claims": dict(NON_CLAIMS),
        "truth_verified": False,
        "evidence_admitted": False,
        "execution_authorized": False,
        "weaver_invocation_authorized": False,
        "stage6_entered": False,
        "network_used": False,
        "source_mutated": False,
        "git_mutated": False,
    }
    plan_id = _require_plan_id(mapping.get("plan_id"))
    locator = _require_non_empty_string(mapping.get("locator"), "locator")
    expected_id = _plan_id_from_identity(identity_payload)
    if plan_id != expected_id:
        raise RegistryMigrationPreflightError(
            "plan_id does not match semantic content identity"
        )
    if locator != _locator_from_plan_id(plan_id):
        raise RegistryMigrationPreflightError("locator does not match plan_id")
    return {**identity_payload, "plan_id": plan_id, "locator": locator}


def apply_registry_migration_adapter_v0(
    source_artifact: Mapping[str, Any],
    adapter: Mapping[str, Any],
) -> dict[str, Any]:
    """Apply one registered lossless adapter in memory. Never writes."""
    source = copy.deepcopy(dict(_require_mapping(source_artifact, "source artifact")))
    spec = _require_mapping(adapter, "adapter")
    if spec.get("lossy_status") != LOSSLESS_ONLY:
        raise RegistryMigrationPreflightError("lossy migration is not authorized in v0")
    if spec.get("identity_recompute_rule") != IDENTITY_RECOMPUTE:
        raise RegistryMigrationPreflightError("unsupported identity_recompute_rule")
    source_schema = _require_non_empty_string(
        spec.get("source_schema_id"), "source_schema_id"
    )
    source_version = _require_non_empty_string(
        spec.get("source_version"), "source_version"
    )
    if source.get("schema_id") != source_schema:
        raise RegistryMigrationPreflightError("adapter source schema mismatch")
    if _version_token(source.get("schema_version")) != source_version:
        raise RegistryMigrationPreflightError("adapter exact source version required")
    required_fields = _require_string_list(
        spec.get("required_fields"), "required_fields"
    )
    forbidden_drops = _require_string_list(
        spec.get("forbidden_field_drops"), "forbidden_field_drops"
    )
    for field in required_fields:
        if field not in source:
            raise RegistryMigrationPreflightError(
                "source artifact missing required field: " + field
            )
    identity_field = _require_non_empty_string(
        spec.get("identity_field"), "identity_field"
    )
    preserved = {
        key: copy.deepcopy(value)
        for key, value in source.items()
        if key
        not in {
            "schema_id",
            "schema_version",
            identity_field,
        }
    }
    target = {
        "schema_id": _require_non_empty_string(
            spec.get("target_schema_id"), "target_schema_id"
        ),
        "schema_version": _require_non_empty_string(
            spec.get("target_version"), "target_version"
        ),
        **preserved,
    }
    for field in forbidden_drops:
        if field not in target:
            raise RegistryMigrationPreflightError(
                "adapter dropped required field: " + field
            )
        if field in source and target.get(field) != source.get(field):
            raise RegistryMigrationPreflightError(
                "adapter mutated preserved field: " + field
            )
    for field in required_fields:
        if field not in target:
            raise RegistryMigrationPreflightError(
                "adapter dropped required field: " + field
            )
    _enforce_authority_invariants(target, spec.get("authority_invariants"))
    identity_payload = {
        "schema_id": target["schema_id"],
        "schema_version": target["schema_version"],
        "artifact_class": target.get("artifact_class"),
        "preserved": {
            key: target[key]
            for key in sorted(preserved)
            if key not in {"truth_verified", "evidence_admitted", "execution_authorized", "stage6_entered"}
        },
    }
    digest = hashlib.sha256(_canonical_json_bytes(identity_payload)).hexdigest()
    prefix_template = _require_non_empty_string(
        spec.get("identity_prefix_template"), "identity_prefix_template"
    )
    prefix = prefix_template.replace("{version}", str(target["schema_version"]))
    target[identity_field] = prefix + digest[:32]
    return target


def _source_reference(
    artifact: Mapping[str, Any],
    source_bytes: bytes | None,
    source_sha256: str | None,
    reasons: list[str],
) -> dict[str, Any]:
    computed = None
    if source_bytes is not None:
        if not isinstance(source_bytes, (bytes, bytearray)):
            raise RegistryMigrationPreflightError("source_bytes must be bytes")
        computed = hashlib.sha256(bytes(source_bytes)).hexdigest()
        canonical = _canonical_json_bytes(artifact)
        if bytes(source_bytes) != canonical and hashlib.sha256(canonical).hexdigest() != computed:
            # Source bytes may be the exact stored file bytes; keep them as identity.
            pass
    declared = source_sha256
    if declared is not None:
        declared = _require_sha256(declared, "source_sha256")
    if computed is not None and declared is not None and computed != declared:
        reasons.append("source hash mismatch")
        digest = None
    else:
        digest = computed or declared
        if digest is None:
            digest = hashlib.sha256(_canonical_json_bytes(artifact)).hexdigest()
    return {
        "artifact_class": artifact.get("artifact_class")
        if isinstance(artifact.get("artifact_class"), str)
        else None,
        "schema_id": artifact.get("schema_id")
        if isinstance(artifact.get("schema_id"), str)
        else None,
        "schema_version": _optional_version_token(artifact.get("schema_version")),
        "artifact_id": _extract_artifact_id(artifact),
        "sha256": digest,
    }


def _source_schema_valid(
    artifact: Mapping[str, Any],
    catalog: Mapping[str, Any],
    reasons: list[str],
) -> bool:
    schema_id = artifact.get("schema_id")
    artifact_class = artifact.get("artifact_class")
    if not isinstance(schema_id, str) or not schema_id:
        reasons.append("invalid source schema")
        return False
    matches = [
        entry
        for entry in catalog["entries"]
        if entry["schema_id"] == schema_id
        and (
            not isinstance(artifact_class, str)
            or not artifact_class
            or entry["artifact_class"] == artifact_class
        )
    ]
    if not matches:
        reasons.append("invalid source schema")
        return False
    return True


def _select_adapter(
    catalog: Mapping[str, Any],
    classification: Mapping[str, Any],
    adapter_id: str | None,
    reasons: list[str],
) -> dict[str, Any] | None:
    schema_id = classification.get("schema_id")
    artifact_class = classification.get("artifact_class")
    source_version = classification.get("observed_version")
    target_version = (
        classification.get("requested_target_version")
        or classification.get("preferred_version")
    )
    entries = [
        entry
        for entry in catalog["entries"]
        if entry["schema_id"] == schema_id
        and entry["artifact_class"] == artifact_class
    ]
    if len(entries) != 1:
        reasons.append("missing target mapping")
        return None
    adapters = list(entries[0]["migration_adapters"])
    if adapter_id is not None:
        named = [item for item in adapters if item["adapter_id"] == adapter_id]
        if not named:
            reasons.append("unknown adapter")
            return None
        adapters = named
    matches = [
        item
        for item in adapters
        if item["source_version"] == source_version
        and item["target_version"] == target_version
        and item["artifact_class"] == artifact_class
    ]
    if len(matches) != 1:
        reasons.append("missing target mapping")
        return None
    return matches[0]


def _collision_status(
    target_ref: Mapping[str, Any],
    existing_target_artifacts: Sequence[Mapping[str, Any]] | None,
) -> dict[str, Any]:
    if not existing_target_artifacts:
        return {"status": COLLISION_NONE, "existing_sha256": None}
    target_id = target_ref.get("artifact_id")
    target_hash = target_ref.get("sha256")
    if not target_id:
        return {"status": COLLISION_NONE, "existing_sha256": None}
    for item in existing_target_artifacts:
        mapping = _require_mapping(item, "existing target artifact")
        existing_id = mapping.get("artifact_id")
        existing_hash = mapping.get("sha256")
        if existing_id != target_id:
            continue
        digest = (
            _require_sha256(existing_hash, "sha256") if existing_hash is not None else None
        )
        if digest == target_hash:
            return {"status": COLLISION_SAME_BYTES, "existing_sha256": digest}
        return {
            "status": COLLISION_DIFFERENT_BYTES,
            "existing_sha256": digest,
        }
    return {"status": COLLISION_NONE, "existing_sha256": None}


def _enforce_authority_invariants(target: Mapping[str, Any], raw: Any) -> None:
    invariants = _require_string_list(raw if raw is not None else [], "authority_invariants")
    for item in invariants:
        if "=" not in item:
            raise RegistryMigrationPreflightError("invalid authority invariant")
        key, expected = item.split("=", 1)
        actual = target.get(key)
        if expected == "false":
            if actual is not False:
                raise RegistryMigrationPreflightError(
                    "authority invariant failed: " + key
                )
            continue
        if expected == "true":
            if actual is not True:
                raise RegistryMigrationPreflightError(
                    "authority invariant failed: " + key
                )
            continue
        if str(actual) != expected:
            raise RegistryMigrationPreflightError("authority invariant failed: " + key)


def _extract_artifact_id(artifact: Mapping[str, Any]) -> str | None:
    for key in _ARTIFACT_ID_KEYS:
        value = artifact.get(key)
        if isinstance(value, str) and value:
            return value
    identity = artifact.get("identity")
    if isinstance(identity, Mapping):
        nested = identity.get("decision_trace_id")
        if isinstance(nested, str) and nested:
            return nested
    return None


def _normalize_identity_ref(value: Any, label: str) -> dict[str, Any]:
    mapping = _require_mapping(value, label)
    extra = set(mapping) - set(_SOURCE_KEYS)
    if extra:
        raise RegistryMigrationPreflightError(
            f"unsupported {label} field: " + ", ".join(sorted(extra))
        )
    missing = [key for key in _SOURCE_KEYS if key not in mapping]
    if missing:
        raise RegistryMigrationPreflightError(
            f"{label} missing field: " + ", ".join(missing)
        )
    sha256 = mapping.get("sha256")
    if sha256 is not None:
        sha256 = _require_sha256(sha256, "sha256")
    artifact_id = mapping.get("artifact_id")
    if artifact_id is not None:
        artifact_id = _require_non_empty_string(artifact_id, "artifact_id")
    artifact_class = mapping.get("artifact_class")
    if artifact_class is not None:
        artifact_class = _require_non_empty_string(artifact_class, "artifact_class")
    schema_id = mapping.get("schema_id")
    if schema_id is not None:
        schema_id = _require_non_empty_string(schema_id, "schema_id")
    schema_version = mapping.get("schema_version")
    if schema_version is not None:
        schema_version = _version_token(schema_version)
    return {
        "artifact_class": artifact_class,
        "schema_id": schema_id,
        "schema_version": schema_version,
        "artifact_id": artifact_id,
        "sha256": sha256,
    }


def _normalize_adapter_ref(value: Any) -> dict[str, Any]:
    mapping = _require_mapping(value, "adapter")
    extra = set(mapping) - set(_ADAPTER_KEYS)
    if extra:
        raise RegistryMigrationPreflightError(
            "unsupported adapter field: " + ", ".join(sorted(extra))
        )
    missing = [key for key in _ADAPTER_KEYS if key not in mapping]
    if missing:
        raise RegistryMigrationPreflightError(
            "adapter missing field: " + ", ".join(missing)
        )
    lossy = _require_non_empty_string(mapping.get("lossy_status"), "lossy_status")
    if lossy != LOSSLESS_ONLY:
        raise RegistryMigrationPreflightError("lossy migration is not authorized in v0")
    return {
        "adapter_id": _require_non_empty_string(mapping.get("adapter_id"), "adapter_id"),
        "adapter_version": _require_non_empty_string(
            mapping.get("adapter_version"), "adapter_version"
        ),
        "lossy_status": LOSSLESS_ONLY,
        "deterministic_transform_id": _require_non_empty_string(
            mapping.get("deterministic_transform_id"),
            "deterministic_transform_id",
        ),
    }


def _normalize_collision(value: Any) -> dict[str, Any]:
    mapping = _require_mapping(value, "collision")
    extra = set(mapping) - set(_COLLISION_KEYS)
    if extra:
        raise RegistryMigrationPreflightError(
            "unsupported collision field: " + ", ".join(sorted(extra))
        )
    missing = [key for key in _COLLISION_KEYS if key not in mapping]
    if missing:
        raise RegistryMigrationPreflightError(
            "collision missing field: " + ", ".join(missing)
        )
    status = _require_non_empty_string(mapping.get("status"), "status")
    if status not in ALLOWED_COLLISIONS:
        raise RegistryMigrationPreflightError("unsupported collision status")
    existing = mapping.get("existing_sha256")
    if existing is not None:
        existing = _require_sha256(existing, "existing_sha256")
    return {"status": status, "existing_sha256": existing}


def _plan_id_from_identity(plan: Mapping[str, Any]) -> str:
    payload = {
        "schema_id": SCHEMA_ID,
        "schema_version": SCHEMA_VERSION,
        "artifact_class": ARTIFACT_CLASS,
        "disposition": plan["disposition"],
        "classification": plan["classification"],
        "catalog_id": plan["catalog_id"],
        "source": plan["source"],
        "target": plan["target"],
        "adapter": plan["adapter"],
        "collision": plan["collision"],
        "reasons": plan["reasons"],
        "automatic_migration": False,
        "source_bytes_immutable": True,
        "source_retained": True,
        "overwrite": False,
        "production_migration_executed": False,
        "downgrade": False,
        "backup_preserves_source_bytes": True,
        "migration_creates_new_versioned_bytes": True,
        "limitations": list(LIMITATIONS),
        "non_claims": dict(NON_CLAIMS),
        "truth_verified": False,
        "evidence_admitted": False,
        "execution_authorized": False,
        "weaver_invocation_authorized": False,
        "stage6_entered": False,
        "network_used": False,
        "source_mutated": False,
        "git_mutated": False,
    }
    digest = hashlib.sha256(_canonical_json_bytes(payload)).hexdigest()
    return PLAN_ID_PREFIX + digest[:PLAN_ID_DIGEST_LEN]


def _locator_from_plan_id(plan_id: str) -> str:
    return f"{LOCATOR_SCHEME}:{plan_id}"


def _canonical_json_bytes(value: Any) -> bytes:
    blob = json.dumps(
        value,
        ensure_ascii=True,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    )
    return (blob + _JSON_NEWLINE).encode("utf-8")


def _version_token(value: Any) -> str:
    if isinstance(value, bool):
        raise RegistryMigrationPreflightError("invalid schema_version")
    if isinstance(value, int):
        if value < 0:
            raise RegistryMigrationPreflightError("invalid schema_version")
        return str(value)
    return _require_non_empty_string(value, "schema_version")


def _optional_version_token(value: Any) -> str | None:
    if value is None:
        return None
    try:
        return _version_token(value)
    except RegistryMigrationPreflightError:
        return None


def _require_mapping(value: Any, label: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise RegistryMigrationPreflightError(f"{label} must be a mapping")
    return value


def _require_const(document: Mapping[str, Any], key: str, expected: Any) -> None:
    actual = document.get(key)
    if expected is True or expected is False:
        if actual is not expected:
            raise RegistryMigrationPreflightError(f"invalid {key}")
        return
    if actual != expected:
        raise RegistryMigrationPreflightError(f"invalid {key}")


def _require_string_list(value: Any, label: str) -> list[str]:
    if not isinstance(value, list):
        raise RegistryMigrationPreflightError(f"{label} must be a list")
    result: list[str] = []
    for index, item in enumerate(value):
        if not isinstance(item, str) or item == "":
            raise RegistryMigrationPreflightError(
                f"{label}[{index}] must be a non-empty string"
            )
        result.append(item)
    return result


def _require_non_empty_string(value: Any, label: str) -> str:
    if not isinstance(value, str) or value == "":
        raise RegistryMigrationPreflightError(f"{label} must be a non-empty string")
    if any(char in value for char in ("\n", "\r", "\0")):
        raise RegistryMigrationPreflightError(f"{label} contains unsupported characters")
    return value


def _require_sha256(value: Any, label: str) -> str:
    digest = _require_non_empty_string(value, label)
    if len(digest) != SHA256_HEX_LEN:
        raise RegistryMigrationPreflightError(f"invalid {label}")
    if any(char not in HEX_DIGITS for char in digest):
        raise RegistryMigrationPreflightError(f"invalid {label}")
    return digest


def _require_plan_id(value: Any) -> str:
    plan_id = _require_non_empty_string(value, "plan_id")
    prefix = PLAN_ID_PREFIX
    if not plan_id.startswith(prefix):
        raise RegistryMigrationPreflightError("invalid plan_id")
    digest = plan_id[len(prefix) :]
    if len(digest) != PLAN_ID_DIGEST_LEN:
        raise RegistryMigrationPreflightError("invalid plan_id")
    if any(char not in HEX_DIGITS for char in digest):
        raise RegistryMigrationPreflightError("invalid plan_id")
    return plan_id


def _reject_true_authority_inflation(extra: Any) -> None:
    found: list[str] = []
    _collect_true_authority_flags(extra, found)
    if found:
        raise RegistryMigrationPreflightError(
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
