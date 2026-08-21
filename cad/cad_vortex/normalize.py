"""Deterministic v1 normalization helpers. No clock. No network. No rewrite."""

from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timedelta
from typing import Any, Mapping

from cad_vortex.model import (
    CANDIDATE_ID_PREFIX,
    ClaimedLineage,
    LINEAGE_KIND,
    NORMALIZATION_VERSION,
    SCHEMA_VERSION,
    SCHEMA_VERSION_V2,
    SCHEMA_VERSION_V3,
    SOURCE_TYPE_LOCAL_FILE,
)

_FORBIDDEN_REFERENCE_TOKENS = ("://", "http:", "https:", "ftp:", "file:")
_HEX64 = re.compile(r"^[0-9a-f]{64}$")
_ALLOWED_ENVELOPE_KEYS = frozenset(
    {
        "source_type",
        "source_reference",
        "original_filename",
        "ingested_at",
        "observed_at",
        "expected_sha256",
        "schema_version",
        "normalization_version",
        "lineage",
    }
)
_ALLOWED_SCHEMA_PINS = frozenset({SCHEMA_VERSION, SCHEMA_VERSION_V2, SCHEMA_VERSION_V3})
_LINEAGE_REQUIRED_KEYS = frozenset(
    {
        "kind",
        "era_inventory_ref",
        "era_source_dump_id",
        "era_relative_path",
        "era_sha256",
    }
)
_ERA_INVENTORY_REF_RE = re.compile(r"^inv-[0-9]{5}$")
_ERA_SOURCE_DUMP_ID_RE = re.compile(r"^raw_[a-z0-9_]+_dump$")
_NETWORK_SOURCE_TYPES = frozenset(
    {
        "url",
        "http",
        "https",
        "ftp",
        "file",
        "live",
        "network",
        "api",
        "social",
        "web",
        "http_url",
        "live_source",
    }
)
_ERA_SOURCE_TYPES = frozenset(
    {
        "era",
        "era_inventory",
        "era_inventory_ref",
        "inventory",
        "cv_inventory",
        "preservation_inventory",
    }
)
_ERA_REF_RE = re.compile(r"^(inv|cv-inv|cv-dump)-\d{8}-")


def sha256_hex(data: bytes) -> str:
    """SHA-256 of exact bytes. Lowercase 64-character hex. No pre-hash rewrite."""
    return hashlib.sha256(data).hexdigest()


def canonicalize_source_reference(value: Any) -> str | None:
    """Return canonical source_reference, or None if the reference is not admissible.

    Allowed transformation: backslash to slash only.
    """
    if not isinstance(value, str) or value == "":
        return None
    canonical = value.replace("\\", "/")
    lowered = canonical.lower()
    if any(token in lowered for token in _FORBIDDEN_REFERENCE_TOKENS):
        return None
    for segment in canonical.split("/"):
        if segment in (".", ".."):
            return None
    return canonical


def basename_of(canonical_reference: str) -> str:
    return canonical_reference.rsplit("/", 1)[-1]


def parse_iso8601(value: Any) -> datetime | None:
    """Parse ISO-8601 with explicit offset or Z. Naive values return None.

    Parsing only. Does not read or generate current time.
    """
    if not isinstance(value, str) or value == "":
        return None
    candidate = value[:-1] + "+00:00" if value.endswith("Z") else value
    try:
        parsed = datetime.fromisoformat(candidate)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        return None
    # fromisoformat accepts aware datetimes; reject if offset cannot be computed.
    try:
        parsed.utcoffset()
    except Exception:
        return None
    return parsed


def ingested_at_is_utc(value: Any) -> bool:
    if not isinstance(value, str) or value == "":
        return False
    if not (value.endswith("Z") or value.endswith("+00:00")):
        return False
    parsed = parse_iso8601(value)
    if parsed is None:
        return False
    offset = parsed.utcoffset()
    return offset == timedelta(0)


def observed_at_is_valid(value: Any) -> bool:
    return parse_iso8601(value) is not None


def is_valid_utf8(data: bytes) -> bool:
    try:
        data.decode("utf-8")
    except UnicodeDecodeError:
        return False
    return True


def is_hex_sha256(value: Any) -> bool:
    if not isinstance(value, str):
        return False
    return bool(_HEX64.match(value.lower()))


def expected_sha256_matches(expected: Any, actual: str) -> bool:
    if not isinstance(expected, str):
        return False
    if not is_hex_sha256(expected):
        return False
    return expected.lower() == actual


def observation_candidate_id(raw_sha256: str, source_reference: str, source_type: str) -> str:
    """Identity from bytes + canonical source + frozen normalization version only."""
    identity = {
        "normalization_version": NORMALIZATION_VERSION,
        "raw_sha256": raw_sha256,
        "source_reference": source_reference,
        "source_type": source_type,
    }
    canonical_json = json.dumps(
        identity,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    )
    digest = hashlib.sha256(canonical_json.encode("utf-8")).hexdigest()
    return CANDIDATE_ID_PREFIX + digest[:32]


def extra_envelope_keys(envelope: Any) -> frozenset[str]:
    if not hasattr(envelope, "keys"):
        return frozenset()
    return frozenset(str(k) for k in envelope.keys()) - _ALLOWED_ENVELOPE_KEYS


def version_pins_match(envelope: Any) -> bool:
    schema_pin = envelope.get("schema_version")
    if schema_pin is not None and schema_pin not in _ALLOWED_SCHEMA_PINS:
        return False
    normalization_pin = envelope.get("normalization_version")
    if normalization_pin is not None and normalization_pin != NORMALIZATION_VERSION:
        return False
    return True


def select_emitted_schema_version(schema_pin: Any, lineage: ClaimedLineage | None) -> str:
    """Return the emitted candidate schema version.

    Missing lineage remains frozen v1. Present lineage defaults to accepted v2.
    v3 is emitted only when the caller explicitly pins it.
    """
    if lineage is None:
        return SCHEMA_VERSION
    if schema_pin == SCHEMA_VERSION_V3:
        return SCHEMA_VERSION_V3
    return SCHEMA_VERSION_V2


def lineage_requested(envelope: Any) -> bool:
    if not hasattr(envelope, "keys") or not hasattr(envelope, "get"):
        return False
    if "lineage" not in envelope:
        return False
    return envelope.get("lineage") is not None


def canonicalize_era_relative_path(value: Any) -> str | None:
    """Return a POSIX relative ERA path, or None if the value is not admissible.

    Allowed transformation: backslash to slash only. Does not read ERA.
    """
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


def parse_claimed_lineage(value: Any) -> ClaimedLineage | None:
    """Return claimed lineage if well-formed. None means malformed. Does not read ERA."""
    if not isinstance(value, Mapping):
        return None
    keys = frozenset(str(k) for k in value.keys())
    if keys != _LINEAGE_REQUIRED_KEYS:
        return None
    if value.get("kind") != LINEAGE_KIND:
        return None
    inventory_ref = value.get("era_inventory_ref")
    dump_id = value.get("era_source_dump_id")
    relative_path = value.get("era_relative_path")
    digest = value.get("era_sha256")
    if not isinstance(inventory_ref, str) or _ERA_INVENTORY_REF_RE.fullmatch(inventory_ref) is None:
        return None
    if not isinstance(dump_id, str) or _ERA_SOURCE_DUMP_ID_RE.fullmatch(dump_id) is None:
        return None
    canonical_path = canonicalize_era_relative_path(relative_path)
    if canonical_path is None:
        return None
    if not isinstance(digest, str) or _HEX64.fullmatch(digest) is None:
        return None
    return ClaimedLineage(
        era_inventory_ref=inventory_ref,
        era_source_dump_id=dump_id,
        era_relative_path=canonical_path,
        era_sha256=digest,
    )


def classify_non_local_source_type(source_type: Any) -> str:
    """Return refused or unsupported for a non-local_file source_type."""
    if not isinstance(source_type, str) or source_type == "":
        return "refused"
    lowered = source_type.lower()
    if lowered in _NETWORK_SOURCE_TYPES:
        return "refused"
    if lowered in _ERA_SOURCE_TYPES:
        return "unsupported"
    return "unsupported"


def looks_like_era_inventory_reference(source_reference: Any) -> bool:
    if not isinstance(source_reference, str) or source_reference == "":
        return False
    canonical = source_reference.replace("\\", "/")
    if "/" in canonical:
        return False
    return bool(_ERA_REF_RE.match(canonical))


def identity_is_safe(
    *,
    source_type: str | None,
    source_reference: str | None,
    raw_sha256: str | None,
) -> bool:
    return (
        source_type == SOURCE_TYPE_LOCAL_FILE
        and isinstance(source_reference, str)
        and source_reference != ""
        and canonicalize_source_reference(source_reference) == source_reference
        and isinstance(raw_sha256, str)
        and _HEX64.match(raw_sha256) is not None
    )
