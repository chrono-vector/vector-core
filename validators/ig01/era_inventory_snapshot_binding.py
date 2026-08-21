"""IG-01-B pinned local ERA inventory-row binding v0.

Given an explicit caller-selected local ERA INVENTORY_MANIFEST.json path,
an explicit SHA-256 pin for those exact bytes, an explicit inventory_id,
caller-supplied source bytes, a CAD raw SHA-256, and a CAD era_claimed
lineage mapping, read that manifest file only, verify the pin, select
exactly one matching inventory row, and pass that row into accepted
IG-01-A correspondence.

This is offline/read-only structural binding. It is not a runtime ERA
reader, not ERA authenticity, not Git provenance, not source-file
loading, not review/admission, not CAD ingestion, and not execution.

PINNED_LOCAL_MANIFEST_ROW_CORRESPONDENCE_PASSED means only that the
caller-selected manifest bytes match the caller pin, the requested row
exists uniquely in those bytes, and accepted IG-01-A correspondence
passes for that row and the explicitly supplied bytes/CAD fields.
"""

from __future__ import annotations

import hashlib
import json
import re
from typing import Any, Mapping

from ig01.era_cad_claimed_lineage_verify import (
    DISPOSITION_PRESENTED_RECORD_CORRESPONDENCE_PASSED,
    validate_verification_result,
    verify_claimed_lineage_correspondence,
)

SCHEMA_ID = "era_inventory_snapshot_binding_result_v0"
SCHEMA_VERSION = 0
ARTIFACT_CLASS = "ERAInventorySnapshotBindingResult"
BRIDGE_POSTURE = "BRIDGE_INADMISSIBLE"
EXPECTED_MANIFEST_VERSION = "external-research-inventory-v1"
ENTRIES_FIELD = "entries"

DISPOSITION_MANIFEST_UNREADABLE = "MANIFEST_UNREADABLE"
DISPOSITION_MANIFEST_HASH_MISMATCH = "MANIFEST_HASH_MISMATCH"
DISPOSITION_MANIFEST_MALFORMED = "MANIFEST_MALFORMED"
DISPOSITION_INVENTORY_ID_NOT_FOUND = "INVENTORY_ID_NOT_FOUND"
DISPOSITION_INVENTORY_ID_AMBIGUOUS = "INVENTORY_ID_AMBIGUOUS"
DISPOSITION_CORRESPONDENCE_FAILED = "CORRESPONDENCE_FAILED"
DISPOSITION_PINNED_LOCAL_MANIFEST_ROW_CORRESPONDENCE_PASSED = (
    "PINNED_LOCAL_MANIFEST_ROW_CORRESPONDENCE_PASSED"
)

ALLOWED_DISPOSITIONS = frozenset(
    {
        DISPOSITION_MANIFEST_UNREADABLE,
        DISPOSITION_MANIFEST_HASH_MISMATCH,
        DISPOSITION_MANIFEST_MALFORMED,
        DISPOSITION_INVENTORY_ID_NOT_FOUND,
        DISPOSITION_INVENTORY_ID_AMBIGUOUS,
        DISPOSITION_CORRESPONDENCE_FAILED,
        DISPOSITION_PINNED_LOCAL_MANIFEST_ROW_CORRESPONDENCE_PASSED,
    }
)

NON_CLAIMS = {
    "does_not_claim_git_commit_provenance": True,
    "does_not_claim_era_authenticity": True,
    "does_not_claim_era_truth": True,
    "does_not_claim_human_review_admission": True,
    "does_not_claim_chronicle_admission": True,
    "does_not_claim_provenance_verified": True,
    "does_not_claim_bridge_admissible": True,
    "does_not_claim_cad_runtime_ingestion": True,
    "does_not_claim_execution": True,
    "does_not_claim_stage6": True,
    "does_not_modify_era": True,
    "does_not_modify_cad": True,
}

NOT_CHECKED = (
    "ERA Git HEAD / commit provenance",
    "ERA remote provenance",
    "selected source file path existence",
    "selected source file bytes on disk",
    "review_status authority",
    "external authenticity",
    "Chronicle admission",
    "CAD persistence",
    "runtime execution",
)

MANIFEST_KEYS = ("path", "expected_sha256", "observed_sha256")
RESULT_REQUIRED_KEYS = frozenset(
    {
        "schema_id",
        "schema_version",
        "artifact_class",
        "disposition",
        "manifest",
        "selected_inventory_id",
        "correspondence_result",
        "bridge_posture",
        "not_checked",
        "non_claims",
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
        "AUTHENTIC",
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


class ERAInventorySnapshotBindingError(ValueError):
    """Fail-closed rejection of an unusable snapshot-binding request."""


def bind_pinned_era_inventory_row_to_cad_claimed_lineage(
    manifest_path: Any,
    *,
    expected_manifest_sha256: Any,
    inventory_id: Any,
    source_bytes: Any,
    cad_raw_sha256: Any,
    cad_lineage: Any,
) -> dict[str, Any]:
    """Return a separate pinned local ERA inventory-row binding result.

    Reads only the caller-selected manifest file. Does not open the selected
    row relative_path, scan directories, read Git, import CAD, claim
    provenance, or change bridge posture.
    """
    path_text = _manifest_path_text(manifest_path)
    if not isinstance(expected_manifest_sha256, str) or _HEX64.fullmatch(
        expected_manifest_sha256
    ) is None:
        raise ERAInventorySnapshotBindingError(
            "expected_manifest_sha256 must be lowercase 64-hex"
        )
    if not isinstance(inventory_id, str) or _ERA_INVENTORY_ID_RE.fullmatch(
        inventory_id
    ) is None:
        raise ERAInventorySnapshotBindingError(
            "inventory_id must match inv-NNNNN"
        )
    if isinstance(source_bytes, bytearray) or not isinstance(source_bytes, bytes):
        raise ERAInventorySnapshotBindingError("source_bytes must be exact bytes")
    if not isinstance(cad_raw_sha256, str):
        raise ERAInventorySnapshotBindingError("cad_raw_sha256 must be a string")
    if not isinstance(cad_lineage, Mapping):
        raise ERAInventorySnapshotBindingError("cad_lineage must be a mapping")

    raw = _read_manifest_bytes(path_text)
    if raw is None:
        return _result(
            DISPOSITION_MANIFEST_UNREADABLE,
            path_text,
            expected_manifest_sha256,
            None,
            None,
            None,
        )

    observed = hashlib.sha256(raw).hexdigest()
    if observed != expected_manifest_sha256:
        return _result(
            DISPOSITION_MANIFEST_HASH_MISMATCH,
            path_text,
            expected_manifest_sha256,
            observed,
            None,
            None,
        )

    payload = _parse_manifest(raw)
    if payload is None:
        return _result(
            DISPOSITION_MANIFEST_MALFORMED,
            path_text,
            expected_manifest_sha256,
            observed,
            None,
            None,
        )

    matches = [
        entry
        for entry in payload[ENTRIES_FIELD]
        if entry.get("inventory_id") == inventory_id
    ]
    if len(matches) == 0:
        return _result(
            DISPOSITION_INVENTORY_ID_NOT_FOUND,
            path_text,
            expected_manifest_sha256,
            observed,
            None,
            None,
        )
    if len(matches) != 1:
        return _result(
            DISPOSITION_INVENTORY_ID_AMBIGUOUS,
            path_text,
            expected_manifest_sha256,
            observed,
            None,
            None,
        )

    selected = matches[0]
    correspondence = verify_claimed_lineage_correspondence(
        selected,
        source_bytes,
        cad_raw_sha256,
        cad_lineage,
    )
    if correspondence["disposition"] == DISPOSITION_PRESENTED_RECORD_CORRESPONDENCE_PASSED:
        disposition = DISPOSITION_PINNED_LOCAL_MANIFEST_ROW_CORRESPONDENCE_PASSED
    else:
        disposition = DISPOSITION_CORRESPONDENCE_FAILED
    return _result(
        disposition,
        path_text,
        expected_manifest_sha256,
        observed,
        inventory_id,
        correspondence,
    )


def validate_snapshot_binding_result(result: Mapping[str, Any]) -> dict[str, Any]:
    """Validate one in-memory binding result. Return a separate copy."""
    if not isinstance(result, Mapping):
        raise ERAInventorySnapshotBindingError("result must be a mapping")
    keys = frozenset(str(key) for key in result.keys())
    if not RESULT_REQUIRED_KEYS.issubset(keys):
        raise ERAInventorySnapshotBindingError("result is missing required keys")
    extra = keys - RESULT_REQUIRED_KEYS
    if extra:
        raise ERAInventorySnapshotBindingError("result contains extra keys")
    forbidden = keys.intersection(FORBIDDEN_RESULT_KEYS)
    if forbidden:
        raise ERAInventorySnapshotBindingError("result contains forbidden keys")
    if result.get("schema_id") != SCHEMA_ID:
        raise ERAInventorySnapshotBindingError("schema_id mismatch")
    if result.get("schema_version") != SCHEMA_VERSION:
        raise ERAInventorySnapshotBindingError("schema_version mismatch")
    if result.get("artifact_class") != ARTIFACT_CLASS:
        raise ERAInventorySnapshotBindingError("artifact_class mismatch")
    if result.get("bridge_posture") != BRIDGE_POSTURE:
        raise ERAInventorySnapshotBindingError(
            "bridge_posture must remain BRIDGE_INADMISSIBLE"
        )
    disposition = result.get("disposition")
    if disposition not in ALLOWED_DISPOSITIONS:
        raise ERAInventorySnapshotBindingError(
            "disposition is not an allowed binding value"
        )
    _reject_authority_tokens(disposition)

    manifest = result.get("manifest")
    if not isinstance(manifest, Mapping):
        raise ERAInventorySnapshotBindingError("manifest must be a mapping")
    manifest_keys = frozenset(str(key) for key in manifest.keys())
    if manifest_keys != frozenset(MANIFEST_KEYS):
        raise ERAInventorySnapshotBindingError("manifest keys mismatch")
    for key in MANIFEST_KEYS:
        value = manifest.get(key)
        if value is not None and not isinstance(value, str):
            raise ERAInventorySnapshotBindingError(
                "manifest values must be string or null"
            )

    selected = result.get("selected_inventory_id")
    if selected is not None and not isinstance(selected, str):
        raise ERAInventorySnapshotBindingError(
            "selected_inventory_id must be string or null"
        )

    correspondence = result.get("correspondence_result")
    if correspondence is not None:
        if not isinstance(correspondence, Mapping):
            raise ERAInventorySnapshotBindingError(
                "correspondence_result must be a mapping or null"
            )
        nested = validate_verification_result(correspondence)
    else:
        nested = None

    if disposition == DISPOSITION_PINNED_LOCAL_MANIFEST_ROW_CORRESPONDENCE_PASSED:
        if selected is None or nested is None:
            raise ERAInventorySnapshotBindingError(
                "positive binding requires selected row and correspondence"
            )
        if nested["disposition"] != DISPOSITION_PRESENTED_RECORD_CORRESPONDENCE_PASSED:
            raise ERAInventorySnapshotBindingError(
                "positive binding requires passed IG-01-A correspondence"
            )
    elif disposition == DISPOSITION_CORRESPONDENCE_FAILED:
        if selected is None or nested is None:
            raise ERAInventorySnapshotBindingError(
                "correspondence failure requires selected row and correspondence"
            )
        if nested["disposition"] == DISPOSITION_PRESENTED_RECORD_CORRESPONDENCE_PASSED:
            raise ERAInventorySnapshotBindingError(
                "correspondence failure cannot wrap a passed IG-01-A result"
            )
    else:
        if selected is not None or nested is not None:
            raise ERAInventorySnapshotBindingError(
                "pre-correspondence dispositions cannot carry a trusted row"
            )

    not_checked = result.get("not_checked")
    if not isinstance(not_checked, list) or tuple(not_checked) != NOT_CHECKED:
        raise ERAInventorySnapshotBindingError("not_checked mismatch")

    non_claims = result.get("non_claims")
    if not isinstance(non_claims, Mapping):
        raise ERAInventorySnapshotBindingError("non_claims must be a mapping")
    if dict(non_claims) != NON_CLAIMS:
        raise ERAInventorySnapshotBindingError("non_claims mismatch")

    serialized = _dump_strings(result)
    if '"provenance_status":"verified"' in serialized:
        raise ERAInventorySnapshotBindingError(
            "result must not contain provenance_status=verified"
        )
    _reject_result_authority_fields(result)

    return {
        "schema_id": SCHEMA_ID,
        "schema_version": SCHEMA_VERSION,
        "artifact_class": ARTIFACT_CLASS,
        "disposition": disposition,
        "manifest": {
            key: manifest[key] if manifest[key] is None else str(manifest[key])
            for key in MANIFEST_KEYS
        },
        "selected_inventory_id": None if selected is None else str(selected),
        "correspondence_result": nested,
        "bridge_posture": BRIDGE_POSTURE,
        "not_checked": list(NOT_CHECKED),
        "non_claims": dict(NON_CLAIMS),
    }


def _manifest_path_text(manifest_path: Any) -> str:
    if isinstance(manifest_path, str):
        if manifest_path == "":
            raise ERAInventorySnapshotBindingError(
                "manifest_path must be a non-empty path"
            )
        return manifest_path
    if isinstance(manifest_path, (bytes, bytearray)):
        raise ERAInventorySnapshotBindingError("manifest_path must be a text path")
    fspath = getattr(manifest_path, "__fspath__", None)
    if not callable(fspath):
        raise ERAInventorySnapshotBindingError("manifest_path must be a path")
    converted = fspath()
    if not isinstance(converted, str) or converted == "":
        raise ERAInventorySnapshotBindingError("manifest_path must be a text path")
    return converted


def _read_manifest_bytes(path_text: str) -> bytes | None:
    try:
        with open(path_text, "rb") as handle:
            return handle.read()
    except OSError:
        return None


def _parse_manifest(raw: bytes) -> dict[str, Any] | None:
    try:
        text = raw.decode("utf-8")
        payload = json.loads(text)
    except (UnicodeDecodeError, json.JSONDecodeError):
        return None
    if not isinstance(payload, dict):
        return None
    if payload.get("manifest_version") != EXPECTED_MANIFEST_VERSION:
        return None
    entries = payload.get(ENTRIES_FIELD)
    if not isinstance(entries, list):
        return None
    if any(not isinstance(entry, dict) for entry in entries):
        return None
    return payload


def _result(
    disposition: str,
    path_text: str,
    expected_sha256: str | None,
    observed_sha256: str | None,
    selected_inventory_id: str | None,
    correspondence_result: dict[str, Any] | None,
) -> dict[str, Any]:
    return {
        "schema_id": SCHEMA_ID,
        "schema_version": SCHEMA_VERSION,
        "artifact_class": ARTIFACT_CLASS,
        "disposition": disposition,
        "manifest": {
            "path": path_text,
            "expected_sha256": expected_sha256,
            "observed_sha256": observed_sha256,
        },
        "selected_inventory_id": selected_inventory_id,
        "correspondence_result": correspondence_result,
        "bridge_posture": BRIDGE_POSTURE,
        "not_checked": list(NOT_CHECKED),
        "non_claims": dict(NON_CLAIMS),
    }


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
        return (
            str(value).lower()
            if value is not True and value is not False and value is not None
            else (
                "true"
                if value is True
                else "false"
                if value is False
                else "null"
            )
        )
    if isinstance(value, str):
        return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'
    return '""'


def _reject_authority_tokens(disposition: Any) -> None:
    if disposition in FORBIDDEN_RESULT_KEYS:
        raise ERAInventorySnapshotBindingError("forbidden disposition")


def _reject_result_authority_fields(result: Mapping[str, Any]) -> None:
    if "verified" in result:
        raise ERAInventorySnapshotBindingError("result must not contain verified")
    if result.get("admitted") is not None:
        raise ERAInventorySnapshotBindingError("result must not contain admitted")
    if result.get("execution_authorized") is not None:
        raise ERAInventorySnapshotBindingError(
            "result must not contain execution permission"
        )
    if result.get("execution_permission") is not None:
        raise ERAInventorySnapshotBindingError(
            "result must not contain execution permission"
        )
    provenance = result.get("provenance_status")
    if provenance == "verified":
        raise ERAInventorySnapshotBindingError(
            "result must not contain provenance_status=verified"
        )
