"""VECTOR Multi-machine Portability v0.

Path-independent Portability Manifest v0 and read-only Destination
Preflight v0. Not restore authorization. Not execution authorization.
Not evidence admission. Not Weaver invocation. Not Stage 6.
"""

from portability.manifest_v0 import (
    ARTIFACT_CLASS as MANIFEST_ARTIFACT_CLASS,
    DISPOSITION_ALREADY_PRESENT,
    DISPOSITION_DRY_RUN_READY,
    DISPOSITION_OUTPUT_COLLISION,
    DISPOSITION_WRITTEN,
    SCHEMA_ID as MANIFEST_SCHEMA_ID,
    SCHEMA_VERSION as MANIFEST_SCHEMA_VERSION,
    PortabilityManifestError,
    build_portability_manifest_v0,
    semantic_identity_payload_v0,
    validate_portability_manifest_v0,
    write_portability_manifest_v0,
)
from portability.preflight_v0 import (
    ARTIFACT_CLASS as PREFLIGHT_ARTIFACT_CLASS,
    DISPOSITION_HOLD,
    DISPOSITION_READY,
    DISPOSITION_REJECT,
    SCHEMA_ID as PREFLIGHT_SCHEMA_ID,
    SCHEMA_VERSION as PREFLIGHT_SCHEMA_VERSION,
    STOP_HUMAN_AUTHORIZATION_REQUIRED,
    PortabilityPreflightError,
    evaluate_portability_preflight_v0,
    validate_portability_preflight_result_v0,
)

__all__ = [
    "DISPOSITION_ALREADY_PRESENT",
    "DISPOSITION_DRY_RUN_READY",
    "DISPOSITION_HOLD",
    "DISPOSITION_OUTPUT_COLLISION",
    "DISPOSITION_READY",
    "DISPOSITION_REJECT",
    "DISPOSITION_WRITTEN",
    "MANIFEST_ARTIFACT_CLASS",
    "MANIFEST_SCHEMA_ID",
    "MANIFEST_SCHEMA_VERSION",
    "PREFLIGHT_ARTIFACT_CLASS",
    "PREFLIGHT_SCHEMA_ID",
    "PREFLIGHT_SCHEMA_VERSION",
    "STOP_HUMAN_AUTHORIZATION_REQUIRED",
    "PortabilityManifestError",
    "PortabilityPreflightError",
    "build_portability_manifest_v0",
    "evaluate_portability_preflight_v0",
    "semantic_identity_payload_v0",
    "validate_portability_manifest_v0",
    "validate_portability_preflight_result_v0",
    "write_portability_manifest_v0",
]
