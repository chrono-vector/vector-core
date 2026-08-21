"""VECTOR Core Pipeline Preflight / Operator Guard v0.

Read-only operator preflight for the accepted Core-01 through Core-05
bounded pipeline. Not replay execution. Not evidence admission. Not
Weaver invocation. Not Stage 6.

Preflight readiness is not execution authority.
"""

from core_pipeline_preflight.preflight_v0 import (
    ARTIFACT_CLASS,
    DISPOSITION_HOLD,
    DISPOSITION_READY,
    DISPOSITION_REJECT,
    SCHEMA_ID,
    SCHEMA_VERSION,
    STOP_HUMAN_AUTHORIZATION_REQUIRED,
    CorePipelinePreflightError,
    evaluate_core_pipeline_preflight_v0,
    validate_core_pipeline_preflight_result_v0,
)

__all__ = [
    "ARTIFACT_CLASS",
    "DISPOSITION_HOLD",
    "DISPOSITION_READY",
    "DISPOSITION_REJECT",
    "SCHEMA_ID",
    "SCHEMA_VERSION",
    "STOP_HUMAN_AUTHORIZATION_REQUIRED",
    "CorePipelinePreflightError",
    "evaluate_core_pipeline_preflight_v0",
    "validate_core_pipeline_preflight_result_v0",
]
