"""IG-01-A pure in-memory ERA→CAD claimed-lineage correspondence boundary v0.

Given an explicit caller-supplied ERA inventory-record mapping, exact source
bytes, a CAD raw SHA-256, and a CAD era_claimed lineage mapping, return a
separate in-memory correspondence result.

This is presented-record correspondence only. It is not live ERA lookup, not
ERA authenticity, not provenance verification, not review/admission, not CAD
ingestion, not Chronicle admission, and not execution authority.

PRESENTED_RECORD_CORRESPONDENCE_PASSED means only that presented bytes,
presented ERA-record identity/hash, CAD raw hash, and presented CAD
era_claimed fields are mutually consistent under this in-memory check.
"""

from __future__ import annotations

import hashlib
import re
from typing import Any, Mapping

SCHEMA_ID = "era_cad_claimed_lineage_verification_result_v0"
SCHEMA_VERSION = 0
ARTIFACT_CLASS = "ERACADClaimedLineageCorrespondenceResult"
BRIDGE_POSTURE = "BRIDGE_INADMISSIBLE"
LINEAGE_KIND = "era_claimed"

DISPOSITION_MALFORMED_INVENTORY_RECORD = "MALFORMED_INVENTORY_RECORD"
DISPOSITION_MALFORMED_CAD_LINEAGE = "MALFORMED_CAD_LINEAGE"
DISPOSITION_IDENTITY_INCONSISTENT = "IDENTITY_INCONSISTENT"
DISPOSITION_HASH_MISMATCH = "HASH_MISMATCH"
DISPOSITION_CORRESPONDENCE_NOT_ESTABLISHED = "CORRESPONDENCE_NOT_ESTABLISHED"
DISPOSITION_PRESENTED_RECORD_CORRESPONDENCE_PASSED = (
    "PRESENTED_RECORD_CORRESPONDENCE_PASSED"
)

ALLOWED_DISPOSITIONS = frozenset(
    {
        DISPOSITION_MALFORMED_INVENTORY_RECORD,
        DISPOSITION_MALFORMED_CAD_LINEAGE,
        DISPOSITION_IDENTITY_INCONSISTENT,
        DISPOSITION_HASH_MISMATCH,
        DISPOSITION_CORRESPONDENCE_NOT_ESTABLISHED,
        DISPOSITION_PRESENTED_RECORD_CORRESPONDENCE_PASSED,
    }
)

CHECK_PASSED = "passed"
CHECK_FAILED = "failed"
CHECK_NOT_CHECKED = "not_checked"
ALLOWED_CHECK_STATUSES = frozenset({CHECK_PASSED, CHECK_FAILED, CHECK_NOT_CHECKED})

CHECK_ERA_INVENTORY_RECORD_SHAPE = "era_inventory_record_shape"
CHECK_CAD_LINEAGE_SHAPE = "cad_lineage_shape"
CHECK_INVENTORY_ID_CORRESPONDENCE = "inventory_id_correspondence"
CHECK_SOURCE_DUMP_ID_CORRESPONDENCE = "source_dump_id_correspondence"
CHECK_RELATIVE_PATH_CORRESPONDENCE = "relative_path_correspondence"
CHECK_SOURCE_BYTES_SHA256 = "source_bytes_sha256"
CHECK_SOURCE_BYTES_ERA_HASH = "source_bytes_era_hash"
CHECK_SOURCE_BYTES_CAD_LINEAGE_HASH = "source_bytes_cad_lineage_hash"
CHECK_SOURCE_BYTES_CAD_RAW_HASH = "source_bytes_cad_raw_hash"
CHECK_ERA_HASH_CAD_LINEAGE_HASH = "era_hash_cad_lineage_hash"
CHECK_ERA_HASH_CAD_RAW_HASH = "era_hash_cad_raw_hash"
CHECK_CAD_LINEAGE_HASH_CAD_RAW_HASH = "cad_lineage_hash_cad_raw_hash"
CHECK_BRIDGE_POSTURE_PRESERVED = "bridge_posture_preserved"

CHECK_KEYS = (
    CHECK_ERA_INVENTORY_RECORD_SHAPE,
    CHECK_CAD_LINEAGE_SHAPE,
    CHECK_INVENTORY_ID_CORRESPONDENCE,
    CHECK_SOURCE_DUMP_ID_CORRESPONDENCE,
    CHECK_RELATIVE_PATH_CORRESPONDENCE,
    CHECK_SOURCE_BYTES_SHA256,
    CHECK_SOURCE_BYTES_ERA_HASH,
    CHECK_SOURCE_BYTES_CAD_LINEAGE_HASH,
    CHECK_SOURCE_BYTES_CAD_RAW_HASH,
    CHECK_ERA_HASH_CAD_LINEAGE_HASH,
    CHECK_ERA_HASH_CAD_RAW_HASH,
    CHECK_CAD_LINEAGE_HASH_CAD_RAW_HASH,
    CHECK_BRIDGE_POSTURE_PRESERVED,
)

ERA_REQUIRED_KEYS = (
    "inventory_id",
    "source_dump_id",
    "relative_path",
    "sha256",
)
CAD_LINEAGE_REQUIRED_KEYS = frozenset(
    {
        "kind",
        "era_inventory_ref",
        "era_source_dump_id",
        "era_relative_path",
        "era_sha256",
    }
)
CAD_AUTHORITY_KEYS = frozenset(
    {
        "assertion",
        "verified",
        "admitted",
        "era_verified",
        "verified_era",
        "verified_era_lineage",
        "era_lineage_verified",
        "lineage_verified",
        "era_verification",
        "provenance_status",
        "execution_authorized",
        "execution_permission",
        "bridge_admissible",
        "forwardable",
        "authorized",
    }
)

NON_CLAIMS = {
    "does_not_claim_live_era_row_existence": True,
    "does_not_claim_era_authenticity": True,
    "does_not_claim_era_truth": True,
    "does_not_claim_review_admission": True,
    "does_not_claim_chronicle_admission": True,
    "does_not_claim_provenance_verified": True,
    "does_not_claim_bridge_admissible": True,
    "does_not_claim_execution": True,
    "does_not_claim_stage6": True,
    "does_not_modify_cad": True,
    "does_not_modify_era": True,
}

NOT_CHECKED = (
    "live ERA manifest row existence",
    "ERA Git commit provenance",
    "ERA filesystem source path",
    "ERA review_status authority",
    "source archive authenticity",
    "Chronicle evidence admission",
    "CAD runtime ingestion",
    "CAD persistence",
    "execution authority",
    "Stage 6",
)

PRESENTED_KEYS = (
    "era_inventory_id",
    "era_source_dump_id",
    "era_relative_path",
    "era_sha256",
    "cad_era_inventory_ref",
    "cad_era_source_dump_id",
    "cad_era_relative_path",
    "cad_era_sha256",
    "cad_raw_sha256",
    "source_bytes_sha256",
)

RESULT_REQUIRED_KEYS = frozenset(
    {
        "schema_id",
        "schema_version",
        "artifact_class",
        "disposition",
        "checks",
        "bridge_posture",
        "not_checked",
        "non_claims",
        "presented",
    }
)
FORBIDDEN_RESULT_KEYS = frozenset(
    {
        "verified",
        "admitted",
        "era_verified",
        "provenance_status",
        "execution_authorized",
        "execution_permission",
        "bridge_admissible",
        "forwardable",
        "authorized",
        "executable",
        "BRIDGE_ADMISSIBLE",
        "VERIFIED",
        "ERA_VERIFIED",
        "PROVENANCE_VERIFIED",
        "ADMITTED",
        "FORWARDABLE",
        "EXECUTABLE",
        "AUTHORIZED",
    }
)

_HEX64 = re.compile(r"^[0-9a-f]{64}$")
_ERA_INVENTORY_ID_RE = re.compile(r"^inv-[0-9]{5}$")
_ERA_SOURCE_DUMP_ID_RE = re.compile(r"^raw_[a-z0-9_]+_dump$")
_FORBIDDEN_REFERENCE_TOKENS = ("://", "http:", "https:", "ftp:", "file:")
_HISTORICAL_INVENTORY_RE = re.compile(r"^inv-\d{8}-")
_HISTORICAL_DUMP_RE = re.compile(r"^dump-\d{8}-")
_CV_INVENTORY_PREFIX = "cv-inv-"
_CV_DUMP_PREFIX = "cv-dump-"


class ERACADClaimedLineageVerificationError(ValueError):
    """Fail-closed rejection of an unusable correspondence-check request."""


def verify_claimed_lineage_correspondence(
    era_inventory_record: Mapping[str, Any],
    source_bytes: bytes,
    cad_raw_sha256: str,
    cad_lineage: Mapping[str, Any],
) -> dict[str, Any]:
    """Return a separate in-memory claimed-lineage correspondence result.

    Does not mutate caller mappings or source bytes. Does not read ERA,
    import CAD, claim provenance, or change bridge posture.
    """
    if not isinstance(era_inventory_record, Mapping):
        raise ERACADClaimedLineageVerificationError(
            "era_inventory_record must be a mapping"
        )
    if isinstance(source_bytes, bytearray) or not isinstance(source_bytes, bytes):
        raise ERACADClaimedLineageVerificationError("source_bytes must be exact bytes")
    if not isinstance(cad_raw_sha256, str):
        raise ERACADClaimedLineageVerificationError("cad_raw_sha256 must be a string")
    if not isinstance(cad_lineage, Mapping):
        raise ERACADClaimedLineageVerificationError("cad_lineage must be a mapping")

    source_digest = hashlib.sha256(source_bytes).hexdigest()
    era_fields = _extract_era_fields(era_inventory_record)
    cad_fields = _extract_cad_fields(cad_lineage)
    cad_raw = cad_raw_sha256 if _HEX64.fullmatch(cad_raw_sha256) else None

    era_shape_ok = era_fields is not None
    cad_shape_ok = cad_fields is not None
    cad_raw_ok = cad_raw is not None

    checks: dict[str, dict[str, str]] = {
        CHECK_ERA_INVENTORY_RECORD_SHAPE: _check(era_shape_ok),
        CHECK_CAD_LINEAGE_SHAPE: _check(cad_shape_ok),
        CHECK_INVENTORY_ID_CORRESPONDENCE: _unchecked(),
        CHECK_SOURCE_DUMP_ID_CORRESPONDENCE: _unchecked(),
        CHECK_RELATIVE_PATH_CORRESPONDENCE: _unchecked(),
        CHECK_SOURCE_BYTES_SHA256: _status(CHECK_PASSED),
        CHECK_SOURCE_BYTES_ERA_HASH: _unchecked(),
        CHECK_SOURCE_BYTES_CAD_LINEAGE_HASH: _unchecked(),
        CHECK_SOURCE_BYTES_CAD_RAW_HASH: _unchecked(),
        CHECK_ERA_HASH_CAD_LINEAGE_HASH: _unchecked(),
        CHECK_ERA_HASH_CAD_RAW_HASH: _unchecked(),
        CHECK_CAD_LINEAGE_HASH_CAD_RAW_HASH: _unchecked(),
        CHECK_BRIDGE_POSTURE_PRESERVED: _status(CHECK_PASSED),
    }

    identity_ok = False
    hashes_ok = False
    if era_shape_ok and cad_shape_ok:
        assert era_fields is not None
        assert cad_fields is not None
        inventory_match = era_fields["inventory_id"] == cad_fields["era_inventory_ref"]
        dump_match = era_fields["source_dump_id"] == cad_fields["era_source_dump_id"]
        path_match = era_fields["relative_path"] == cad_fields["era_relative_path"]
        checks[CHECK_INVENTORY_ID_CORRESPONDENCE] = _check(inventory_match)
        checks[CHECK_SOURCE_DUMP_ID_CORRESPONDENCE] = _check(dump_match)
        checks[CHECK_RELATIVE_PATH_CORRESPONDENCE] = _check(path_match)
        identity_ok = inventory_match and dump_match and path_match

    if era_shape_ok:
        assert era_fields is not None
        checks[CHECK_SOURCE_BYTES_ERA_HASH] = _check(source_digest == era_fields["sha256"])
    if cad_shape_ok:
        assert cad_fields is not None
        checks[CHECK_SOURCE_BYTES_CAD_LINEAGE_HASH] = _check(
            source_digest == cad_fields["era_sha256"]
        )
    if cad_raw_ok:
        checks[CHECK_SOURCE_BYTES_CAD_RAW_HASH] = _check(source_digest == cad_raw)
    if era_shape_ok and cad_shape_ok:
        assert era_fields is not None
        assert cad_fields is not None
        checks[CHECK_ERA_HASH_CAD_LINEAGE_HASH] = _check(
            era_fields["sha256"] == cad_fields["era_sha256"]
        )
    if era_shape_ok and cad_raw_ok:
        assert era_fields is not None
        checks[CHECK_ERA_HASH_CAD_RAW_HASH] = _check(era_fields["sha256"] == cad_raw)
    if cad_shape_ok and cad_raw_ok:
        assert cad_fields is not None
        checks[CHECK_CAD_LINEAGE_HASH_CAD_RAW_HASH] = _check(
            cad_fields["era_sha256"] == cad_raw
        )

    hash_check_keys = (
        CHECK_SOURCE_BYTES_ERA_HASH,
        CHECK_SOURCE_BYTES_CAD_LINEAGE_HASH,
        CHECK_SOURCE_BYTES_CAD_RAW_HASH,
        CHECK_ERA_HASH_CAD_LINEAGE_HASH,
        CHECK_ERA_HASH_CAD_RAW_HASH,
        CHECK_CAD_LINEAGE_HASH_CAD_RAW_HASH,
    )
    if all(checks[key]["status"] != CHECK_NOT_CHECKED for key in hash_check_keys):
        hashes_ok = all(checks[key]["status"] == CHECK_PASSED for key in hash_check_keys)

    if not era_shape_ok:
        disposition = DISPOSITION_MALFORMED_INVENTORY_RECORD
    elif not cad_shape_ok:
        disposition = DISPOSITION_MALFORMED_CAD_LINEAGE
    elif not cad_raw_ok:
        disposition = DISPOSITION_CORRESPONDENCE_NOT_ESTABLISHED
    elif not identity_ok:
        disposition = DISPOSITION_IDENTITY_INCONSISTENT
    elif not hashes_ok:
        disposition = DISPOSITION_HASH_MISMATCH
    else:
        disposition = DISPOSITION_PRESENTED_RECORD_CORRESPONDENCE_PASSED

    presented = {
        "era_inventory_id": _string_or_none(era_inventory_record.get("inventory_id")),
        "era_source_dump_id": _string_or_none(era_inventory_record.get("source_dump_id")),
        "era_relative_path": era_fields["relative_path"] if era_fields else _string_or_none(
            era_inventory_record.get("relative_path")
        ),
        "era_sha256": _string_or_none(era_inventory_record.get("sha256")),
        "cad_era_inventory_ref": _string_or_none(cad_lineage.get("era_inventory_ref")),
        "cad_era_source_dump_id": _string_or_none(cad_lineage.get("era_source_dump_id")),
        "cad_era_relative_path": cad_fields["era_relative_path"] if cad_fields else _string_or_none(
            cad_lineage.get("era_relative_path")
        ),
        "cad_era_sha256": _string_or_none(cad_lineage.get("era_sha256")),
        "cad_raw_sha256": cad_raw_sha256,
        "source_bytes_sha256": source_digest,
    }

    return {
        "schema_id": SCHEMA_ID,
        "schema_version": SCHEMA_VERSION,
        "artifact_class": ARTIFACT_CLASS,
        "disposition": disposition,
        "checks": checks,
        "bridge_posture": BRIDGE_POSTURE,
        "not_checked": list(NOT_CHECKED),
        "non_claims": dict(NON_CLAIMS),
        "presented": presented,
    }


def validate_verification_result(result: Mapping[str, Any]) -> dict[str, Any]:
    """Validate one in-memory correspondence result. Return a separate copy."""
    if not isinstance(result, Mapping):
        raise ERACADClaimedLineageVerificationError("result must be a mapping")
    keys = frozenset(str(key) for key in result.keys())
    if not RESULT_REQUIRED_KEYS.issubset(keys):
        raise ERACADClaimedLineageVerificationError("result is missing required keys")
    extra = keys - RESULT_REQUIRED_KEYS
    if extra:
        raise ERACADClaimedLineageVerificationError("result contains extra keys")
    forbidden = keys.intersection(FORBIDDEN_RESULT_KEYS)
    if forbidden:
        raise ERACADClaimedLineageVerificationError("result contains forbidden keys")
    if result.get("schema_id") != SCHEMA_ID:
        raise ERACADClaimedLineageVerificationError("schema_id mismatch")
    if result.get("schema_version") != SCHEMA_VERSION:
        raise ERACADClaimedLineageVerificationError("schema_version mismatch")
    if result.get("artifact_class") != ARTIFACT_CLASS:
        raise ERACADClaimedLineageVerificationError("artifact_class mismatch")
    if result.get("bridge_posture") != BRIDGE_POSTURE:
        raise ERACADClaimedLineageVerificationError("bridge_posture must remain BRIDGE_INADMISSIBLE")
    disposition = result.get("disposition")
    if disposition not in ALLOWED_DISPOSITIONS:
        raise ERACADClaimedLineageVerificationError("disposition is not an allowed correspondence value")
    _reject_authority_tokens(disposition)

    checks = result.get("checks")
    if not isinstance(checks, Mapping):
        raise ERACADClaimedLineageVerificationError("checks must be a mapping")
    check_keys = frozenset(str(key) for key in checks.keys())
    if check_keys != frozenset(CHECK_KEYS):
        raise ERACADClaimedLineageVerificationError("checks keys mismatch")
    for key in CHECK_KEYS:
        record = checks.get(key)
        if not isinstance(record, Mapping):
            raise ERACADClaimedLineageVerificationError("check record must be a mapping")
        record_keys = frozenset(str(item) for item in record.keys())
        if record_keys != frozenset({"status"}):
            raise ERACADClaimedLineageVerificationError("check record keys mismatch")
        if record.get("status") not in ALLOWED_CHECK_STATUSES:
            raise ERACADClaimedLineageVerificationError("check status is invalid")

    not_checked = result.get("not_checked")
    if not isinstance(not_checked, list) or tuple(not_checked) != NOT_CHECKED:
        raise ERACADClaimedLineageVerificationError("not_checked mismatch")

    non_claims = result.get("non_claims")
    if not isinstance(non_claims, Mapping):
        raise ERACADClaimedLineageVerificationError("non_claims must be a mapping")
    if dict(non_claims) != NON_CLAIMS:
        raise ERACADClaimedLineageVerificationError("non_claims mismatch")

    presented = result.get("presented")
    if not isinstance(presented, Mapping):
        raise ERACADClaimedLineageVerificationError("presented must be a mapping")
    presented_keys = frozenset(str(key) for key in presented.keys())
    if presented_keys != frozenset(PRESENTED_KEYS):
        raise ERACADClaimedLineageVerificationError("presented keys mismatch")
    for key in PRESENTED_KEYS:
        value = presented.get(key)
        if value is not None and not isinstance(value, str):
            raise ERACADClaimedLineageVerificationError("presented values must be string or null")

    serialized = _dump_strings(result)
    if '"provenance_status":"verified"' in serialized:
        raise ERACADClaimedLineageVerificationError("result must not contain provenance_status=verified")
    _reject_result_authority_fields(result)

    return {
        "schema_id": SCHEMA_ID,
        "schema_version": SCHEMA_VERSION,
        "artifact_class": ARTIFACT_CLASS,
        "disposition": disposition,
        "checks": {
            key: {"status": str(checks[key]["status"])} for key in CHECK_KEYS
        },
        "bridge_posture": BRIDGE_POSTURE,
        "not_checked": list(NOT_CHECKED),
        "non_claims": dict(NON_CLAIMS),
        "presented": {
            key: presented[key] if presented[key] is None else str(presented[key])
            for key in PRESENTED_KEYS
        },
    }


def _extract_era_fields(record: Mapping[str, Any]) -> dict[str, str] | None:
    for key in ERA_REQUIRED_KEYS:
        if key not in record:
            return None
    inventory_id = record.get("inventory_id")
    source_dump_id = record.get("source_dump_id")
    relative_path = record.get("relative_path")
    digest = record.get("sha256")
    if not isinstance(inventory_id, str) or _ERA_INVENTORY_ID_RE.fullmatch(inventory_id) is None:
        return None
    if _is_historical_or_packaged_inventory_id(inventory_id):
        return None
    if not isinstance(source_dump_id, str) or _ERA_SOURCE_DUMP_ID_RE.fullmatch(source_dump_id) is None:
        return None
    if _is_historical_or_packaged_dump_id(source_dump_id):
        return None
    canonical_path = _canonicalize_relative_path(relative_path)
    if canonical_path is None:
        return None
    if not isinstance(digest, str) or _HEX64.fullmatch(digest) is None:
        return None
    return {
        "inventory_id": inventory_id,
        "source_dump_id": source_dump_id,
        "relative_path": canonical_path,
        "sha256": digest,
    }


def _extract_cad_fields(lineage: Mapping[str, Any]) -> dict[str, str] | None:
    keys = frozenset(str(key) for key in lineage.keys())
    if keys != CAD_LINEAGE_REQUIRED_KEYS:
        return None
    if keys.intersection(CAD_AUTHORITY_KEYS):
        return None
    if lineage.get("kind") != LINEAGE_KIND:
        return None
    inventory_ref = lineage.get("era_inventory_ref")
    dump_id = lineage.get("era_source_dump_id")
    relative_path = lineage.get("era_relative_path")
    digest = lineage.get("era_sha256")
    if not isinstance(inventory_ref, str) or _ERA_INVENTORY_ID_RE.fullmatch(inventory_ref) is None:
        return None
    if _is_historical_or_packaged_inventory_id(inventory_ref):
        return None
    if not isinstance(dump_id, str) or _ERA_SOURCE_DUMP_ID_RE.fullmatch(dump_id) is None:
        return None
    if _is_historical_or_packaged_dump_id(dump_id):
        return None
    canonical_path = _canonicalize_relative_path(relative_path)
    if canonical_path is None:
        return None
    if not isinstance(digest, str) or _HEX64.fullmatch(digest) is None:
        return None
    return {
        "era_inventory_ref": inventory_ref,
        "era_source_dump_id": dump_id,
        "era_relative_path": canonical_path,
        "era_sha256": digest,
    }


def _canonicalize_relative_path(value: Any) -> str | None:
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


def _is_historical_or_packaged_inventory_id(value: str) -> bool:
    if value.startswith(_CV_INVENTORY_PREFIX):
        return True
    return _HISTORICAL_INVENTORY_RE.fullmatch(value) is not None


def _is_historical_or_packaged_dump_id(value: str) -> bool:
    if value.startswith(_CV_DUMP_PREFIX):
        return True
    return _HISTORICAL_DUMP_RE.fullmatch(value) is not None


def _check(passed: bool) -> dict[str, str]:
    return _status(CHECK_PASSED if passed else CHECK_FAILED)


def _unchecked() -> dict[str, str]:
    return _status(CHECK_NOT_CHECKED)


def _status(status: str) -> dict[str, str]:
    return {"status": status}


def _string_or_none(value: Any) -> str | None:
    if isinstance(value, str):
        return value
    return None


def _dump_strings(value: Any) -> str:
    if isinstance(value, Mapping):
        items = ",".join(
            f'"{key}":{_dump_strings(item)}' for key, item in value.items()
        )
        return "{" + items + "}"
    if isinstance(value, list):
        items = ",".join(_dump_strings(item) for item in value)
        return "[" + items + "]"
    if isinstance(value, bool) or value is None or isinstance(value, (int, float)):
        return str(value).lower() if value is not True and value is not False and value is not None else (
            "true" if value is True else "false" if value is False else "null"
        )
    if isinstance(value, str):
        return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'
    return '""'


def _reject_authority_tokens(disposition: Any) -> None:
    if disposition in FORBIDDEN_RESULT_KEYS:
        raise ERACADClaimedLineageVerificationError("forbidden disposition")


def _reject_result_authority_fields(result: Mapping[str, Any]) -> None:
    if "verified" in result:
        raise ERACADClaimedLineageVerificationError("result must not contain verified")
    if result.get("admitted") is not None:
        raise ERACADClaimedLineageVerificationError("result must not contain admitted")
    if result.get("execution_authorized") is not None:
        raise ERACADClaimedLineageVerificationError("result must not contain execution permission")
    if result.get("execution_permission") is not None:
        raise ERACADClaimedLineageVerificationError("result must not contain execution permission")
    provenance = result.get("provenance_status")
    if provenance == "verified":
        raise ERACADClaimedLineageVerificationError("result must not contain provenance_status=verified")
