"""IG-02-M1 pure in-memory CAD→non-admitted staging transform v0.

Given one explicit CAD Observation Candidate mapping, reuse accepted IG-02-B
fail-closed compatibility/exclusion logic and, only when the M0 staging
policy permits it, construct a deterministic AI_Lab-local non-admitted
staging envelope in memory.

This envelope is not a Chronicle record, not Observer approval, not
validation admission, not verified evidence, not publication, not
execution authority, and not Stage 6.

COMPATIBILITY_NOT_ESTABLISHED remains visible and non-positive.
No filesystem, network, Git, clock, randomness, or persistence is used.
"""

from __future__ import annotations

import copy
import hashlib
import json
from typing import Any, Mapping

from ig02.compatibility_validate import (
    DISPOSITION_COMPATIBILITY_NOT_ESTABLISHED,
    DISPOSITION_INCOMPATIBLE,
    DISPOSITION_UNRESOLVED,
    REASON_NO_POSITIVE_COMPATIBILITY_RULE,
    SCHEMA_V2,
    validate_cad_observation_candidate,
)

SCHEMA_ID = "cad_non_admitted_staging_envelope_v0"
SCHEMA_VERSION = 0
ARTIFACT_CLASS = "CADNonAdmittedStagingEnvelope"
STAGING_LOCUS = "AI_Lab"
BRIDGE_POSTURE = "BRIDGE_INADMISSIBLE"
LABEL_ACCEPTED_FOR_STRUCTURED_OBSERVATION = "accepted-for-structured-observation"
M1_SUPPORTED_SCHEMA_VERSION = SCHEMA_V2
CONTRACT_NOTE = (
    "This is a non-admitted AI_Lab-local machine staging artifact only; "
    "it is not a Chronicle record, not Observer approval, not validation "
    "admission, not verified evidence, not publication, not execution "
    "authority, and not Stage 6."
)

ERROR_CANDIDATE_NOT_MAPPING = "CANDIDATE_NOT_MAPPING"
ERROR_STAGING_BLOCKED_INCOMPATIBLE = "STAGING_BLOCKED_INCOMPATIBLE"
ERROR_STAGING_BLOCKED_UNRESOLVED = "STAGING_BLOCKED_UNRESOLVED"
ERROR_STAGING_BLOCKED_UNSUPPORTED_SCHEMA_VERSION = (
    "STAGING_BLOCKED_UNSUPPORTED_SCHEMA_VERSION"
)
ERROR_STAGING_BLOCKED_MISSING_ACCEPTED_CAD_POSTURE = (
    "STAGING_BLOCKED_MISSING_ACCEPTED_CAD_POSTURE"
)
ERROR_STAGING_BLOCKED_BRIDGE_POSTURE = "STAGING_BLOCKED_BRIDGE_POSTURE"
ERROR_ENVELOPE_NOT_MAPPING = "ENVELOPE_NOT_MAPPING"
ERROR_ENVELOPE_INVALID = "ENVELOPE_INVALID"
ERROR_ENVELOPE_HASH_MISMATCH = "ENVELOPE_HASH_MISMATCH"
ERROR_ENVELOPE_FORBIDDEN_FIELD = "ENVELOPE_FORBIDDEN_FIELD"

NON_ADMISSION = {
    "is_chronicle_record": False,
    "is_observer_approval": False,
    "is_validation_admission": False,
    "is_verified_evidence": False,
    "is_publication": False,
    "is_execution_authority": False,
    "is_stage6": False,
}

_SOURCE_ONLY_DIRECT_KEYS = (
    "schema_version",
    "normalization_version",
    "observation_candidate_id",
    "raw_sha256",
    "source_type",
    "source_reference",
    "raw_reference",
    "observed_at",
    "ingested_at",
    "admissibility_label",
    "admissibility_posture",
    "observation_posture",
    "lineage",
    "normalized_payload_reference",
)
_PROVENANCE_SOURCE_ONLY_KEYS = ("original_filename", "byte_length")
_ENVELOPE_REQUIRED_KEYS = (
    "schema_id",
    "schema_version",
    "artifact_class",
    "machine_generated",
    "staging_locus",
    "staging_non_admission",
    "chronicle_admitted",
    "bridge_posture",
    "ig02_b",
    "source_only",
    "non_admission",
    "contract_note",
    "staging_content_sha256",
)
_ENVELOPE_ALLOWED_KEYS = frozenset(_ENVELOPE_REQUIRED_KEYS)
_IG02_B_ALLOWED_KEYS = frozenset({"disposition", "reasons"})
_NON_ADMISSION_ALLOWED_KEYS = frozenset(NON_ADMISSION)
_SOURCE_ONLY_ALLOWED_KEYS = frozenset(_SOURCE_ONLY_DIRECT_KEYS + ("provenance",))
_HEX64 = frozenset("0123456789abcdef")
_FORBIDDEN_ENVELOPE_KEYS = frozenset(
    {
        "Observer Status",
        "observer_status",
        "REGISTERED",
        "registered",
        "PENDING",
        "pending",
        "APPROVED",
        "approved",
        "Summary",
        "summary",
        "Personal Observation",
        "personal_observation",
        "Keywords",
        "keywords",
        "Visual Motifs",
        "visual_motifs",
        "Confidence",
        "confidence",
        "chronicle_id",
        "chronicle_canonical_id",
        "chronicle_filename",
        "canonical_chronicle_id",
        "Observer-approved",
        "observer_approved",
        "human_approval",
        "verified",
        "verified_provenance",
        "provenance_status",
        "execution_permission",
        "execution_authorized",
        "runtime_permission",
        "publication_status",
        "Stage 6",
        "stage6",
        "cad_vortex_inventory_id",
        "cad_vortex_source_dump_id",
        "COMPATIBLE",
        "ELIGIBLE",
        "ADMITTED",
        "FORWARDABLE",
        "generated_at",
        "created_at",
        "staged_at",
        "stamped_at",
        "now",
    }
)


class CADNonAdmittedStagingTransformError(ValueError):
    """Fail-closed rejection of a non-stageable candidate or invalid envelope."""

    def __init__(
        self,
        code: str,
        message: str,
        *,
        reasons: tuple[str, ...] = (),
    ) -> None:
        super().__init__(f"{code}: {message}")
        self.code = code
        self.reasons = reasons


def build_non_admitted_staging_envelope(
    candidate: Mapping[str, Any],
) -> dict[str, Any]:
    """Build one in-memory AI_Lab-local non-admitted staging envelope.

    Reuses `validate_cad_observation_candidate`. Does not mutate the
    candidate. Does not write filesystem, Chronicle, or CAD state.
    """
    if not isinstance(candidate, Mapping):
        raise CADNonAdmittedStagingTransformError(
            ERROR_CANDIDATE_NOT_MAPPING,
            "candidate must be a mapping",
        )

    result = validate_cad_observation_candidate(candidate)
    if result.disposition == DISPOSITION_INCOMPATIBLE:
        raise CADNonAdmittedStagingTransformError(
            ERROR_STAGING_BLOCKED_INCOMPATIBLE,
            "IG-02-B disposition INCOMPATIBLE blocks non-admitted staging",
            reasons=result.reasons,
        )
    if result.disposition == DISPOSITION_UNRESOLVED:
        raise CADNonAdmittedStagingTransformError(
            ERROR_STAGING_BLOCKED_UNRESOLVED,
            "IG-02-B disposition UNRESOLVED blocks non-admitted staging",
            reasons=result.reasons,
        )
    if result.disposition != DISPOSITION_COMPATIBILITY_NOT_ESTABLISHED:
        raise CADNonAdmittedStagingTransformError(
            ERROR_ENVELOPE_INVALID,
            "IG-02-B returned an unauthorized disposition for M1",
            reasons=(result.disposition,) + result.reasons,
        )

    schema_version = candidate.get("schema_version")
    if schema_version != M1_SUPPORTED_SCHEMA_VERSION:
        raise CADNonAdmittedStagingTransformError(
            ERROR_STAGING_BLOCKED_UNSUPPORTED_SCHEMA_VERSION,
            "M1 v0 supports only cad-vortex-observation-candidate-v2",
            reasons=("unsupported_schema_version_for_m1",),
        )

    if candidate.get("admissibility_label") != LABEL_ACCEPTED_FOR_STRUCTURED_OBSERVATION:
        raise CADNonAdmittedStagingTransformError(
            ERROR_STAGING_BLOCKED_MISSING_ACCEPTED_CAD_POSTURE,
            "M1 v0 requires CAD admissibility_label accepted-for-structured-observation",
            reasons=("missing_accepted_cad_posture",),
        )

    if candidate.get("admissibility_posture") != BRIDGE_POSTURE:
        raise CADNonAdmittedStagingTransformError(
            ERROR_STAGING_BLOCKED_BRIDGE_POSTURE,
            "M1 v0 requires CAD admissibility_posture BRIDGE_INADMISSIBLE",
            reasons=("bridge_posture_not_preserved",),
        )

    source_only = _copy_source_only(candidate)
    envelope: dict[str, Any] = {
        "schema_id": SCHEMA_ID,
        "schema_version": SCHEMA_VERSION,
        "artifact_class": ARTIFACT_CLASS,
        "machine_generated": True,
        "staging_locus": STAGING_LOCUS,
        "staging_non_admission": True,
        "chronicle_admitted": False,
        "bridge_posture": BRIDGE_POSTURE,
        "ig02_b": {
            "disposition": DISPOSITION_COMPATIBILITY_NOT_ESTABLISHED,
            "reasons": list(result.reasons),
        },
        "source_only": source_only,
        "non_admission": dict(NON_ADMISSION),
        "contract_note": CONTRACT_NOTE,
    }
    envelope["staging_content_sha256"] = _staging_content_sha256(envelope)
    return validate_non_admitted_staging_envelope(envelope)


def validate_non_admitted_staging_envelope(
    envelope: Mapping[str, Any],
) -> dict[str, Any]:
    """Validate one in-memory non-admitted staging envelope structurally.

    Returns a new mapping. Does not persist, admit, or verify truth.
    """
    if not isinstance(envelope, Mapping):
        raise CADNonAdmittedStagingTransformError(
            ERROR_ENVELOPE_NOT_MAPPING,
            "envelope must be a mapping",
        )

    keys = {str(key) for key in envelope.keys()}
    extra = keys - _ENVELOPE_ALLOWED_KEYS
    if extra:
        raise CADNonAdmittedStagingTransformError(
            ERROR_ENVELOPE_FORBIDDEN_FIELD,
            "unsupported envelope field: " + ", ".join(sorted(extra)),
            reasons=tuple(sorted(extra)),
        )
    missing = [key for key in _ENVELOPE_REQUIRED_KEYS if key not in envelope]
    if missing:
        raise CADNonAdmittedStagingTransformError(
            ERROR_ENVELOPE_INVALID,
            "missing envelope field: " + ", ".join(missing),
            reasons=tuple(missing),
        )

    _reject_forbidden_keys(envelope)

    _require_const(envelope, "schema_id", SCHEMA_ID)
    _require_const(envelope, "schema_version", SCHEMA_VERSION)
    _require_const(envelope, "artifact_class", ARTIFACT_CLASS)
    _require_const(envelope, "machine_generated", True)
    _require_const(envelope, "staging_locus", STAGING_LOCUS)
    _require_const(envelope, "staging_non_admission", True)
    _require_const(envelope, "chronicle_admitted", False)
    _require_const(envelope, "bridge_posture", BRIDGE_POSTURE)
    _require_const(envelope, "contract_note", CONTRACT_NOTE)

    ig02_b = envelope["ig02_b"]
    if not isinstance(ig02_b, Mapping):
        raise CADNonAdmittedStagingTransformError(
            ERROR_ENVELOPE_INVALID,
            "ig02_b must be a mapping",
        )
    ig02_keys = {str(key) for key in ig02_b.keys()}
    if ig02_keys - _IG02_B_ALLOWED_KEYS:
        raise CADNonAdmittedStagingTransformError(
            ERROR_ENVELOPE_FORBIDDEN_FIELD,
            "unsupported ig02_b field",
        )
    if "disposition" not in ig02_b or "reasons" not in ig02_b:
        raise CADNonAdmittedStagingTransformError(
            ERROR_ENVELOPE_INVALID,
            "ig02_b must include disposition and reasons",
        )
    _require_const(ig02_b, "disposition", DISPOSITION_COMPATIBILITY_NOT_ESTABLISHED)
    reasons = ig02_b["reasons"]
    if not isinstance(reasons, list) or any(not isinstance(item, str) for item in reasons):
        raise CADNonAdmittedStagingTransformError(
            ERROR_ENVELOPE_INVALID,
            "ig02_b.reasons must be a list of strings",
        )
    if tuple(reasons) != (REASON_NO_POSITIVE_COMPATIBILITY_RULE,):
        raise CADNonAdmittedStagingTransformError(
            ERROR_ENVELOPE_INVALID,
            "ig02_b.reasons must remain the exact non-positive IG-02-B reasons",
        )

    source_only = envelope["source_only"]
    if not isinstance(source_only, Mapping):
        raise CADNonAdmittedStagingTransformError(
            ERROR_ENVELOPE_INVALID,
            "source_only must be a mapping",
        )
    source_keys = {str(key) for key in source_only.keys()}
    extra_source = source_keys - _SOURCE_ONLY_ALLOWED_KEYS
    if extra_source:
        raise CADNonAdmittedStagingTransformError(
            ERROR_ENVELOPE_FORBIDDEN_FIELD,
            "unsupported source_only field: " + ", ".join(sorted(extra_source)),
            reasons=tuple(sorted(extra_source)),
        )
    if source_only.get("schema_version") != M1_SUPPORTED_SCHEMA_VERSION:
        raise CADNonAdmittedStagingTransformError(
            ERROR_ENVELOPE_INVALID,
            "source_only.schema_version must be cad-vortex-observation-candidate-v2",
        )
    if source_only.get("admissibility_label") != LABEL_ACCEPTED_FOR_STRUCTURED_OBSERVATION:
        raise CADNonAdmittedStagingTransformError(
            ERROR_ENVELOPE_INVALID,
            "source_only.admissibility_label must remain a CAD structural label only",
        )
    if source_only.get("admissibility_posture") != BRIDGE_POSTURE:
        raise CADNonAdmittedStagingTransformError(
            ERROR_ENVELOPE_INVALID,
            "source_only.admissibility_posture must remain BRIDGE_INADMISSIBLE",
        )
    lineage = source_only.get("lineage")
    if not isinstance(lineage, Mapping) or lineage.get("kind") != "era_claimed":
        raise CADNonAdmittedStagingTransformError(
            ERROR_ENVELOPE_INVALID,
            "source_only.lineage must remain claimed era_claimed lineage",
        )

    non_admission = envelope["non_admission"]
    if not isinstance(non_admission, Mapping):
        raise CADNonAdmittedStagingTransformError(
            ERROR_ENVELOPE_INVALID,
            "non_admission must be a mapping",
        )
    non_admission_keys = {str(key) for key in non_admission.keys()}
    if non_admission_keys != _NON_ADMISSION_ALLOWED_KEYS:
        raise CADNonAdmittedStagingTransformError(
            ERROR_ENVELOPE_INVALID,
            "non_admission flags must be the exact frozen nonclaim block",
        )
    for key, expected in NON_ADMISSION.items():
        if non_admission.get(key) is not expected:
            raise CADNonAdmittedStagingTransformError(
                ERROR_ENVELOPE_INVALID,
                f"non_admission.{key} must be {expected}",
            )

    digest = envelope["staging_content_sha256"]
    if not isinstance(digest, str) or len(digest) != 64 or any(
        char not in _HEX64 for char in digest
    ):
        raise CADNonAdmittedStagingTransformError(
            ERROR_ENVELOPE_INVALID,
            "staging_content_sha256 must be a lowercase SHA-256 hex digest",
        )

    normalized = _normalize_envelope(envelope)
    expected = _staging_content_sha256(normalized)
    if normalized["staging_content_sha256"] != expected:
        raise CADNonAdmittedStagingTransformError(
            ERROR_ENVELOPE_HASH_MISMATCH,
            "staging_content_sha256 does not match canonical staging content",
        )
    return normalized


def _copy_source_only(candidate: Mapping[str, Any]) -> dict[str, Any]:
    source_only: dict[str, Any] = {}
    for key in _SOURCE_ONLY_DIRECT_KEYS:
        if key in candidate:
            source_only[key] = copy.deepcopy(candidate[key])
    provenance = candidate.get("provenance") if "provenance" in candidate else None
    if isinstance(provenance, Mapping):
        copied: dict[str, Any] = {}
        for key in _PROVENANCE_SOURCE_ONLY_KEYS:
            if key in provenance:
                copied[key] = copy.deepcopy(provenance[key])
        if copied:
            source_only["provenance"] = copied
    return source_only


def _normalize_envelope(envelope: Mapping[str, Any]) -> dict[str, Any]:
    source_only_in = envelope["source_only"]
    source_only: dict[str, Any] = {}
    for key in _SOURCE_ONLY_DIRECT_KEYS:
        if key in source_only_in:
            source_only[key] = copy.deepcopy(source_only_in[key])
    if "provenance" in source_only_in:
        source_only["provenance"] = copy.deepcopy(source_only_in["provenance"])
    return {
        "schema_id": envelope["schema_id"],
        "schema_version": envelope["schema_version"],
        "artifact_class": envelope["artifact_class"],
        "machine_generated": envelope["machine_generated"],
        "staging_locus": envelope["staging_locus"],
        "staging_non_admission": envelope["staging_non_admission"],
        "chronicle_admitted": envelope["chronicle_admitted"],
        "bridge_posture": envelope["bridge_posture"],
        "ig02_b": {
            "disposition": envelope["ig02_b"]["disposition"],
            "reasons": list(envelope["ig02_b"]["reasons"]),
        },
        "source_only": source_only,
        "non_admission": {
            key: envelope["non_admission"][key] for key in NON_ADMISSION
        },
        "contract_note": envelope["contract_note"],
        "staging_content_sha256": envelope["staging_content_sha256"],
    }


def _staging_content_sha256(envelope: Mapping[str, Any]) -> str:
    content = {key: value for key, value in envelope.items() if key != "staging_content_sha256"}
    blob = json.dumps(
        content,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()


def _require_const(document: Mapping[str, Any], key: str, expected: Any) -> None:
    if document.get(key) != expected:
        raise CADNonAdmittedStagingTransformError(
            ERROR_ENVELOPE_INVALID,
            f"{key} must be {expected!r}",
        )


def _reject_forbidden_keys(node: Any) -> None:
    if isinstance(node, Mapping):
        keys = {str(key) for key in node.keys()}
        forbidden = keys & _FORBIDDEN_ENVELOPE_KEYS
        if forbidden:
            raise CADNonAdmittedStagingTransformError(
                ERROR_ENVELOPE_FORBIDDEN_FIELD,
                "forbidden envelope field: " + ", ".join(sorted(forbidden)),
                reasons=tuple(sorted(forbidden)),
            )
        for value in node.values():
            _reject_forbidden_keys(value)
    elif isinstance(node, list):
        for item in node:
            _reject_forbidden_keys(item)
