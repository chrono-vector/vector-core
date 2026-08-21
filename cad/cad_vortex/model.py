"""Observation-candidate model. Frozen v1 plus additive v2/v3 claimed lineage."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

SCHEMA_VERSION = "cad-vortex-observation-candidate-v1"
SCHEMA_VERSION_V2 = "cad-vortex-observation-candidate-v2"
SCHEMA_VERSION_V3 = "cad-vortex-observation-candidate-v3"
NORMALIZATION_VERSION = "cad-vortex-normalize-v1"
LINEAGE_SCHEMA_VERSIONS = frozenset({SCHEMA_VERSION_V2, SCHEMA_VERSION_V3})
LINEAGE_KIND = "era_claimed"
ADMISSIBILITY_POSTURE = "BRIDGE_INADMISSIBLE"
OBSERVATION_POSTURE = "descriptive_only"
CONTENT_TYPE_UTF8_TEXT = "text/plain; charset=utf-8"
SOURCE_TYPE_LOCAL_FILE = "local_file"
CANDIDATE_ID_PREFIX = "cv-oc-v1-"

ADMISSIBILITY_LABELS = (
    "accepted-for-structured-observation",
    "quarantined",
    "refused",
    "unsupported",
)

LABEL_ACCEPTED = "accepted-for-structured-observation"
LABEL_QUARANTINED = "quarantined"
LABEL_REFUSED = "refused"
LABEL_UNSUPPORTED = "unsupported"

_LABEL_RANK = {
    LABEL_ACCEPTED: 0,
    LABEL_QUARANTINED: 1,
    LABEL_UNSUPPORTED: 2,
    LABEL_REFUSED: 3,
}


def raise_label(current: str, incoming: str) -> str:
    """Return the more severe admissibility label. Never upgrades toward accepted."""
    if _LABEL_RANK[incoming] > _LABEL_RANK[current]:
        return incoming
    return current


@dataclass(frozen=True)
class Provenance:
    original_filename: str | None
    byte_length: int | None

    def to_dict(self) -> dict[str, Any]:
        return {
            "original_filename": self.original_filename,
            "byte_length": self.byte_length,
        }


@dataclass(frozen=True)
class ClaimedLineage:
    era_inventory_ref: str
    era_source_dump_id: str
    era_relative_path: str
    era_sha256: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "kind": LINEAGE_KIND,
            "era_inventory_ref": self.era_inventory_ref,
            "era_source_dump_id": self.era_source_dump_id,
            "era_relative_path": self.era_relative_path,
            "era_sha256": self.era_sha256,
        }


@dataclass(frozen=True)
class RawReference:
    kind: str
    source_reference: str
    byte_length: int

    def to_dict(self) -> dict[str, Any]:
        return {
            "kind": self.kind,
            "source_reference": self.source_reference,
            "byte_length": self.byte_length,
        }


@dataclass(frozen=True)
class ObservationCandidate:
    schema_version: str
    observation_candidate_id: str | None
    raw_sha256: str | None
    source_type: str | None
    source_reference: str | None
    observed_at: str | None
    ingested_at: str | None
    content_type: str | None
    normalization_version: str
    provenance: Provenance
    classification: list[Any]
    admissibility_label: str
    admissibility_posture: str
    observation_posture: str
    raw_reference: RawReference | None
    normalized_payload_reference: None
    lineage: ClaimedLineage | None = None

    def to_dict(self) -> dict[str, Any]:
        document: dict[str, Any] = {
            "schema_version": self.schema_version,
            "observation_candidate_id": self.observation_candidate_id,
            "raw_sha256": self.raw_sha256,
            "source_type": self.source_type,
            "source_reference": self.source_reference,
            "observed_at": self.observed_at,
            "ingested_at": self.ingested_at,
            "content_type": self.content_type,
            "normalization_version": self.normalization_version,
            "provenance": self.provenance.to_dict(),
        }
        if self.schema_version in LINEAGE_SCHEMA_VERSIONS and self.lineage is not None:
            document["lineage"] = self.lineage.to_dict()
        document["classification"] = list(self.classification)
        document["admissibility_label"] = self.admissibility_label
        document["admissibility_posture"] = self.admissibility_posture
        document["observation_posture"] = self.observation_posture
        document["raw_reference"] = (
            None if self.raw_reference is None else self.raw_reference.to_dict()
        )
        document["normalized_payload_reference"] = self.normalized_payload_reference
        return document

    @classmethod
    def build(
        cls,
        *,
        observation_candidate_id: str | None,
        raw_sha256: str | None,
        source_type: str | None,
        source_reference: str | None,
        observed_at: str | None,
        ingested_at: str | None,
        content_type: str | None,
        original_filename: str | None,
        byte_length: int | None,
        admissibility_label: str,
        raw_reference: RawReference | None,
        lineage: ClaimedLineage | None = None,
        schema_version: str | None = None,
    ) -> ObservationCandidate:
        if schema_version is None:
            schema_version = SCHEMA_VERSION_V2 if lineage is not None else SCHEMA_VERSION
        return cls(
            schema_version=schema_version,
            observation_candidate_id=observation_candidate_id,
            raw_sha256=raw_sha256,
            source_type=source_type,
            source_reference=source_reference,
            observed_at=observed_at,
            ingested_at=ingested_at,
            content_type=content_type,
            normalization_version=NORMALIZATION_VERSION,
            provenance=Provenance(
                original_filename=original_filename,
                byte_length=byte_length,
            ),
            classification=[],
            admissibility_label=admissibility_label,
            admissibility_posture=ADMISSIBILITY_POSTURE,
            observation_posture=OBSERVATION_POSTURE,
            raw_reference=raw_reference,
            normalized_payload_reference=None,
            lineage=lineage,
        )
