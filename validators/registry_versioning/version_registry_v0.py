"""VECTOR Registry Version Catalog v0.

Deterministic catalog of currently accepted local artifact schema
identities and versions. Classification is read-only. Unknown future
versions fail closed. Downgrade is not supported. No production v1
schemas are invented here.
"""

from __future__ import annotations

import copy
import hashlib
import json
from typing import Any, Mapping, Sequence

SCHEMA_ID = "vector-registry-version-registry-v0"
SCHEMA_VERSION = "0"
ARTIFACT_CLASS = "vector_registry_version_catalog"

LOCATOR_SCHEME = "vector-registry-version-registry-local-v0"
CATALOG_ID_PREFIX = "vrvr-v0-"
CATALOG_ID_DIGEST_LEN = 32
HEX_DIGITS = frozenset("0123456789abcdef")

CLASSIFICATION_CURRENT = "VERSION_CURRENT"
CLASSIFICATION_SUPPORTED_LEGACY = "VERSION_SUPPORTED_LEGACY"
CLASSIFICATION_MIGRATION_AVAILABLE = "VERSION_MIGRATION_AVAILABLE"
CLASSIFICATION_MIGRATION_REQUIRED = "VERSION_MIGRATION_REQUIRED"
CLASSIFICATION_FUTURE_UNKNOWN = "VERSION_FUTURE_UNKNOWN"
CLASSIFICATION_INCOMPATIBLE = "VERSION_INCOMPATIBLE"
CLASSIFICATION_UNRESOLVED = "VERSION_UNRESOLVED"
ALLOWED_CLASSIFICATIONS = frozenset(
    {
        CLASSIFICATION_CURRENT,
        CLASSIFICATION_SUPPORTED_LEGACY,
        CLASSIFICATION_MIGRATION_AVAILABLE,
        CLASSIFICATION_MIGRATION_REQUIRED,
        CLASSIFICATION_FUTURE_UNKNOWN,
        CLASSIFICATION_INCOMPATIBLE,
        CLASSIFICATION_UNRESOLVED,
    }
)

VERSION_STATUS_PREFERRED = "preferred"
VERSION_STATUS_LEGACY = "legacy"
ALLOWED_VERSION_STATUSES = frozenset(
    {VERSION_STATUS_PREFERRED, VERSION_STATUS_LEGACY}
)
ENCODING_STRING = "string"
ENCODING_INTEGER = "integer"
ALLOWED_ENCODINGS = frozenset({ENCODING_STRING, ENCODING_INTEGER})
READ_EXACT = "EXACT_VERSION_ONLY"
READ_LEGACY = "SUPPORTED_LEGACY_READ"
ALLOWED_READ_COMPAT = frozenset({READ_EXACT, READ_LEGACY})
WRITE_PREFERRED = "PREFERRED_VERSION_ONLY"
ALLOWED_WRITE_COMPAT = frozenset({WRITE_PREFERRED})
DIRECTION_NONE = "NONE"
DIRECTION_FORWARD_ONLY = "FORWARD_ONLY"
ALLOWED_DIRECTIONS = frozenset({DIRECTION_NONE, DIRECTION_FORWARD_ONLY})
UNKNOWN_FAIL_CLOSED = "FAIL_CLOSED"
LOSSLESS_ONLY = "LOSSLESS_ONLY"
IDENTITY_RECOMPUTE = "content_addressed_target_version"

LIMITATIONS = (
    "read-only version catalog and classification",
    "old artifact bytes remain immutable",
    "unknown future version fails closed",
    "downgrade is not supported",
    "no automatic migration",
    "no production v1 schema invented",
    "no production migration writer",
    "no evidence admission",
    "no Weaver invocation",
    "no Stage 6",
)

NON_CLAIMS = {
    "catalog_is_not_migration_authorization": True,
    "classification_is_not_execution_authorization": True,
    "schema_valid_is_not_truth": True,
    "migration_success_is_not_evidence_admission": True,
    "version_compatibility_is_not_execution_authorization": True,
    "does_not_claim_weaver_authorization": True,
    "does_not_claim_stage6_authority": True,
    "does_not_overwrite_source_bytes": True,
    "does_not_invent_production_v1": True,
    "absolute_path_is_not_semantic_identity": True,
}

_AUTHORITY_FALSE_KEYS = (
    "truth_verified",
    "evidence_admitted",
    "execution_authorized",
    "weaver_invocation_authorized",
    "stage6_entered",
    "network_used",
    "source_mutated",
    "git_mutated",
    "production_migration_executed",
    "automatic_migration",
    "downgrade_supported",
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
        "overwrite",
    )
)

_CATALOG_REQUIRED_KEYS = (
    "schema_id",
    "schema_version",
    "artifact_class",
    "catalog_id",
    "locator",
    "entries",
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
    "production_migration_executed",
    "automatic_migration",
    "downgrade_supported",
)
_CATALOG_ALLOWED_KEYS = frozenset(_CATALOG_REQUIRED_KEYS)
_ENTRY_REQUIRED_KEYS = (
    "artifact_class",
    "schema_id",
    "version_encoding",
    "supported_versions",
    "preferred_version",
    "legacy_versions",
    "versions",
    "read_compatibility",
    "write_compatibility",
    "migration_adapters",
    "migration_direction",
    "downgrade_allowed",
    "source_bytes_immutable",
    "unknown_future_version_policy",
    "version_participates_in_semantic_identity",
    "identity_rule",
    "content_hash_rule",
    "writer_module",
    "validator_module",
    "resolver_module",
    "local_registry_class",
    "canonical_schema_file",
)
_VERSION_RECORD_KEYS = (
    "version",
    "status",
    "readable",
    "writable",
    "migration_required_before_write",
)
_ADAPTER_DECL_KEYS = (
    "adapter_id",
    "adapter_version",
    "artifact_class",
    "source_schema_id",
    "source_version",
    "target_schema_id",
    "target_version",
    "lossy_status",
    "deterministic_transform_id",
    "required_fields",
    "forbidden_field_drops",
    "identity_recompute_rule",
    "identity_field",
    "identity_prefix_template",
    "authority_invariants",
    "validation_before",
    "validation_after",
)
_SEMANTIC_ENTRY_KEYS = (
    "artifact_class",
    "schema_id",
    "version_encoding",
    "supported_versions",
    "preferred_version",
    "legacy_versions",
    "versions",
    "read_compatibility",
    "write_compatibility",
    "migration_adapters",
    "migration_direction",
    "downgrade_allowed",
    "source_bytes_immutable",
    "unknown_future_version_policy",
    "version_participates_in_semantic_identity",
    "identity_rule",
    "content_hash_rule",
    "writer_module",
    "validator_module",
    "resolver_module",
    "local_registry_class",
    "canonical_schema_file",
)
_JSON_NEWLINE = "\n"


class RegistryVersioningError(Exception):
    """Fail-closed error for Registry Version Catalog v0."""


def _version_sort_key(version: str) -> tuple[int, int | str]:
    if version.isdigit():
        return (0, int(version))
    return (1, version)


def _entry(
    *,
    artifact_class: str,
    schema_id: str,
    version_encoding: str,
    identity_rule: str,
    content_hash_rule: str,
    writer_module: str | None,
    validator_module: str | None,
    resolver_module: str | None,
    local_registry_class: str | None,
    canonical_schema_file: str | None,
    preferred_version: str = "0",
    legacy_versions: Sequence[str] = (),
    adapters: Sequence[Mapping[str, Any]] = (),
) -> dict[str, Any]:
    supported = [preferred_version, *list(legacy_versions)]
    seen: list[str] = []
    for version in supported:
        if version not in seen:
            seen.append(version)
    seen = sorted(seen, key=_version_sort_key)
    legacy_versions = sorted(list(legacy_versions), key=_version_sort_key)
    versions = []
    for version in seen:
        is_preferred = version == preferred_version
        versions.append(
            {
                "version": version,
                "status": (
                    VERSION_STATUS_PREFERRED if is_preferred else VERSION_STATUS_LEGACY
                ),
                "readable": True,
                "writable": is_preferred,
                "migration_required_before_write": (not is_preferred),
            }
        )
    has_legacy = bool(legacy_versions)
    has_adapters = bool(adapters)
    return {
        "artifact_class": artifact_class,
        "schema_id": schema_id,
        "version_encoding": version_encoding,
        "supported_versions": seen,
        "preferred_version": preferred_version,
        "legacy_versions": list(legacy_versions),
        "versions": versions,
        "read_compatibility": READ_LEGACY if has_legacy else READ_EXACT,
        "write_compatibility": WRITE_PREFERRED,
        "migration_adapters": [dict(item) for item in adapters],
        "migration_direction": (
            DIRECTION_FORWARD_ONLY if has_adapters else DIRECTION_NONE
        ),
        "downgrade_allowed": False,
        "source_bytes_immutable": True,
        "unknown_future_version_policy": UNKNOWN_FAIL_CLOSED,
        "version_participates_in_semantic_identity": True,
        "identity_rule": identity_rule,
        "content_hash_rule": content_hash_rule,
        "writer_module": writer_module,
        "validator_module": validator_module,
        "resolver_module": resolver_module,
        "local_registry_class": local_registry_class,
        "canonical_schema_file": canonical_schema_file,
    }


_SHA256_CANONICAL = "sha256 of canonical JSON bytes"
_SHA256_FILE = "sha256 of exact file bytes"

PRODUCTION_ENTRY_SPECS: tuple[dict[str, Any], ...] = (
    _entry(
        artifact_class="CADNonAdmittedStagingEnvelope",
        schema_id="cad_non_admitted_staging_envelope_v0",
        version_encoding=ENCODING_INTEGER,
        identity_rule="cv-oc-v1-<observation-id>-<content-prefix>.json",
        content_hash_rule=_SHA256_CANONICAL,
        writer_module="ig02.cad_non_admitted_staging_writer",
        validator_module="ig02.cad_non_admitted_staging_transform",
        resolver_module=None,
        local_registry_class="ig02",
        canonical_schema_file="schemas/cad_non_admitted_staging_envelope_v0.schema.json",
    ),
    _entry(
        artifact_class="DecisionTrace",
        schema_id="vector-decision-trace-schema-v0",
        version_encoding=ENCODING_INTEGER,
        identity_rule="identity.decision_trace_id; schema_version participates",
        content_hash_rule=_SHA256_CANONICAL,
        writer_module="ig04.decision_process_decision_trace_producer",
        validator_module="ig05.decision_trace_structural_verification",
        resolver_module=None,
        local_registry_class=None,
        canonical_schema_file="schemas/decision_trace_v0.schema.json",
    ),
    _entry(
        artifact_class="ERACADClaimedLineageCorrespondenceResult",
        schema_id="era_cad_claimed_lineage_verification_result_v0",
        version_encoding=ENCODING_INTEGER,
        identity_rule="in-memory correspondence result; no persisted locator",
        content_hash_rule=_SHA256_CANONICAL,
        writer_module="ig01.era_cad_claimed_lineage_verify",
        validator_module="ig01.era_cad_claimed_lineage_verify",
        resolver_module=None,
        local_registry_class=None,
        canonical_schema_file=(
            "schemas/era_cad_claimed_lineage_verification_result_v0.schema.json"
        ),
    ),
    _entry(
        artifact_class="ERAInventorySnapshotBindingResult",
        schema_id="era_inventory_snapshot_binding_result_v0",
        version_encoding=ENCODING_INTEGER,
        identity_rule="in-memory binding result; no persisted locator",
        content_hash_rule=_SHA256_CANONICAL,
        writer_module="ig01.era_inventory_snapshot_binding",
        validator_module="ig01.era_inventory_snapshot_binding",
        resolver_module=None,
        local_registry_class=None,
        canonical_schema_file=(
            "schemas/era_inventory_snapshot_binding_result_v0.schema.json"
        ),
    ),
    _entry(
        artifact_class="ERAProvenanceIndex",
        schema_id="era_provenance_index_v0",
        version_encoding=ENCODING_INTEGER,
        identity_rule="index_id const plus filename content-hash prefix",
        content_hash_rule=_SHA256_CANONICAL,
        writer_module="era_provenance.index_v0",
        validator_module="era_provenance.index_v0",
        resolver_module=None,
        local_registry_class="era_provenance",
        canonical_schema_file="schemas/era_provenance_index_v0.schema.json",
    ),
    _entry(
        artifact_class="human_selected_chronicle_decision_input_reference",
        schema_id="vector-chronicle-decision-input-reference-v0",
        version_encoding=ENCODING_STRING,
        identity_rule="caller-supplied selection_reference_id; not a Chronicle ID",
        content_hash_rule=_SHA256_CANONICAL,
        writer_module="ig03.chronicle_decision_input_reference",
        validator_module="ig03.chronicle_decision_input_reference",
        resolver_module=None,
        local_registry_class=None,
        canonical_schema_file=(
            "schemas/chronicle_decision_input_reference_v0.schema.json"
        ),
    ),
    _entry(
        artifact_class="vector_core_pipeline_preflight_result",
        schema_id="vector-core-pipeline-preflight-v0",
        version_encoding=ENCODING_STRING,
        identity_rule="vpf-v0-<32hex> from semantic preflight payload",
        content_hash_rule=_SHA256_CANONICAL,
        writer_module="core_pipeline_preflight.preflight_v0",
        validator_module="core_pipeline_preflight.preflight_v0",
        resolver_module=None,
        local_registry_class=None,
        canonical_schema_file="schemas/vector_core_pipeline_preflight_v0.schema.json",
    ),
    _entry(
        artifact_class="vector_decision_process_result",
        schema_id="vector-decision-process-result-v0",
        version_encoding=ENCODING_STRING,
        identity_rule="dprv0-<32hex> from semantic process payload",
        content_hash_rule=_SHA256_CANONICAL,
        writer_module="decision_process.process_v0",
        validator_module="decision_process.process_v0",
        resolver_module=None,
        local_registry_class=None,
        canonical_schema_file="schemas/vector_decision_process_result_v0.schema.json",
    ),
    _entry(
        artifact_class="vector_local_registry_backup_plan",
        schema_id="vector-local-registry-backup-plan-v0",
        version_encoding=ENCODING_STRING,
        identity_rule="in-memory plan; snapshot_id shared with snapshot when written",
        content_hash_rule=_SHA256_CANONICAL,
        writer_module="local_registry_ops.backup_snapshot_v0",
        validator_module="local_registry_ops.backup_snapshot_v0",
        resolver_module=None,
        local_registry_class=None,
        canonical_schema_file=None,
    ),
    _entry(
        artifact_class="vector_local_registry_backup_snapshot",
        schema_id="vector-local-registry-backup-snapshot-v0",
        version_encoding=ENCODING_STRING,
        identity_rule="vlrb-v0-<32hex> from path-independent snapshot identity",
        content_hash_rule=_SHA256_FILE,
        writer_module="local_registry_ops.backup_snapshot_v0",
        validator_module="local_registry_ops.backup_snapshot_v0",
        resolver_module=None,
        local_registry_class=None,
        canonical_schema_file=(
            "schemas/vector_local_registry_backup_snapshot_v0.schema.json"
        ),
    ),
    _entry(
        artifact_class="vector_portability_manifest",
        schema_id="vector-portability-manifest-v0",
        version_encoding=ENCODING_STRING,
        identity_rule="vpm-v0-<32hex>; schema_id and schema_version are semantic",
        content_hash_rule=_SHA256_CANONICAL,
        writer_module="portability.manifest_v0",
        validator_module="portability.manifest_v0",
        resolver_module=None,
        local_registry_class=None,
        canonical_schema_file="schemas/vector_portability_manifest_v0.schema.json",
    ),
    _entry(
        artifact_class="vector_portability_preflight_result",
        schema_id="vector-portability-preflight-result-v0",
        version_encoding=ENCODING_STRING,
        identity_rule="vpp-v0-<32hex> from path-independent preflight payload",
        content_hash_rule=_SHA256_CANONICAL,
        writer_module="portability.preflight_v0",
        validator_module="portability.preflight_v0",
        resolver_module=None,
        local_registry_class=None,
        canonical_schema_file=(
            "schemas/vector_portability_preflight_result_v0.schema.json"
        ),
    ),
    _entry(
        artifact_class="vector_registry_migration_plan",
        schema_id="vector-registry-migration-plan-v0",
        version_encoding=ENCODING_STRING,
        identity_rule="vrmp-v0-<32hex> from path-independent plan identity",
        content_hash_rule=_SHA256_CANONICAL,
        writer_module="registry_versioning.migration_preflight_v0",
        validator_module="registry_versioning.migration_preflight_v0",
        resolver_module=None,
        local_registry_class=None,
        canonical_schema_file="schemas/vector_registry_migration_plan_v0.schema.json",
    ),
    _entry(
        artifact_class="vector_registry_version_catalog",
        schema_id="vector-registry-version-registry-v0",
        version_encoding=ENCODING_STRING,
        identity_rule="vrvr-v0-<32hex> from path-independent catalog identity",
        content_hash_rule=_SHA256_CANONICAL,
        writer_module="registry_versioning.version_registry_v0",
        validator_module="registry_versioning.version_registry_v0",
        resolver_module=None,
        local_registry_class=None,
        canonical_schema_file=(
            "schemas/vector_registry_version_registry_v0.schema.json"
        ),
    ),
    _entry(
        artifact_class="vector_replay_contract",
        schema_id="vector-replay-contract-v0",
        version_encoding=ENCODING_STRING,
        identity_rule="vrc-v0-<32hex>; schema_version participates",
        content_hash_rule=_SHA256_CANONICAL,
        writer_module="replay_contract.contract_v0",
        validator_module="replay_contract.contract_v0",
        resolver_module="replay_contract.contract_v0",
        local_registry_class="replay_contracts",
        canonical_schema_file="schemas/vector_replay_contract_v0.schema.json",
    ),
)


def _remaining_production_entries() -> tuple[dict[str, Any], ...]:
    return (
        _entry(
            artifact_class="vector_replay_execution_result",
            schema_id="vector-replay-execution-result-v0",
            version_encoding=ENCODING_STRING,
            identity_rule="vre-v0-<32hex>; schema_version participates",
            content_hash_rule=_SHA256_CANONICAL,
            writer_module="replay_execution.executor_v0",
            validator_module="replay_execution.executor_v0",
            resolver_module=None,
            local_registry_class="replay_results",
            canonical_schema_file="schemas/vector_replay_execution_result_v0.schema.json",
        ),
        _entry(
            artifact_class="vector_verification_result_record",
            schema_id="vector-verification-result-record-v0",
            version_encoding=ENCODING_STRING,
            identity_rule="vvr-v0-<32hex>; schema_version participates",
            content_hash_rule=_SHA256_CANONICAL,
            writer_module="verification_registry.registry_v0",
            validator_module="verification_registry.registry_v0",
            resolver_module="verification_registry.registry_v0",
            local_registry_class="verification_results",
            canonical_schema_file=(
                "schemas/vector_verification_result_record_v0.schema.json"
            ),
        ),
        _entry(
            artifact_class="vector_weaver_handoff_request",
            schema_id="vector-weaver-handoff-request-v0",
            version_encoding=ENCODING_STRING,
            identity_rule="vwh-v0-<32hex>; schema_version participates",
            content_hash_rule=_SHA256_CANONICAL,
            writer_module="weaver_handoff.control_v0",
            validator_module="weaver_handoff.control_v0",
            resolver_module="weaver_handoff.control_v0",
            local_registry_class="weaver_handoff_requests",
            canonical_schema_file="schemas/vector_weaver_handoff_request_v0.schema.json",
        ),
        _entry(
            artifact_class="vector_weaver_materialized_handoff_package",
            schema_id="vector-weaver-materialized-handoff-package-v0",
            version_encoding=ENCODING_STRING,
            identity_rule="package directory named by request_id; HANDOFF_MANIFEST.json",
            content_hash_rule=_SHA256_FILE,
            writer_module=None,
            validator_module=None,
            resolver_module=None,
            local_registry_class="weaver_handoff_packages",
            canonical_schema_file=None,
        ),
    )


PRODUCTION_ENTRY_SPECS = PRODUCTION_ENTRY_SPECS + _remaining_production_entries()


def build_registry_version_catalog_v0(
    entries: Sequence[Mapping[str, Any]] | None = None,
) -> dict[str, Any]:
    """Build one deterministic Version Catalog v0.

    Default entries are the current production inventory. Synthetic
    fixture classes must be supplied explicitly and are never mixed
    into the production default.
    """
    _reject_true_authority_inflation(entries)
    source = (
        copy.deepcopy(list(PRODUCTION_ENTRY_SPECS))
        if entries is None
        else copy.deepcopy(list(entries))
    )
    source = sorted(
        source,
        key=lambda item: (
            str(item.get("artifact_class") or ""),
            str(item.get("schema_id") or ""),
        ),
    )
    catalog = {
        "schema_id": SCHEMA_ID,
        "schema_version": SCHEMA_VERSION,
        "artifact_class": ARTIFACT_CLASS,
        "entries": source,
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
        "production_migration_executed": False,
        "automatic_migration": False,
        "downgrade_supported": False,
    }
    catalog["catalog_id"] = _catalog_id_from_identity(catalog)
    catalog["locator"] = _locator_from_catalog_id(catalog["catalog_id"])
    return validate_registry_version_catalog_v0(catalog)


def validate_registry_version_catalog_v0(
    catalog: Mapping[str, Any],
) -> dict[str, Any]:
    """Validate one in-memory Version Catalog v0. Does not write."""
    document = _require_mapping(catalog, "version catalog")
    extra = set(document) - _CATALOG_ALLOWED_KEYS
    if extra:
        raise RegistryVersioningError(
            "unsupported version catalog field: " + ", ".join(sorted(extra))
        )
    missing = [key for key in _CATALOG_REQUIRED_KEYS if key not in document]
    if missing:
        raise RegistryVersioningError(
            "version catalog missing field: " + ", ".join(missing)
        )
    _reject_true_authority_inflation(document)
    _require_const(document, "schema_id", SCHEMA_ID)
    _require_const(document, "schema_version", SCHEMA_VERSION)
    _require_const(document, "artifact_class", ARTIFACT_CLASS)
    for key in _AUTHORITY_FALSE_KEYS:
        _require_const(document, key, False)
    entries = _normalize_entries(document.get("entries"))
    limitations = _require_string_list(document.get("limitations"), "limitations")
    if limitations != list(LIMITATIONS):
        raise RegistryVersioningError("limitations mismatch")
    non_claims = _require_mapping(document.get("non_claims"), "non_claims")
    if dict(non_claims) != dict(NON_CLAIMS):
        raise RegistryVersioningError("non_claims mismatch")
    normalized = {
        "schema_id": SCHEMA_ID,
        "schema_version": SCHEMA_VERSION,
        "artifact_class": ARTIFACT_CLASS,
        "entries": entries,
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
        "production_migration_executed": False,
        "automatic_migration": False,
        "downgrade_supported": False,
    }
    catalog_id = _require_catalog_id(document.get("catalog_id"))
    locator = _require_non_empty_string(document.get("locator"), "locator")
    expected_id = _catalog_id_from_identity(normalized)
    if catalog_id != expected_id:
        raise RegistryVersioningError(
            "catalog_id does not match semantic content identity"
        )
    if locator != _locator_from_catalog_id(catalog_id):
        raise RegistryVersioningError("locator does not match catalog_id")
    normalized["catalog_id"] = catalog_id
    normalized["locator"] = locator
    return normalized


def classify_registry_artifact_version_v0(
    artifact: Mapping[str, Any],
    *,
    catalog: Mapping[str, Any] | None = None,
    requested_target_version: Any = None,
) -> dict[str, Any]:
    """Classify one artifact version against a Version Catalog v0.

    Does not migrate. Does not write. Unknown future versions fail closed.
    """
    _reject_true_authority_inflation(artifact)
    _reject_true_authority_inflation(catalog)
    document = copy.deepcopy(dict(_require_mapping(artifact, "artifact")))
    resolved_catalog = (
        validate_registry_version_catalog_v0(catalog)
        if catalog is not None
        else build_registry_version_catalog_v0()
    )
    schema_id = document.get("schema_id")
    artifact_class = document.get("artifact_class")
    observed = document.get("schema_version")
    if not isinstance(schema_id, str) or schema_id == "":
        return _classification_result(
            artifact_class=artifact_class if isinstance(artifact_class, str) else None,
            schema_id=None,
            observed_version=None,
            preferred_version=None,
            requested_target_version=_optional_version_token(requested_target_version),
            classification=CLASSIFICATION_UNRESOLVED,
            adapter_id=None,
            reasons=["artifact schema_id is unresolved"],
        )
    entry = _find_entry(resolved_catalog, schema_id, artifact_class)
    if entry is None:
        return _classification_result(
            artifact_class=artifact_class if isinstance(artifact_class, str) else None,
            schema_id=schema_id,
            observed_version=_optional_version_token(observed),
            preferred_version=None,
            requested_target_version=_optional_version_token(requested_target_version),
            classification=CLASSIFICATION_UNRESOLVED,
            adapter_id=None,
            reasons=["artifact class/schema is not in the version catalog"],
        )
    try:
        observed_token = _require_version_token(observed, entry)
    except RegistryVersioningError:
        return _classification_result(
            artifact_class=entry["artifact_class"],
            schema_id=entry["schema_id"],
            observed_version=None,
            preferred_version=entry["preferred_version"],
            requested_target_version=_optional_version_token(requested_target_version),
            classification=CLASSIFICATION_UNRESOLVED,
            adapter_id=None,
            reasons=["artifact schema_version is unresolved"],
        )
    requested = _optional_version_token(requested_target_version)
    preferred = entry["preferred_version"]
    supported = set(entry["supported_versions"])
    legacy = set(entry["legacy_versions"])
    reasons: list[str] = []
    if requested is not None and requested not in supported:
        return _classification_result(
            artifact_class=entry["artifact_class"],
            schema_id=entry["schema_id"],
            observed_version=observed_token,
            preferred_version=preferred,
            requested_target_version=requested,
            classification=CLASSIFICATION_FUTURE_UNKNOWN,
            adapter_id=None,
            reasons=["requested target version is not registered"],
        )
    if requested is not None and _is_downgrade(observed_token, requested, entry):
        return _classification_result(
            artifact_class=entry["artifact_class"],
            schema_id=entry["schema_id"],
            observed_version=observed_token,
            preferred_version=preferred,
            requested_target_version=requested,
            classification=CLASSIFICATION_INCOMPATIBLE,
            adapter_id=None,
            reasons=["downgrade is not supported"],
        )
    if observed_token not in supported:
        return _classification_result(
            artifact_class=entry["artifact_class"],
            schema_id=entry["schema_id"],
            observed_version=observed_token,
            preferred_version=preferred,
            requested_target_version=requested,
            classification=CLASSIFICATION_FUTURE_UNKNOWN,
            adapter_id=None,
            reasons=["unknown future version fails closed"],
        )
    target = requested or preferred
    adapter = _matching_adapter(entry, observed_token, target)
    if observed_token == preferred and (requested is None or requested == preferred):
        classification = CLASSIFICATION_CURRENT
    elif observed_token in legacy or observed_token != preferred:
        version_record = _version_record(entry, observed_token)
        if adapter is None:
            classification = CLASSIFICATION_SUPPORTED_LEGACY
            if observed_token not in legacy and observed_token not in supported:
                classification = CLASSIFICATION_INCOMPATIBLE
        elif version_record.get("migration_required_before_write") is True:
            classification = CLASSIFICATION_MIGRATION_REQUIRED
        else:
            classification = CLASSIFICATION_MIGRATION_AVAILABLE
    else:
        classification = CLASSIFICATION_INCOMPATIBLE
        reasons.append("version relationship is incompatible")
    return _classification_result(
        artifact_class=entry["artifact_class"],
        schema_id=entry["schema_id"],
        observed_version=observed_token,
        preferred_version=preferred,
        requested_target_version=requested,
        classification=classification,
        adapter_id=None if adapter is None else adapter["adapter_id"],
        reasons=reasons,
    )


def semantic_identity_payload_v0(catalog: Mapping[str, Any]) -> dict[str, Any]:
    """Return the path-independent identity payload used for catalog_id."""
    document = _require_mapping(catalog, "version catalog")
    return {
        "schema_id": SCHEMA_ID,
        "schema_version": SCHEMA_VERSION,
        "artifact_class": ARTIFACT_CLASS,
        "entries": [
            {key: entry[key] for key in _SEMANTIC_ENTRY_KEYS}
            for entry in document.get("entries", ())
        ],
        "limitations": list(LIMITATIONS),
        "non_claims": dict(NON_CLAIMS),
        "production_migration_executed": False,
        "automatic_migration": False,
        "downgrade_supported": False,
    }


def _normalize_entries(value: Any) -> list[dict[str, Any]]:
    if not isinstance(value, list):
        raise RegistryVersioningError("entries must be a list")
    entries: list[dict[str, Any]] = []
    seen: set[tuple[str, str]] = set()
    for index, item in enumerate(value):
        entry = _require_mapping(item, f"entries[{index}]")
        extra = set(entry) - frozenset(_ENTRY_REQUIRED_KEYS)
        if extra:
            raise RegistryVersioningError(
                "unsupported catalog entry field: " + ", ".join(sorted(extra))
            )
        missing = [key for key in _ENTRY_REQUIRED_KEYS if key not in entry]
        if missing:
            raise RegistryVersioningError(
                "catalog entry missing field: " + ", ".join(missing)
            )
        artifact_class = _require_non_empty_string(
            entry.get("artifact_class"), "artifact_class"
        )
        schema_id = _require_non_empty_string(entry.get("schema_id"), "schema_id")
        _reject_machine_specific_identity(artifact_class, "artifact_class")
        _reject_machine_specific_identity(schema_id, "schema_id")
        key = (artifact_class, schema_id)
        if key in seen:
            raise RegistryVersioningError("duplicate catalog entry")
        seen.add(key)
        encoding = _require_non_empty_string(
            entry.get("version_encoding"), "version_encoding"
        )
        if encoding not in ALLOWED_ENCODINGS:
            raise RegistryVersioningError("unsupported version_encoding")
        preferred = _require_version_string(entry.get("preferred_version"))
        supported = _require_version_list(
            entry.get("supported_versions"), "supported_versions"
        )
        legacy = _require_version_list(entry.get("legacy_versions"), "legacy_versions")
        if preferred not in supported:
            raise RegistryVersioningError("preferred_version must be supported")
        for version in legacy:
            if version not in supported:
                raise RegistryVersioningError("legacy version must be supported")
            if version == preferred:
                raise RegistryVersioningError(
                    "preferred_version cannot also be legacy"
                )
        if supported != sorted(supported, key=_version_sort_key):
            raise RegistryVersioningError(
                "supported_versions are not in deterministic order"
            )
        if legacy != sorted(legacy, key=_version_sort_key):
            raise RegistryVersioningError(
                "legacy_versions are not in deterministic order"
            )
        versions = _normalize_version_records(entry.get("versions"), supported)
        read_compat = _require_non_empty_string(
            entry.get("read_compatibility"), "read_compatibility"
        )
        if read_compat not in ALLOWED_READ_COMPAT:
            raise RegistryVersioningError("unsupported read_compatibility")
        write_compat = _require_non_empty_string(
            entry.get("write_compatibility"), "write_compatibility"
        )
        if write_compat not in ALLOWED_WRITE_COMPAT:
            raise RegistryVersioningError("unsupported write_compatibility")
        adapters = _normalize_adapter_decls(entry.get("migration_adapters"), schema_id)
        direction = _require_non_empty_string(
            entry.get("migration_direction"), "migration_direction"
        )
        if direction not in ALLOWED_DIRECTIONS:
            raise RegistryVersioningError("unsupported migration_direction")
        if adapters and direction != DIRECTION_FORWARD_ONLY:
            raise RegistryVersioningError(
                "adapters require FORWARD_ONLY migration_direction"
            )
        if (not adapters) and direction != DIRECTION_NONE:
            raise RegistryVersioningError(
                "empty adapters require NONE migration_direction"
            )
        unknown_policy = _require_non_empty_string(
            entry.get("unknown_future_version_policy"),
            "unknown_future_version_policy",
        )
        if unknown_policy != UNKNOWN_FAIL_CLOSED:
            raise RegistryVersioningError(
                "unknown future version policy must be FAIL_CLOSED"
            )
        downgrade_allowed = _require_bool(
            entry.get("downgrade_allowed"), "downgrade_allowed"
        )
        if downgrade_allowed is True:
            raise RegistryVersioningError("downgrade is not supported")
        source_immutable = _require_bool(
            entry.get("source_bytes_immutable"), "source_bytes_immutable"
        )
        if source_immutable is not True:
            raise RegistryVersioningError("source bytes must remain immutable")
        participates = _require_bool(
            entry.get("version_participates_in_semantic_identity"),
            "version_participates_in_semantic_identity",
        )
        if participates is not True:
            raise RegistryVersioningError(
                "schema version must participate in semantic identity"
            )
        normalized = {
            "artifact_class": artifact_class,
            "schema_id": schema_id,
            "version_encoding": encoding,
            "supported_versions": supported,
            "preferred_version": preferred,
            "legacy_versions": legacy,
            "versions": versions,
            "read_compatibility": read_compat,
            "write_compatibility": write_compat,
            "migration_adapters": adapters,
            "migration_direction": direction,
            "downgrade_allowed": False,
            "source_bytes_immutable": True,
            "unknown_future_version_policy": UNKNOWN_FAIL_CLOSED,
            "version_participates_in_semantic_identity": True,
            "identity_rule": _require_non_empty_string(
                entry.get("identity_rule"), "identity_rule"
            ),
            "content_hash_rule": _require_non_empty_string(
                entry.get("content_hash_rule"), "content_hash_rule"
            ),
            "writer_module": _optional_module(entry.get("writer_module"), "writer_module"),
            "validator_module": _optional_module(
                entry.get("validator_module"), "validator_module"
            ),
            "resolver_module": _optional_module(
                entry.get("resolver_module"), "resolver_module"
            ),
            "local_registry_class": _optional_module(
                entry.get("local_registry_class"), "local_registry_class"
            ),
            "canonical_schema_file": _optional_relative_path(
                entry.get("canonical_schema_file")
            ),
        }
        _reject_machine_specific_identity(normalized["identity_rule"], "identity_rule")
        _reject_machine_specific_identity(
            normalized["content_hash_rule"], "content_hash_rule"
        )
        entries.append(normalized)
    expected = sorted(
        entries, key=lambda item: (item["artifact_class"], item["schema_id"])
    )
    if entries != expected:
        raise RegistryVersioningError("entries are not in deterministic order")
    return entries


def _normalize_version_records(
    value: Any, supported: Sequence[str]
) -> list[dict[str, Any]]:
    if not isinstance(value, list):
        raise RegistryVersioningError("versions must be a list")
    records: list[dict[str, Any]] = []
    seen: set[str] = set()
    for index, item in enumerate(value):
        record = _require_mapping(item, f"versions[{index}]")
        extra = set(record) - set(_VERSION_RECORD_KEYS)
        if extra:
            raise RegistryVersioningError(
                "unsupported version record field: " + ", ".join(sorted(extra))
            )
        missing = [key for key in _VERSION_RECORD_KEYS if key not in record]
        if missing:
            raise RegistryVersioningError(
                "version record missing field: " + ", ".join(missing)
            )
        version = _require_version_string(record.get("version"))
        if version not in supported:
            raise RegistryVersioningError("version record is not supported")
        if version in seen:
            raise RegistryVersioningError("duplicate version record")
        seen.add(version)
        status = _require_non_empty_string(record.get("status"), "status")
        if status not in ALLOWED_VERSION_STATUSES:
            raise RegistryVersioningError("unsupported version status")
        records.append(
            {
                "version": version,
                "status": status,
                "readable": _require_bool(record.get("readable"), "readable"),
                "writable": _require_bool(record.get("writable"), "writable"),
                "migration_required_before_write": _require_bool(
                    record.get("migration_required_before_write"),
                    "migration_required_before_write",
                ),
            }
        )
    expected = sorted(records, key=lambda item: _version_sort_key(item["version"]))
    if records != expected:
        raise RegistryVersioningError("versions are not in deterministic order")
    if seen != set(supported):
        raise RegistryVersioningError("versions must cover supported_versions")
    return records


def _normalize_adapter_decls(value: Any, schema_id: str) -> list[dict[str, Any]]:
    if not isinstance(value, list):
        raise RegistryVersioningError("migration_adapters must be a list")
    adapters: list[dict[str, Any]] = []
    seen: set[str] = set()
    for index, item in enumerate(value):
        adapter = _require_mapping(item, f"migration_adapters[{index}]")
        extra = set(adapter) - set(_ADAPTER_DECL_KEYS)
        if extra:
            raise RegistryVersioningError(
                "unsupported adapter field: " + ", ".join(sorted(extra))
            )
        missing = [key for key in _ADAPTER_DECL_KEYS if key not in adapter]
        if missing:
            raise RegistryVersioningError(
                "adapter missing field: " + ", ".join(missing)
            )
        adapter_id = _require_non_empty_string(adapter.get("adapter_id"), "adapter_id")
        _reject_machine_specific_identity(adapter_id, "adapter_id")
        if adapter_id in seen:
            raise RegistryVersioningError("duplicate adapter_id")
        seen.add(adapter_id)
        lossy = _require_non_empty_string(adapter.get("lossy_status"), "lossy_status")
        if lossy != LOSSLESS_ONLY:
            raise RegistryVersioningError("lossy migration is not authorized in v0")
        identity_rule = _require_non_empty_string(
            adapter.get("identity_recompute_rule"), "identity_recompute_rule"
        )
        if identity_rule != IDENTITY_RECOMPUTE:
            raise RegistryVersioningError("unsupported identity_recompute_rule")
        source_schema = _require_non_empty_string(
            adapter.get("source_schema_id"), "source_schema_id"
        )
        target_schema = _require_non_empty_string(
            adapter.get("target_schema_id"), "target_schema_id"
        )
        if source_schema != schema_id and target_schema != schema_id:
            raise RegistryVersioningError(
                "adapter schema must match catalog entry schema_id"
            )
        adapters.append(
            {
                "adapter_id": adapter_id,
                "adapter_version": _require_version_string(
                    adapter.get("adapter_version")
                ),
                "artifact_class": _require_non_empty_string(
                    adapter.get("artifact_class"), "artifact_class"
                ),
                "source_schema_id": source_schema,
                "source_version": _require_version_string(adapter.get("source_version")),
                "target_schema_id": target_schema,
                "target_version": _require_version_string(adapter.get("target_version")),
                "lossy_status": LOSSLESS_ONLY,
                "deterministic_transform_id": _require_non_empty_string(
                    adapter.get("deterministic_transform_id"),
                    "deterministic_transform_id",
                ),
                "required_fields": _require_string_list(
                    adapter.get("required_fields"), "required_fields"
                ),
                "forbidden_field_drops": _require_string_list(
                    adapter.get("forbidden_field_drops"), "forbidden_field_drops"
                ),
                "identity_recompute_rule": IDENTITY_RECOMPUTE,
                "identity_field": _require_non_empty_string(
                    adapter.get("identity_field"), "identity_field"
                ),
                "identity_prefix_template": _require_non_empty_string(
                    adapter.get("identity_prefix_template"),
                    "identity_prefix_template",
                ),
                "authority_invariants": _require_string_list(
                    adapter.get("authority_invariants"), "authority_invariants"
                ),
                "validation_before": _require_bool(
                    adapter.get("validation_before"), "validation_before"
                ),
                "validation_after": _require_bool(
                    adapter.get("validation_after"), "validation_after"
                ),
            }
        )
        if (
            adapters[-1]["source_schema_id"] == adapters[-1]["target_schema_id"]
            and adapters[-1]["source_version"] == adapters[-1]["target_version"]
        ):
            raise RegistryVersioningError(
                "adapter source and target must differ"
            )
        if _is_downgrade(
            adapters[-1]["source_version"],
            adapters[-1]["target_version"],
            {"supported_versions": [adapters[-1]["source_version"], adapters[-1]["target_version"]]},
        ):
            raise RegistryVersioningError("adapter downgrade is not supported")
        if adapters[-1]["validation_before"] is not True:
            raise RegistryVersioningError("adapter must validate before transform")
        if adapters[-1]["validation_after"] is not True:
            raise RegistryVersioningError("adapter must validate after transform")
    expected = sorted(adapters, key=lambda item: item["adapter_id"])
    if adapters != expected:
        raise RegistryVersioningError(
            "migration_adapters are not in deterministic order"
        )
    return adapters


def _find_entry(
    catalog: Mapping[str, Any],
    schema_id: str,
    artifact_class: Any,
) -> dict[str, Any] | None:
    matches = [
        entry
        for entry in catalog["entries"]
        if entry["schema_id"] == schema_id
    ]
    if isinstance(artifact_class, str) and artifact_class:
        class_matches = [
            entry for entry in matches if entry["artifact_class"] == artifact_class
        ]
        if class_matches:
            matches = class_matches
        elif matches:
            return None
    if len(matches) != 1:
        return None
    return matches[0]


def _matching_adapter(
    entry: Mapping[str, Any],
    source_version: str,
    target_version: str,
) -> dict[str, Any] | None:
    matches = [
        adapter
        for adapter in entry["migration_adapters"]
        if adapter["source_version"] == source_version
        and adapter["target_version"] == target_version
        and adapter["artifact_class"] == entry["artifact_class"]
    ]
    if len(matches) == 1:
        return matches[0]
    return None


def _version_record(entry: Mapping[str, Any], version: str) -> dict[str, Any]:
    for record in entry["versions"]:
        if record["version"] == version:
            return record
    raise RegistryVersioningError("version record missing")


def _classification_result(
    *,
    artifact_class: str | None,
    schema_id: str | None,
    observed_version: str | None,
    preferred_version: str | None,
    requested_target_version: str | None,
    classification: str,
    adapter_id: str | None,
    reasons: Sequence[str],
) -> dict[str, Any]:
    if classification not in ALLOWED_CLASSIFICATIONS:
        raise RegistryVersioningError("unsupported classification")
    return {
        "artifact_class": artifact_class,
        "schema_id": schema_id,
        "observed_version": observed_version,
        "preferred_version": preferred_version,
        "requested_target_version": requested_target_version,
        "classification": classification,
        "adapter_id": adapter_id,
        "reasons": list(reasons),
        "automatic_migration": False,
        "downgrade_supported": False,
        "source_bytes_immutable": True,
        "truth_verified": False,
        "evidence_admitted": False,
        "execution_authorized": False,
        "stage6_entered": False,
    }


def _is_downgrade(
    source_version: str,
    target_version: str,
    entry: Mapping[str, Any],
) -> bool:
    if source_version == target_version:
        return False
    return _version_sort_key(target_version) < _version_sort_key(source_version)


def _require_version_token(value: Any, entry: Mapping[str, Any]) -> str:
    encoding = entry["version_encoding"]
    if encoding == ENCODING_INTEGER:
        if isinstance(value, bool) or not isinstance(value, int):
            if not (isinstance(value, str) and value.isdigit()):
                raise RegistryVersioningError("invalid schema_version")
            token = value
        else:
            if value < 0:
                raise RegistryVersioningError("invalid schema_version")
            token = str(value)
    else:
        if isinstance(value, bool) or isinstance(value, int):
            if isinstance(value, bool) or value < 0:
                raise RegistryVersioningError("invalid schema_version")
            token = str(value)
        else:
            token = _require_version_string(value)
    return token


def _optional_version_token(value: Any) -> str | None:
    if value is None:
        return None
    if isinstance(value, bool):
        raise RegistryVersioningError("invalid schema_version")
    if isinstance(value, int):
        if value < 0:
            raise RegistryVersioningError("invalid schema_version")
        return str(value)
    return _require_version_string(value)


def _catalog_id_from_identity(catalog: Mapping[str, Any]) -> str:
    digest = hashlib.sha256(
        _canonical_json_bytes(semantic_identity_payload_v0(catalog))
    ).hexdigest()
    return CATALOG_ID_PREFIX + digest[:CATALOG_ID_DIGEST_LEN]


def _locator_from_catalog_id(catalog_id: str) -> str:
    return f"{LOCATOR_SCHEME}:{catalog_id}"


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
        raise RegistryVersioningError(f"{label} must be a mapping")
    return value


def _require_const(document: Mapping[str, Any], key: str, expected: Any) -> None:
    actual = document.get(key)
    if expected is True or expected is False:
        if actual is not expected:
            raise RegistryVersioningError(f"invalid {key}")
        return
    if actual != expected:
        raise RegistryVersioningError(f"invalid {key}")


def _require_bool(value: Any, label: str) -> bool:
    if value is True or value is False:
        return value
    raise RegistryVersioningError(f"{label} must be a boolean")


def _require_string_list(value: Any, label: str) -> list[str]:
    if not isinstance(value, list):
        raise RegistryVersioningError(f"{label} must be a list")
    result: list[str] = []
    for index, item in enumerate(value):
        if not isinstance(item, str) or item == "":
            raise RegistryVersioningError(
                f"{label}[{index}] must be a non-empty string"
            )
        result.append(item)
    return result


def _require_version_list(value: Any, label: str) -> list[str]:
    items = _require_string_list(value, label)
    for item in items:
        _require_version_string(item)
    return items


def _require_version_string(value: Any) -> str:
    text = _require_non_empty_string(value, "schema_version")
    if any(char in text for char in ("/", "\\", ":", " ")):
        raise RegistryVersioningError("invalid schema_version")
    return text


def _require_non_empty_string(value: Any, label: str) -> str:
    if not isinstance(value, str) or value == "":
        raise RegistryVersioningError(f"{label} must be a non-empty string")
    if any(char in value for char in ("\n", "\r", "\0")):
        raise RegistryVersioningError(f"{label} contains unsupported characters")
    return value


def _optional_module(value: Any, label: str) -> str | None:
    if value is None:
        return None
    text = _require_non_empty_string(value, label)
    _reject_machine_specific_identity(text, label)
    return text


def _optional_relative_path(value: Any) -> str | None:
    if value is None:
        return None
    text = _require_non_empty_string(value, "canonical_schema_file")
    _reject_machine_specific_identity(text, "canonical_schema_file")
    if text.startswith("/") or "\\" in text:
        raise RegistryVersioningError("canonical_schema_file must be a relative posix path")
    return text


def _require_catalog_id(value: Any) -> str:
    catalog_id = _require_non_empty_string(value, "catalog_id")
    prefix = CATALOG_ID_PREFIX
    if not catalog_id.startswith(prefix):
        raise RegistryVersioningError("invalid catalog_id")
    digest = catalog_id[len(prefix) :]
    if len(digest) != CATALOG_ID_DIGEST_LEN:
        raise RegistryVersioningError("invalid catalog_id")
    if any(char not in HEX_DIGITS for char in digest):
        raise RegistryVersioningError("invalid catalog_id")
    return catalog_id


def _reject_machine_specific_identity(value: str, label: str) -> None:
    lowered = value.lower()
    if "\\" in value:
        raise RegistryVersioningError(
            f"{label} must not contain a machine-specific path"
        )
    if len(value) >= 2 and value[1] == ":" and value[0].isalpha():
        raise RegistryVersioningError(
            f"{label} must not contain a machine-specific path"
        )
    if lowered.startswith("c:") or "/users/" in lowered or "/home/" in lowered:
        raise RegistryVersioningError(
            f"{label} must not contain a machine-specific path"
        )


def _reject_true_authority_inflation(extra: Any) -> None:
    found: list[str] = []
    _collect_true_authority_flags(extra, found)
    if found:
        raise RegistryVersioningError(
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
