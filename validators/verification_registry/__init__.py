"""VECTOR Verification Result Reference / Registry v0.

Local content-addressed persistence for IG-05-A structural verification
results. Not truth verification. Not evidence admission. Not replay.
Not Weaver. Not Stage 6.
"""

from verification_registry.registry_v0 import (
    ARTIFACT_CLASS,
    DISPOSITION_ALREADY_PRESENT,
    DISPOSITION_DRY_RUN_READY,
    DISPOSITION_OUTPUT_COLLISION,
    DISPOSITION_WRITTEN,
    SCHEMA_ID,
    SCHEMA_VERSION,
    VERIFICATION_KIND,
    VerificationResultRegistryError,
    build_ig05_b_compatible_reference,
    build_verification_result_locator,
    build_verification_result_record,
    resolve_verification_result_locator,
    validate_verification_result_record,
    write_verification_result_record,
)

__all__ = [
    "ARTIFACT_CLASS",
    "DISPOSITION_ALREADY_PRESENT",
    "DISPOSITION_DRY_RUN_READY",
    "DISPOSITION_OUTPUT_COLLISION",
    "DISPOSITION_WRITTEN",
    "SCHEMA_ID",
    "SCHEMA_VERSION",
    "VERIFICATION_KIND",
    "VerificationResultRegistryError",
    "build_ig05_b_compatible_reference",
    "build_verification_result_locator",
    "build_verification_result_record",
    "resolve_verification_result_locator",
    "validate_verification_result_record",
    "write_verification_result_record",
]
