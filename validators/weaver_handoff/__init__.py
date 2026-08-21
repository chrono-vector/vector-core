"""VECTOR → Weaver Handoff Control v0.

Deterministic, content-addressed handoff-request preparation between an
existing IG-06 pre-handoff envelope and any future Weaver invocation.

Not human handoff authorization. Not Weaver invocation. Not replay
execution. Not evidence admission. Not truth verification. Not Stage 6.

A Weaver Handoff Request may be ready for human authorization while
Weaver invocation remains explicitly unauthorized.
"""

from weaver_handoff.control_v0 import (
    ARTIFACT_CLASS,
    DISPOSITION_ALREADY_PRESENT,
    DISPOSITION_DRY_RUN_READY,
    DISPOSITION_OUTPUT_COLLISION,
    DISPOSITION_WRITTEN,
    OPERATION_INDEPENDENT_REVIEW_OF_VECTOR_PREHANDOFF_PACKAGE,
    READINESS_HOLD,
    READINESS_READY,
    READINESS_REJECT,
    SCHEMA_ID,
    SCHEMA_VERSION,
    TARGET_WEAVER_FORGE,
    WeaverHandoffControlError,
    build_weaver_handoff_locator,
    build_weaver_handoff_request_v0,
    evaluate_weaver_handoff_readiness_v0,
    resolve_weaver_handoff_request_v0,
    validate_weaver_handoff_request_v0,
    write_weaver_handoff_request_v0,
)

__all__ = [
    "ARTIFACT_CLASS",
    "DISPOSITION_ALREADY_PRESENT",
    "DISPOSITION_DRY_RUN_READY",
    "DISPOSITION_OUTPUT_COLLISION",
    "DISPOSITION_WRITTEN",
    "OPERATION_INDEPENDENT_REVIEW_OF_VECTOR_PREHANDOFF_PACKAGE",
    "READINESS_HOLD",
    "READINESS_READY",
    "READINESS_REJECT",
    "SCHEMA_ID",
    "SCHEMA_VERSION",
    "TARGET_WEAVER_FORGE",
    "WeaverHandoffControlError",
    "build_weaver_handoff_locator",
    "build_weaver_handoff_request_v0",
    "evaluate_weaver_handoff_readiness_v0",
    "resolve_weaver_handoff_request_v0",
    "validate_weaver_handoff_request_v0",
    "write_weaver_handoff_request_v0",
]
