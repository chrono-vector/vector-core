"""IG-02-B pure in-memory CAD Observation Candidate compatibility validator.

Answers only whether one candidate mapping is demonstrably incompatible,
unresolved, or still compatibility-not-established under accepted IG-02-A.

Does not answer whether a candidate can be sent to Chronicle.
There is no positive compatibility class.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Mapping

DISPOSITION_INCOMPATIBLE = "INCOMPATIBLE"
DISPOSITION_UNRESOLVED = "UNRESOLVED"
DISPOSITION_COMPATIBILITY_NOT_ESTABLISHED = "COMPATIBILITY_NOT_ESTABLISHED"

REASON_CAD_REFUSED = "cad_refused"
REASON_CAD_UNSUPPORTED = "cad_unsupported"
REASON_CAD_QUARANTINED = "cad_quarantined"
REASON_MALFORMED_LINEAGE = "malformed_lineage"
REASON_UNKNOWN_SCHEMA_VERSION = "unknown_schema_version"
REASON_UNKNOWN_NORMALIZATION_VERSION = "unknown_normalization_version"
REASON_LINEAGE_HASH_MISMATCH = "lineage_hash_mismatch"
REASON_WRONG_PLANE_CHRONICLE_RECORD_V0 = "wrong_plane_chronicle_record_v0"
REASON_INTERPRETATION_LIKE_FIELD = "interpretation_like_field"
REASON_EXECUTION_PERMISSION_LIKE_FIELD = "execution_permission_like_field"
REASON_FABRICATED_CAD_VORTEX_INVENTORY_ID = "fabricated_cad_vortex_inventory_id"
REASON_FABRICATED_CAD_VORTEX_SOURCE_DUMP_ID = "fabricated_cad_vortex_source_dump_id"
REASON_VERIFIED_ERA_LINEAGE_CLAIM = "verified_era_lineage_claim"
REASON_INCONSISTENT_CANDIDATE_STRUCTURE = "inconsistent_candidate_structure"
REASON_NO_POSITIVE_COMPATIBILITY_RULE = "no_positive_compatibility_rule"

SCHEMA_V1 = "cad-vortex-observation-candidate-v1"
SCHEMA_V2 = "cad-vortex-observation-candidate-v2"
SCHEMA_V3 = "cad-vortex-observation-candidate-v3"
KNOWN_SCHEMA_VERSIONS = frozenset({SCHEMA_V1, SCHEMA_V2, SCHEMA_V3})
LINEAGE_SCHEMA_VERSIONS = frozenset({SCHEMA_V2, SCHEMA_V3})
NORMALIZATION_V1 = "cad-vortex-normalize-v1"
LINEAGE_KIND = "era_claimed"
LABEL_QUARANTINED = "quarantined"
LABEL_REFUSED = "refused"
LABEL_UNSUPPORTED = "unsupported"

_HEX64 = re.compile(r"^[0-9a-f]{64}$")
_ERA_INVENTORY_REF_RE = re.compile(r"^inv-[0-9]{5}$")
_ERA_SOURCE_DUMP_ID_RE = re.compile(r"^raw_[a-z0-9_]+_dump$")
_FORBIDDEN_REFERENCE_TOKENS = ("://", "http:", "https:", "ftp:", "file:")
_LINEAGE_REQUIRED_KEYS = frozenset(
    {
        "kind",
        "era_inventory_ref",
        "era_source_dump_id",
        "era_relative_path",
        "era_sha256",
    }
)

# Runtime ChronicleRecordV0 keys from AI_Lab governance/chronicle_schema_v0.py.
# Detection is key-based only; that module is not imported.
_CHRONICLE_RECORD_V0_KEYS = frozenset(
    {
        "timestamp",
        "request_id",
        "endpoint",
        "decision",
        "p_fail",
        "observer_gap",
        "observer_distrust",
        "confidence",
        "runtime_stability_score",
        "notes",
    }
)

_INTERPRETATION_LIKE_KEYS = frozenset(
    {
        "Personal Observation",
        "personal_observation",
        "Confidence",
        "confidence",
        "Summary",
        "summary",
        "Observed Narrative",
        "observed_narrative",
        "Keywords",
        "keywords",
        "Visual Motifs",
        "visual_motifs",
        "Observer Status",
        "observer_status",
        "REGISTERED",
        "registered",
        "Observer-approved",
        "observer_approved",
        "Observer Pending",
        "observer_pending",
        "coherence_score",
        "raw_text",
        "observer_approval",
        "chronicle_eligible",
        "chronicle_admitted",
        "forward_eligible",
        "forwarding_permission",
        "forwardable",
    }
)

_EXECUTION_PERMISSION_LIKE_KEYS = frozenset(
    {
        "recommended_handling",
        "execution_status",
        "execution_authorized",
        "permitted_actions",
        "permitted_if_separately_authorized",
        "in_bounds_if_later_authorized",
        "authorized_actions",
        "execute",
        "runtime_change",
        "guard_decision",
        "gate_decision",
        "executor_status",
    }
)

_VERIFIED_ERA_CLAIM_KEYS = frozenset(
    {
        "era_verified",
        "verified_era",
        "verified_era_lineage",
        "era_lineage_verified",
        "lineage_verified",
        "era_verification",
        "verified",
    }
)

_FABRICATED_INVENTORY_ID_KEY = "cad_vortex_inventory_id"
_FABRICATED_SOURCE_DUMP_ID_KEY = "cad_vortex_source_dump_id"


@dataclass(frozen=True)
class CompatibilityValidationResult:
    disposition: str
    reasons: tuple[str, ...]


def validate_cad_observation_candidate(
    candidate: Mapping[str, Any],
) -> CompatibilityValidationResult:
    """Evaluate one in-memory CAD Observation Candidate mapping.

    Deterministic. No filesystem, network, clock, ERA, or Chronicle input.
    """
    if not isinstance(candidate, Mapping):
        raise TypeError("candidate must be a mapping")

    incompatible: list[str] = []

    if _is_chronicle_record_v0_shaped(candidate):
        incompatible.append(REASON_WRONG_PLANE_CHRONICLE_RECORD_V0)
    if _mapping_tree_has_key(candidate, _FABRICATED_INVENTORY_ID_KEY):
        incompatible.append(REASON_FABRICATED_CAD_VORTEX_INVENTORY_ID)
    if _mapping_tree_has_key(candidate, _FABRICATED_SOURCE_DUMP_ID_KEY):
        incompatible.append(REASON_FABRICATED_CAD_VORTEX_SOURCE_DUMP_ID)
    if _mapping_tree_has_any_key(candidate, _INTERPRETATION_LIKE_KEYS):
        incompatible.append(REASON_INTERPRETATION_LIKE_FIELD)
    if _mapping_tree_has_any_key(candidate, _EXECUTION_PERMISSION_LIKE_KEYS):
        incompatible.append(REASON_EXECUTION_PERMISSION_LIKE_FIELD)
    if _claims_verified_era_lineage(candidate):
        incompatible.append(REASON_VERIFIED_ERA_LINEAGE_CLAIM)

    schema_version = candidate.get("schema_version")
    if schema_version not in KNOWN_SCHEMA_VERSIONS:
        incompatible.append(REASON_UNKNOWN_SCHEMA_VERSION)

    if candidate.get("normalization_version") != NORMALIZATION_V1:
        incompatible.append(REASON_UNKNOWN_NORMALIZATION_VERSION)

    label = candidate.get("admissibility_label")
    if label == LABEL_REFUSED:
        incompatible.append(REASON_CAD_REFUSED)
    elif label == LABEL_UNSUPPORTED:
        incompatible.append(REASON_CAD_UNSUPPORTED)

    lineage_value = candidate.get("lineage") if "lineage" in candidate else None
    lineage_present = "lineage" in candidate and lineage_value is not None
    if lineage_present and not _lineage_is_well_formed(lineage_value):
        incompatible.append(REASON_MALFORMED_LINEAGE)

    if _lineage_hash_mismatch(candidate, lineage_value if lineage_present else None):
        incompatible.append(REASON_LINEAGE_HASH_MISMATCH)

    if schema_version == SCHEMA_V1 and "lineage" in candidate:
        incompatible.append(REASON_INCONSISTENT_CANDIDATE_STRUCTURE)
    elif schema_version in LINEAGE_SCHEMA_VERSIONS and not lineage_present:
        incompatible.append(REASON_INCONSISTENT_CANDIDATE_STRUCTURE)

    if incompatible:
        return CompatibilityValidationResult(
            disposition=DISPOSITION_INCOMPATIBLE,
            reasons=tuple(incompatible),
        )

    if label == LABEL_QUARANTINED:
        return CompatibilityValidationResult(
            disposition=DISPOSITION_UNRESOLVED,
            reasons=(REASON_CAD_QUARANTINED,),
        )

    return CompatibilityValidationResult(
        disposition=DISPOSITION_COMPATIBILITY_NOT_ESTABLISHED,
        reasons=(REASON_NO_POSITIVE_COMPATIBILITY_RULE,),
    )


def _is_chronicle_record_v0_shaped(candidate: Mapping[str, Any]) -> bool:
    keys = {str(key) for key in candidate.keys()}
    if candidate.get("schema_version") == "chronicle-v0":
        return True
    return _CHRONICLE_RECORD_V0_KEYS.issubset(keys)


def _mapping_tree_has_key(node: Any, key: str) -> bool:
    if isinstance(node, Mapping):
        if key in node:
            return True
        return any(_mapping_tree_has_key(value, key) for value in node.values())
    if isinstance(node, list):
        return any(_mapping_tree_has_key(item, key) for item in node)
    return False


def _mapping_tree_has_any_key(node: Any, keys: frozenset[str]) -> bool:
    if isinstance(node, Mapping):
        if keys.intersection({str(key) for key in node.keys()}):
            return True
        return any(_mapping_tree_has_any_key(value, keys) for value in node.values())
    if isinstance(node, list):
        return any(_mapping_tree_has_any_key(item, keys) for item in node)
    return False


def _claims_verified_era_lineage(candidate: Mapping[str, Any]) -> bool:
    if _mapping_tree_has_any_key(candidate, _VERIFIED_ERA_CLAIM_KEYS):
        return True
    lineage = candidate.get("lineage")
    if not isinstance(lineage, Mapping):
        return False
    kind = lineage.get("kind")
    if not isinstance(kind, str) or kind == LINEAGE_KIND:
        return False
    lowered = kind.lower()
    return lowered == "era_verified" or "verif" in lowered


def _lineage_is_well_formed(value: Any) -> bool:
    if not isinstance(value, Mapping):
        return False
    keys = frozenset(str(key) for key in value.keys())
    if keys != _LINEAGE_REQUIRED_KEYS:
        return False
    if value.get("kind") != LINEAGE_KIND:
        return False
    inventory_ref = value.get("era_inventory_ref")
    dump_id = value.get("era_source_dump_id")
    digest = value.get("era_sha256")
    if not isinstance(inventory_ref, str) or _ERA_INVENTORY_REF_RE.fullmatch(inventory_ref) is None:
        return False
    if not isinstance(dump_id, str) or _ERA_SOURCE_DUMP_ID_RE.fullmatch(dump_id) is None:
        return False
    if _canonicalize_era_relative_path(value.get("era_relative_path")) is None:
        return False
    if not isinstance(digest, str) or _HEX64.fullmatch(digest) is None:
        return False
    return True


def _canonicalize_era_relative_path(value: Any) -> str | None:
    if not isinstance(value, str) or value == "":
        return None
    canonical = value.replace("\\", "/")
    if canonical.startswith("/"):
        return None
    if len(canonical) >= 2 and canonical[0].isalpha() and canonical[1] == ":":
        return None
    lowered = canonical.lower()
    if any(token in lowered for token in _FORBIDDEN_REFERENCE_TOKENS):
        return None
    segments = canonical.split("/")
    if any(segment in ("", ".", "..") for segment in segments):
        return None
    return canonical


def _lineage_hash_mismatch(candidate: Mapping[str, Any], lineage: Any) -> bool:
    if not isinstance(lineage, Mapping):
        return False
    raw_sha256 = candidate.get("raw_sha256")
    era_sha256 = lineage.get("era_sha256")
    if not isinstance(raw_sha256, str) or not isinstance(era_sha256, str):
        return False
    if raw_sha256 == "" or era_sha256 == "":
        return False
    return era_sha256 != raw_sha256
