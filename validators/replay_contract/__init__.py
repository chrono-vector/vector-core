"""VECTOR Replay Contract v0.

Explicit contract for a future Decision Trace reconstruction/replay
attempt. Not replay execution. Not replay authorization. Not Weaver.
Not Stage 6.

Replay Contract v0 defines what a replay would mean and what must match;
it does not authorize or execute that replay.
"""

from replay_contract.contract_v0 import (
    ARTIFACT_CLASS,
    DISPOSITION_ALREADY_PRESENT,
    DISPOSITION_DRY_RUN_READY,
    DISPOSITION_OUTPUT_COLLISION,
    DISPOSITION_WRITTEN,
    REPLAY_SCOPE_RECONSTRUCT_DECISION_TRACE_AND_STRUCTURAL_VERIFICATION,
    REPLAY_SCOPE_RECONSTRUCT_DECISION_TRACE_ONLY,
    SCHEMA_ID,
    SCHEMA_VERSION,
    ReplayContractError,
    build_ig05_c_compatible_replay_contract,
    build_replay_contract_v0,
    resolve_replay_contract_v0,
    validate_replay_contract_v0,
    write_replay_contract_v0,
)

__all__ = [
    "ARTIFACT_CLASS",
    "DISPOSITION_ALREADY_PRESENT",
    "DISPOSITION_DRY_RUN_READY",
    "DISPOSITION_OUTPUT_COLLISION",
    "DISPOSITION_WRITTEN",
    "REPLAY_SCOPE_RECONSTRUCT_DECISION_TRACE_AND_STRUCTURAL_VERIFICATION",
    "REPLAY_SCOPE_RECONSTRUCT_DECISION_TRACE_ONLY",
    "SCHEMA_ID",
    "SCHEMA_VERSION",
    "ReplayContractError",
    "build_ig05_c_compatible_replay_contract",
    "build_replay_contract_v0",
    "resolve_replay_contract_v0",
    "validate_replay_contract_v0",
    "write_replay_contract_v0",
]
