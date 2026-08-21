"""Deterministic local UTF-8 text intake. No network. No persistent store."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Mapping

from cad_vortex.model import (
    CONTENT_TYPE_UTF8_TEXT,
    LABEL_ACCEPTED,
    LABEL_QUARANTINED,
    LABEL_REFUSED,
    LABEL_UNSUPPORTED,
    LINEAGE_SCHEMA_VERSIONS,
    ObservationCandidate,
    RawReference,
    SCHEMA_VERSION,
    SOURCE_TYPE_LOCAL_FILE,
    raise_label,
)
from cad_vortex.normalize import (
    basename_of,
    canonicalize_source_reference,
    classify_non_local_source_type,
    expected_sha256_matches,
    extra_envelope_keys,
    identity_is_safe,
    ingested_at_is_utc,
    is_valid_utf8,
    lineage_requested,
    looks_like_era_inventory_reference,
    observation_candidate_id,
    observed_at_is_valid,
    parse_claimed_lineage,
    select_emitted_schema_version,
    sha256_hex,
    version_pins_match,
)


def ingest(envelope: Mapping[str, Any]) -> ObservationCandidate:
    """Accept one local UTF-8 text file plus a caller-supplied metadata envelope.

    Returns a structured observation candidate for every intake-policy outcome.
    Programming errors (wrong argument type) still raise.
    """
    if not isinstance(envelope, Mapping):
        raise TypeError("envelope must be a mapping")

    label = LABEL_ACCEPTED
    source_type_out: str | None = None
    source_reference_out: str | None = None
    ingested_at_out: str | None = None
    observed_at_out: str | None = None
    original_filename_out: str | None = None
    raw_sha256: str | None = None
    byte_length: int | None = None
    content_type: str | None = None
    raw_reference: RawReference | None = None
    readable_bytes: bytes | None = None
    claimed_lineage = None

    if extra_envelope_keys(envelope):
        label = raise_label(label, LABEL_REFUSED)
    if not version_pins_match(envelope):
        label = raise_label(label, LABEL_REFUSED)

    lineage_is_requested = lineage_requested(envelope)
    if lineage_is_requested:
        parsed_lineage = parse_claimed_lineage(envelope.get("lineage"))
        if parsed_lineage is None:
            label = raise_label(label, LABEL_REFUSED)
        else:
            claimed_lineage = parsed_lineage

    schema_pin = envelope.get("schema_version")
    if schema_pin == SCHEMA_VERSION and lineage_is_requested:
        label = raise_label(label, LABEL_REFUSED)
        claimed_lineage = None
    elif schema_pin in LINEAGE_SCHEMA_VERSIONS and not lineage_is_requested:
        label = raise_label(label, LABEL_REFUSED)

    source_type = envelope.get("source_type")
    source_reference = envelope.get("source_reference")
    original_filename = envelope.get("original_filename")
    ingested_at = envelope.get("ingested_at")
    observed_at = envelope.get("observed_at")
    expected_sha256 = envelope.get("expected_sha256")

    if original_filename is None or original_filename == "":
        original_filename_out = None
        label = raise_label(label, LABEL_REFUSED)
    elif not isinstance(original_filename, str):
        original_filename_out = None
        label = raise_label(label, LABEL_REFUSED)
    else:
        original_filename_out = original_filename

    if ingested_at is None or ingested_at == "":
        ingested_at_out = None
        label = raise_label(label, LABEL_REFUSED)
    elif ingested_at_is_utc(ingested_at):
        ingested_at_out = ingested_at
    else:
        ingested_at_out = None
        label = raise_label(label, LABEL_REFUSED)

    if observed_at is None:
        observed_at_out = None
    elif observed_at_is_valid(observed_at):
        observed_at_out = observed_at
    else:
        observed_at_out = None
        label = raise_label(label, LABEL_REFUSED)

    if source_type == SOURCE_TYPE_LOCAL_FILE:
        source_type_out = SOURCE_TYPE_LOCAL_FILE
    elif source_type is None or source_type == "":
        source_type_out = None
        label = raise_label(label, LABEL_REFUSED)
    else:
        source_type_out = None
        label = raise_label(label, classify_non_local_source_type(source_type))

    if source_reference is None or source_reference == "":
        source_reference_out = None
        label = raise_label(label, LABEL_REFUSED)
    elif looks_like_era_inventory_reference(source_reference):
        source_reference_out = None
        label = raise_label(label, LABEL_UNSUPPORTED)
    else:
        canonical = canonicalize_source_reference(source_reference)
        if canonical is None:
            source_reference_out = None
            label = raise_label(label, LABEL_REFUSED)
        else:
            source_reference_out = canonical
            if (
                original_filename_out is not None
                and original_filename_out != basename_of(canonical)
            ):
                label = raise_label(label, LABEL_REFUSED)

    if (
        source_type_out == SOURCE_TYPE_LOCAL_FILE
        and source_reference_out is not None
    ):
        path = Path(source_reference_out)
        try:
            is_directory = path.is_dir()
            is_file = path.is_file()
        except OSError:
            label = raise_label(label, LABEL_REFUSED)
        else:
            if is_directory:
                label = raise_label(label, LABEL_UNSUPPORTED)
            elif not is_file:
                label = raise_label(label, LABEL_REFUSED)
            else:
                try:
                    readable_bytes = path.read_bytes()
                except OSError:
                    label = raise_label(label, LABEL_REFUSED)
                else:
                    byte_length = len(readable_bytes)
                    raw_sha256 = sha256_hex(readable_bytes)
                    raw_reference = RawReference(
                        kind=SOURCE_TYPE_LOCAL_FILE,
                        source_reference=source_reference_out,
                        byte_length=byte_length,
                    )
                    if expected_sha256 is not None:
                        if not expected_sha256_matches(expected_sha256, raw_sha256):
                            label = raise_label(label, LABEL_REFUSED)
                    if byte_length == 0:
                        label = raise_label(label, LABEL_QUARANTINED)
                        content_type = CONTENT_TYPE_UTF8_TEXT
                    elif not is_valid_utf8(readable_bytes):
                        label = raise_label(label, LABEL_UNSUPPORTED)
                    else:
                        content_type = CONTENT_TYPE_UTF8_TEXT

    if claimed_lineage is not None:
        if raw_sha256 is None or claimed_lineage.era_sha256 != raw_sha256:
            label = raise_label(label, LABEL_REFUSED)
            claimed_lineage = None

    candidate_id = None
    if identity_is_safe(
        source_type=source_type_out,
        source_reference=source_reference_out,
        raw_sha256=raw_sha256,
    ):
        candidate_id = observation_candidate_id(
            raw_sha256=raw_sha256,
            source_reference=source_reference_out,
            source_type=source_type_out,
        )

    if label == LABEL_ACCEPTED and readable_bytes is None:
        label = LABEL_REFUSED

    return ObservationCandidate.build(
        observation_candidate_id=candidate_id,
        raw_sha256=raw_sha256,
        source_type=source_type_out,
        source_reference=source_reference_out,
        observed_at=observed_at_out,
        ingested_at=ingested_at_out,
        content_type=content_type,
        original_filename=original_filename_out,
        byte_length=byte_length,
        admissibility_label=label,
        raw_reference=raw_reference,
        lineage=claimed_lineage,
        schema_version=select_emitted_schema_version(schema_pin, claimed_lineage),
    )
