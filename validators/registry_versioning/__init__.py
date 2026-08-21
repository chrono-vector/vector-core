"""VECTOR Registry Migration / Versioning v0.

Schema version catalog, compatibility classification, and read-only
migration preflight. Old artifact bytes remain immutable. This package
does not rewrite production artifacts, invent production v1 schemas,
execute migration, admit evidence, invoke Weaver, or enter Stage 6.
"""

from registry_versioning.migration_preflight_v0 import (
    ARTIFACT_CLASS as PLAN_ARTIFACT_CLASS,
    DISPOSITION_HOLD,
    DISPOSITION_NOT_REQUIRED,
    DISPOSITION_READY,
    DISPOSITION_REJECT,
    SCHEMA_ID as PLAN_SCHEMA_ID,
    SCHEMA_VERSION as PLAN_SCHEMA_VERSION,
    RegistryMigrationPreflightError,
    apply_registry_migration_adapter_v0,
    build_registry_migration_plan_v0,
    evaluate_registry_migration_preflight_v0,
    validate_registry_migration_plan_v0,
)
from registry_versioning.version_registry_v0 import (
    ARTIFACT_CLASS as CATALOG_ARTIFACT_CLASS,
    CLASSIFICATION_CURRENT,
    CLASSIFICATION_FUTURE_UNKNOWN,
    CLASSIFICATION_INCOMPATIBLE,
    CLASSIFICATION_MIGRATION_AVAILABLE,
    CLASSIFICATION_MIGRATION_REQUIRED,
    CLASSIFICATION_SUPPORTED_LEGACY,
    CLASSIFICATION_UNRESOLVED,
    SCHEMA_ID as CATALOG_SCHEMA_ID,
    SCHEMA_VERSION as CATALOG_SCHEMA_VERSION,
    RegistryVersioningError,
    build_registry_version_catalog_v0,
    classify_registry_artifact_version_v0,
    validate_registry_version_catalog_v0,
)

__all__ = [
    "CATALOG_ARTIFACT_CLASS",
    "CATALOG_SCHEMA_ID",
    "CATALOG_SCHEMA_VERSION",
    "CLASSIFICATION_CURRENT",
    "CLASSIFICATION_FUTURE_UNKNOWN",
    "CLASSIFICATION_INCOMPATIBLE",
    "CLASSIFICATION_MIGRATION_AVAILABLE",
    "CLASSIFICATION_MIGRATION_REQUIRED",
    "CLASSIFICATION_SUPPORTED_LEGACY",
    "CLASSIFICATION_UNRESOLVED",
    "DISPOSITION_HOLD",
    "DISPOSITION_NOT_REQUIRED",
    "DISPOSITION_READY",
    "DISPOSITION_REJECT",
    "PLAN_ARTIFACT_CLASS",
    "PLAN_SCHEMA_ID",
    "PLAN_SCHEMA_VERSION",
    "RegistryMigrationPreflightError",
    "RegistryVersioningError",
    "apply_registry_migration_adapter_v0",
    "build_registry_migration_plan_v0",
    "build_registry_version_catalog_v0",
    "classify_registry_artifact_version_v0",
    "evaluate_registry_migration_preflight_v0",
    "validate_registry_migration_plan_v0",
    "validate_registry_version_catalog_v0",
]
