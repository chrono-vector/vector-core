"""VECTOR Verification Result Reference / Registry v0.

Deterministic, content-addressed, local persistence/reference layer for an
already-produced IG-05-A structural verification result.

Persisting a verification result makes it referable; it does not make the
verified subject true.

This is not evidence admission, not truth verification, not replay, not
Weaver invocation, and not Stage 6.
"""

from __future__ import annotations

import errno
import hashlib
import json
import os
from pathlib import Path
from typing import Any, Mapping, Union

SCHEMA_ID = "vector-verification-result-record-v0"
SCHEMA_VERSION = "0"
ARTIFACT_CLASS = "vector_verification_result_record"

VERIFICATION_KIND = "STRUCTURAL_DECISION_TRACE_VERIFICATION"
VERIFIER_BOUNDARY_ID = "ig05-a-decision-trace-structural-verification-v0"
IG05_A_RECORD_CLASS = "DecisionTraceStructuralVerificationResult"
IG05_A_VERIFICATION_SCOPE = "pure_in_memory_decision_trace_structural_check_v0"
IG05_A_DISPOSITION_PASSED = "STRUCTURAL_CHECK_PASSED"
IG05_A_DISPOSITION_FAILED = "STRUCTURAL_CHECK_FAILED"
IG05_A_CHECK_KEYS = (
    "schema_structure",
    "nonclaim_invariants",
    "verification_self_claim_protection",
    "pinned_bytes",
)
ALLOWED_CHECK_STATUSES = frozenset({"passed", "failed", "not_checked"})
ALLOWED_DISPOSITIONS = frozenset(
    {IG05_A_DISPOSITION_PASSED, IG05_A_DISPOSITION_FAILED}
)

LOCATOR_SCHEME = "vector-verification-result-local-v0"
RECORD_ID_PREFIX = "vvr-v0-"
RECORD_ID_DIGEST_LEN = 32
HEX_DIGITS = frozenset("0123456789abcdef")
SHA256_HEX_LEN = 64

DISPOSITION_DRY_RUN_READY = "DRY_RUN_READY"
DISPOSITION_WRITTEN = "VERIFICATION_RESULT_WRITTEN"
DISPOSITION_ALREADY_PRESENT = "ALREADY_PRESENT"
DISPOSITION_OUTPUT_COLLISION = "OUTPUT_COLLISION"

IG05_B_PROVENANCE_STATUS = "claimed"
IG05_B_CONTENT_ADDRESS_ALGORITHM = "sha256"

LIMITATIONS = (
    "local registry only",
    "no network/global resolver",
    "no truth verification",
    "no evidence admission",
    "no replay contract",
    "no automatic cleanup/retention policy",
    "no Weaver invocation",
)

NON_CLAIMS = {
    "persisted_result_is_not_verified_truth": True,
    "does_not_claim_external_world_truth": True,
    "does_not_claim_evidence_admission": True,
    "does_not_claim_execution_permission": True,
    "does_not_claim_replay_authorization": True,
    "does_not_claim_weaver_authorization": True,
    "does_not_claim_stage6_authority": True,
    "structural_check_passed_is_not_truth_verified": True,
    "locator_is_not_archive_authenticity": True,
    "content_address_is_not_truth": True,
}

_RECORD_REQUIRED_KEYS = (
    "schema_id",
    "schema_version",
    "artifact_class",
    "record_id",
    "decision_trace_id",
    "decision_trace_content_sha256",
    "verification_kind",
    "verifier_identity",
    "verification_result",
    "verification_result_content_sha256",
    "locator",
    "limitations",
    "non_claims",
    "truth_verified",
    "evidence_admitted",
    "execution_authorized",
    "replay_authorized",
    "weaver_invocation_authorized",
    "stage6_entered",
)
_RECORD_ALLOWED_KEYS = frozenset(_RECORD_REQUIRED_KEYS)
_VERIFIER_REQUIRED_KEYS = (
    "boundary_id",
    "record_class",
    "verification_scope",
)
_AUTHORITY_FALSE_KEYS = (
    "truth_verified",
    "evidence_admitted",
    "execution_authorized",
    "replay_authorized",
    "weaver_invocation_authorized",
    "stage6_entered",
)
_IG05_A_REQUIRED_KEYS = (
    "record_class",
    "verification_scope",
    "structural_disposition",
    "checks",
    "unchecked",
    "non_claims",
)
_JSON_NEWLINE = "\n"
_AUTHORITY_INFLATION_KEYS = frozenset(
    {
        *_AUTHORITY_FALSE_KEYS,
        "weaver_authorized",
        "stage_6_entered",
        "execute",
        "approved",
        "admitted",
        "replay",
        "weaver_invocation",
    }
)

PathLike = Union[str, os.PathLike[str], Path]


class VerificationResultRegistryError(ValueError):
    """Fail-closed rejection of an unusable verification-result registry request."""


def build_verification_result_record(
    decision_trace: Any,
    verification_result: Any,
    **extra: Any,
) -> dict[str, Any]:
    """Return one bounded Verification Result Record v0.

    Does not mutate caller-supplied inputs. Does not invent wall-clock time,
    UUIDs, machine identity, or absolute paths. Authority-inflation kwargs
    cannot make authority flags true.
    """
    _reject_true_authority_inflation(extra)
    trace_copy = _json_copy(_require_mapping(decision_trace, "decision_trace"))
    result_copy = _normalize_verification_result(verification_result)
    decision_trace_id = _decision_trace_id(trace_copy)
    trace_digest = _sha256_canonical(trace_copy)
    result_digest = _sha256_canonical(result_copy)
    verifier_identity = {
        "boundary_id": VERIFIER_BOUNDARY_ID,
        "record_class": result_copy["record_class"],
        "verification_scope": result_copy["verification_scope"],
    }
    identity_payload = {
        "schema_id": SCHEMA_ID,
        "schema_version": SCHEMA_VERSION,
        "artifact_class": ARTIFACT_CLASS,
        "decision_trace_id": decision_trace_id,
        "decision_trace_content_sha256": trace_digest,
        "verification_kind": VERIFICATION_KIND,
        "verifier_identity": verifier_identity,
        "verification_result": result_copy,
        "verification_result_content_sha256": result_digest,
        "limitations": list(LIMITATIONS),
        "non_claims": dict(NON_CLAIMS),
        "truth_verified": False,
        "evidence_admitted": False,
        "execution_authorized": False,
        "replay_authorized": False,
        "weaver_invocation_authorized": False,
        "stage6_entered": False,
    }
    record_id = _record_id_from_payload(identity_payload)
    record = {
        **identity_payload,
        "record_id": record_id,
        "locator": _locator_from_record_id(record_id),
    }
    return validate_verification_result_record(record)


def validate_verification_result_record(record: Mapping[str, Any]) -> dict[str, Any]:
    """Validate one in-memory Verification Result Record v0. Fail closed.

    Returns a new mapping containing only schema-authorized keys.
    Authority flags must remain false. Record ID and locator must match
    the deterministic derivation from semantic content.
    """
    if not isinstance(record, Mapping):
        raise VerificationResultRegistryError(
            "verification result record must be a mapping"
        )
    extra = {str(key) for key in record.keys()} - _RECORD_ALLOWED_KEYS
    if extra:
        raise VerificationResultRegistryError(
            "unsupported field: " + ", ".join(sorted(extra))
        )
    missing = [key for key in _RECORD_REQUIRED_KEYS if key not in record]
    if missing:
        raise VerificationResultRegistryError("missing field: " + ", ".join(missing))

    _require_const(record, "schema_id", SCHEMA_ID)
    _require_const(record, "schema_version", SCHEMA_VERSION)
    _require_const(record, "artifact_class", ARTIFACT_CLASS)
    _require_const(record, "verification_kind", VERIFICATION_KIND)
    for key in _AUTHORITY_FALSE_KEYS:
        _require_const(record, key, False)

    record_id = _require_record_id(record.get("record_id"))
    decision_trace_id = _require_non_empty_string(
        record.get("decision_trace_id"), "decision_trace_id"
    )
    trace_digest = _require_sha256_hex(
        record.get("decision_trace_content_sha256"),
        "decision_trace_content_sha256",
    )
    result_digest = _require_sha256_hex(
        record.get("verification_result_content_sha256"),
        "verification_result_content_sha256",
    )
    locator = _require_locator(record.get("locator"))
    expected_locator = _locator_from_record_id(record_id)
    if locator != expected_locator:
        raise VerificationResultRegistryError("locator does not match record_id")

    limitations = _require_string_list(record.get("limitations"), "limitations")
    if limitations != list(LIMITATIONS):
        raise VerificationResultRegistryError("invalid limitations")
    non_claims = record.get("non_claims")
    if not isinstance(non_claims, Mapping) or dict(non_claims) != dict(NON_CLAIMS):
        raise VerificationResultRegistryError("invalid non_claims")

    verifier_identity = _normalize_verifier_identity(record.get("verifier_identity"))
    verification_result = _normalize_verification_result(
        record.get("verification_result")
    )
    computed_result_digest = _sha256_canonical(verification_result)
    if computed_result_digest != result_digest:
        raise VerificationResultRegistryError(
            "verification_result_content_sha256 does not match verification_result"
        )

    identity_payload = {
        "schema_id": SCHEMA_ID,
        "schema_version": SCHEMA_VERSION,
        "artifact_class": ARTIFACT_CLASS,
        "decision_trace_id": decision_trace_id,
        "decision_trace_content_sha256": trace_digest,
        "verification_kind": VERIFICATION_KIND,
        "verifier_identity": verifier_identity,
        "verification_result": verification_result,
        "verification_result_content_sha256": result_digest,
        "limitations": list(LIMITATIONS),
        "non_claims": dict(NON_CLAIMS),
        "truth_verified": False,
        "evidence_admitted": False,
        "execution_authorized": False,
        "replay_authorized": False,
        "weaver_invocation_authorized": False,
        "stage6_entered": False,
    }
    expected_record_id = _record_id_from_payload(identity_payload)
    if record_id != expected_record_id:
        raise VerificationResultRegistryError(
            "record_id does not match semantic content identity"
        )

    return {
        **identity_payload,
        "record_id": record_id,
        "locator": expected_locator,
    }


def write_verification_result_record(
    record: Mapping[str, Any],
    *,
    registry_root: PathLike,
    dry_run: bool = True,
) -> dict[str, Any]:
    """Persist one validated record under an explicit registry root.

    Default dry_run=True performs no directory or file creation.
    Byte-identical existing records return ALREADY_PRESENT. Different
    existing bytes return OUTPUT_COLLISION and are not overwritten.
    """
    validated = validate_verification_result_record(record)
    root = _validate_registry_root(registry_root)
    filename = _filename_for_record_id(validated["record_id"])
    payload = _canonical_json_bytes(validated)
    digest = hashlib.sha256(payload).hexdigest()
    dest = root / filename
    result_kwargs = {
        "record_id": validated["record_id"],
        "locator": validated["locator"],
        "filename": filename,
        "target_path": str(dest),
        "content_sha256": digest,
        "bytes_length": len(payload),
    }
    if dry_run:
        return _write_result(
            disposition=DISPOSITION_DRY_RUN_READY,
            dry_run=True,
            **result_kwargs,
        )

    root.mkdir(parents=True, exist_ok=True)
    existing_disposition = _existing_dest_disposition(dest, payload)
    if existing_disposition is not None:
        return _write_result(
            disposition=existing_disposition,
            dry_run=False,
            **result_kwargs,
        )

    temp_path = root / f".{filename}.partial"
    try:
        _write_temp_payload(temp_path, payload)
        existing_disposition = _existing_dest_disposition(dest, payload)
        if existing_disposition is not None:
            _unlink_quietly(temp_path)
            return _write_result(
                disposition=existing_disposition,
                dry_run=False,
                **result_kwargs,
            )
        try:
            _publish_exclusive(temp_path, dest)
        except FileExistsError:
            _unlink_quietly(temp_path)
            existing_disposition = _existing_dest_disposition(dest, payload)
            if existing_disposition is None:
                return _write_result(
                    disposition=DISPOSITION_OUTPUT_COLLISION,
                    dry_run=False,
                    **result_kwargs,
                )
            return _write_result(
                disposition=existing_disposition,
                dry_run=False,
                **result_kwargs,
            )
    except Exception:
        _unlink_quietly(temp_path)
        raise

    return _write_result(
        disposition=DISPOSITION_WRITTEN,
        dry_run=False,
        **result_kwargs,
    )


def build_verification_result_locator(record: Mapping[str, Any]) -> str:
    """Return the deterministic local locator for one validated record."""
    validated = validate_verification_result_record(record)
    return validated["locator"]


def resolve_verification_result_locator(
    locator: Any,
    *,
    registry_root: PathLike,
) -> dict[str, Any]:
    """Resolve one local locator to a validated record under registry_root.

    Rejects malformed locators, path traversal, missing files, corrupted
    JSON, schema-invalid records, and locator/record mismatch.
    """
    record_id = _parse_locator(locator)
    root = _validate_registry_root(registry_root)
    filename = _filename_for_record_id(record_id)
    dest = (root / filename).resolve()
    try:
        dest.relative_to(root.resolve())
    except ValueError as exc:
        raise VerificationResultRegistryError(
            "locator resolution escaped registry_root"
        ) from exc
    if not dest.is_file():
        raise VerificationResultRegistryError("verification result record not found")
    try:
        raw = dest.read_text(encoding="utf-8")
        parsed = json.loads(raw)
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise VerificationResultRegistryError(
            "stored verification result record is not valid JSON"
        ) from exc
    if not isinstance(parsed, Mapping):
        raise VerificationResultRegistryError(
            "stored verification result record must be a JSON object"
        )
    validated = validate_verification_result_record(parsed)
    if validated["record_id"] != record_id:
        raise VerificationResultRegistryError("locator/record_id mismatch")
    if validated["locator"] != locator:
        raise VerificationResultRegistryError("locator/record mismatch")
    stored_digest = hashlib.sha256(dest.read_bytes()).hexdigest()
    expected_digest = hashlib.sha256(_canonical_json_bytes(validated)).hexdigest()
    if stored_digest != expected_digest:
        raise VerificationResultRegistryError(
            "stored verification result record content identity mismatch"
        )
    return validated


def build_ig05_b_compatible_reference(record: Mapping[str, Any]) -> dict[str, str]:
    """Shape locator/address fields for the existing IG-05-B binder.

    Does not call IG-05-B. Does not mutate the record. Provenance remains
    claimed, never verified.
    """
    validated = validate_verification_result_record(record)
    digest = hashlib.sha256(_canonical_json_bytes(validated)).hexdigest()
    return {
        "reference_id": validated["record_id"],
        "locator": validated["locator"],
        "content_address": digest,
        "content_address_algorithm": IG05_B_CONTENT_ADDRESS_ALGORITHM,
        "provenance_status": IG05_B_PROVENANCE_STATUS,
    }


def _normalize_verification_result(value: Any) -> dict[str, Any]:
    result = _json_copy(_require_mapping(value, "verification_result"))
    extra = {str(key) for key in result.keys()} - set(_IG05_A_REQUIRED_KEYS)
    if extra:
        raise VerificationResultRegistryError(
            "malformed IG-05-A result: unsupported field: " + ", ".join(sorted(extra))
        )
    missing = [key for key in _IG05_A_REQUIRED_KEYS if key not in result]
    if missing:
        raise VerificationResultRegistryError(
            "malformed IG-05-A result: missing field: " + ", ".join(missing)
        )
    if result.get("record_class") != IG05_A_RECORD_CLASS:
        raise VerificationResultRegistryError(
            "malformed IG-05-A result: record_class must be "
            "DecisionTraceStructuralVerificationResult"
        )
    if result.get("verification_scope") != IG05_A_VERIFICATION_SCOPE:
        raise VerificationResultRegistryError(
            "malformed IG-05-A result: unsupported verification_scope"
        )
    disposition = result.get("structural_disposition")
    if disposition not in ALLOWED_DISPOSITIONS:
        raise VerificationResultRegistryError(
            "malformed IG-05-A result: unsupported structural_disposition"
        )
    unchecked = result.get("unchecked")
    if not isinstance(unchecked, list) or any(
        not isinstance(item, str) or item == "" for item in unchecked
    ):
        raise VerificationResultRegistryError(
            "malformed IG-05-A result: unchecked must be a list of non-empty strings"
        )
    non_claims = result.get("non_claims")
    if not isinstance(non_claims, Mapping):
        raise VerificationResultRegistryError(
            "malformed IG-05-A result: non_claims must be a mapping"
        )
    checks = result.get("checks")
    if not isinstance(checks, Mapping):
        raise VerificationResultRegistryError(
            "malformed IG-05-A result: checks must be a mapping"
        )
    missing_checks = [key for key in IG05_A_CHECK_KEYS if key not in checks]
    if missing_checks:
        raise VerificationResultRegistryError(
            "malformed IG-05-A result: missing check: " + ", ".join(missing_checks)
        )
    extra_checks = {str(key) for key in checks.keys()} - set(IG05_A_CHECK_KEYS)
    if extra_checks:
        raise VerificationResultRegistryError(
            "malformed IG-05-A result: unsupported check: "
            + ", ".join(sorted(extra_checks))
        )
    normalized_checks: dict[str, Any] = {}
    for key in IG05_A_CHECK_KEYS:
        check = checks[key]
        if not isinstance(check, Mapping):
            raise VerificationResultRegistryError(
                f"malformed IG-05-A result: checks.{key} must be a mapping"
            )
        status = check.get("status")
        if status not in ALLOWED_CHECK_STATUSES:
            raise VerificationResultRegistryError(
                f"malformed IG-05-A result: checks.{key}.status is unsupported"
            )
        normalized_checks[key] = _json_copy(check)
    return {
        "record_class": IG05_A_RECORD_CLASS,
        "verification_scope": IG05_A_VERIFICATION_SCOPE,
        "structural_disposition": disposition,
        "checks": normalized_checks,
        "unchecked": list(unchecked),
        "non_claims": _json_copy(non_claims),
    }


def _normalize_verifier_identity(value: Any) -> dict[str, str]:
    identity = _require_mapping(value, "verifier_identity")
    extra = {str(key) for key in identity.keys()} - set(_VERIFIER_REQUIRED_KEYS)
    if extra:
        raise VerificationResultRegistryError(
            "unsupported verifier_identity field: " + ", ".join(sorted(extra))
        )
    missing = [key for key in _VERIFIER_REQUIRED_KEYS if key not in identity]
    if missing:
        raise VerificationResultRegistryError(
            "missing verifier_identity field: " + ", ".join(missing)
        )
    if identity.get("boundary_id") != VERIFIER_BOUNDARY_ID:
        raise VerificationResultRegistryError("unsupported verifier boundary_id")
    if identity.get("record_class") != IG05_A_RECORD_CLASS:
        raise VerificationResultRegistryError("unsupported verifier record_class")
    if identity.get("verification_scope") != IG05_A_VERIFICATION_SCOPE:
        raise VerificationResultRegistryError("unsupported verifier verification_scope")
    return {
        "boundary_id": VERIFIER_BOUNDARY_ID,
        "record_class": IG05_A_RECORD_CLASS,
        "verification_scope": IG05_A_VERIFICATION_SCOPE,
    }


def _decision_trace_id(trace: Mapping[str, Any]) -> str:
    identity = trace.get("identity")
    if not isinstance(identity, Mapping):
        raise VerificationResultRegistryError(
            "decision_trace.identity must be a mapping"
        )
    return _require_non_empty_string(
        identity.get("decision_trace_id"), "decision_trace_id"
    )


def _record_id_from_payload(payload: Mapping[str, Any]) -> str:
    digest = _sha256_canonical(payload)
    return RECORD_ID_PREFIX + digest[:RECORD_ID_DIGEST_LEN]


def _locator_from_record_id(record_id: str) -> str:
    return f"{LOCATOR_SCHEME}:{record_id}"


def _filename_for_record_id(record_id: str) -> str:
    return f"{record_id}.json"


def _parse_locator(locator: Any) -> str:
    if not isinstance(locator, str) or locator == "":
        raise VerificationResultRegistryError("locator must be a non-empty string")
    if any(char in locator for char in ("\\", "/", "\n", "\r", "\0")):
        raise VerificationResultRegistryError("locator contains unsupported characters")
    if ".." in locator:
        raise VerificationResultRegistryError("path traversal locator is not authorized")
    prefix = LOCATOR_SCHEME + ":"
    if not locator.startswith(prefix):
        raise VerificationResultRegistryError("malformed locator")
    record_id = locator[len(prefix) :]
    return _require_record_id(record_id)


def _require_record_id(value: Any) -> str:
    if not isinstance(value, str) or not value.startswith(RECORD_ID_PREFIX):
        raise VerificationResultRegistryError("invalid record_id")
    digest = value[len(RECORD_ID_PREFIX) :]
    if len(digest) != RECORD_ID_DIGEST_LEN or any(
        char not in HEX_DIGITS for char in digest
    ):
        raise VerificationResultRegistryError("invalid record_id")
    if any(char in value for char in ("\\", "/", "..", "\n", "\r", "\0")):
        raise VerificationResultRegistryError("invalid record_id")
    return value


def _require_locator(value: Any) -> str:
    record_id = _parse_locator(value)
    return _locator_from_record_id(record_id)


def _require_sha256_hex(value: Any, label: str) -> str:
    if (
        not isinstance(value, str)
        or len(value) != SHA256_HEX_LEN
        or any(char not in HEX_DIGITS for char in value)
    ):
        raise VerificationResultRegistryError(f"invalid {label}")
    return value


def _validate_registry_root(registry_root: Any) -> Path:
    if registry_root is None:
        raise VerificationResultRegistryError(
            "registry_root must be an explicit local directory"
        )
    if not isinstance(registry_root, (str, os.PathLike, Path)):
        raise VerificationResultRegistryError("registry_root must be a path-like directory")
    if isinstance(registry_root, str) and not registry_root.strip():
        raise VerificationResultRegistryError("registry_root must not be empty")
    path = Path(registry_root)
    if path.parts == () or path == Path("."):
        raise VerificationResultRegistryError(
            "registry_root must be an explicit directory, not cwd discovery"
        )
    if ".." in path.parts:
        raise VerificationResultRegistryError(
            "registry_root must not contain path traversal components"
        )
    try:
        is_file = path.is_file()
    except OSError as exc:
        raise VerificationResultRegistryError(
            "registry_root could not be examined as a directory"
        ) from exc
    if is_file:
        raise VerificationResultRegistryError(
            "registry_root must be a directory, not a file"
        )
    return path


def _canonical_json_bytes(value: Any) -> bytes:
    blob = json.dumps(
        value,
        ensure_ascii=True,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    )
    return (blob + _JSON_NEWLINE).encode("utf-8")


def _sha256_canonical(value: Any) -> str:
    return hashlib.sha256(_canonical_json_bytes(value)).hexdigest()


def _write_result(
    *,
    disposition: str,
    dry_run: bool,
    record_id: str,
    locator: str,
    filename: str,
    target_path: str,
    content_sha256: str,
    bytes_length: int,
) -> dict[str, Any]:
    return {
        "disposition": disposition,
        "dry_run": dry_run,
        "record_id": record_id,
        "locator": locator,
        "filename": filename,
        "target_path": target_path,
        "content_sha256": content_sha256,
        "bytes_length": bytes_length,
        "truth_verified": False,
        "evidence_admitted": False,
        "execution_authorized": False,
        "replay_authorized": False,
        "weaver_invocation_authorized": False,
        "stage6_entered": False,
    }


def _existing_dest_disposition(dest: Path, payload: bytes) -> str | None:
    if not dest.exists():
        return None
    if dest.is_dir():
        raise VerificationResultRegistryError(
            "target filename already exists as a directory"
        )
    existing = dest.read_bytes()
    if existing == payload:
        return DISPOSITION_ALREADY_PRESENT
    return DISPOSITION_OUTPUT_COLLISION


def _write_temp_payload(temp_path: Path, payload: bytes) -> None:
    _unlink_quietly(temp_path)
    with open(temp_path, "wb") as handle:
        handle.write(payload)
        handle.flush()
        os.fsync(handle.fileno())


def _publish_exclusive(temp_path: Path, dest_path: Path) -> None:
    if dest_path.exists():
        raise FileExistsError(os.fspath(dest_path))
    try:
        os.link(os.fspath(temp_path), os.fspath(dest_path))
    except FileExistsError:
        raise
    except OSError as exc:
        if getattr(exc, "errno", None) == errno.EEXIST:
            raise FileExistsError(os.fspath(dest_path)) from exc
        _rename_absent(temp_path, dest_path)
        return
    _unlink_quietly(temp_path)


def _rename_absent(temp_path: Path, dest_path: Path) -> None:
    if dest_path.exists():
        raise FileExistsError(os.fspath(dest_path))
    if os.name == "nt":
        os.rename(temp_path, dest_path)
        return
    flags = os.O_CREAT | os.O_EXCL | os.O_RDONLY
    fd = os.open(os.fspath(dest_path), flags)
    os.close(fd)
    os.replace(os.fspath(temp_path), os.fspath(dest_path))


def _unlink_quietly(path: Path) -> None:
    try:
        path.unlink()
    except FileNotFoundError:
        return
    except OSError:
        return


def _reject_true_authority_inflation(extra: Mapping[str, Any]) -> None:
    found: list[str] = []
    _collect_true_authority_flags(extra, found)
    if found:
        raise VerificationResultRegistryError(
            "authority inflation is not authorized: " + ", ".join(sorted(set(found)))
        )


def _collect_true_authority_flags(value: Any, found: list[str]) -> None:
    if isinstance(value, Mapping):
        for key, nested in value.items():
            name = str(key)
            if name in _AUTHORITY_INFLATION_KEYS and nested is True:
                found.append(name)
            _collect_true_authority_flags(nested, found)
    elif isinstance(value, list):
        for nested in value:
            _collect_true_authority_flags(nested, found)


def _require_mapping(value: Any, label: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise VerificationResultRegistryError(f"{label} must be a mapping")
    return value


def _require_const(document: Mapping[str, Any], key: str, expected: Any) -> None:
    actual = document.get(key)
    if expected is True or expected is False:
        if actual is not expected:
            raise VerificationResultRegistryError(f"invalid {key}")
        return
    if actual != expected:
        raise VerificationResultRegistryError(f"invalid {key}")


def _require_string_list(value: Any, label: str) -> list[str]:
    if not isinstance(value, list):
        raise VerificationResultRegistryError(f"{label} must be a list")
    result: list[str] = []
    for index, item in enumerate(value):
        if not isinstance(item, str) or item == "":
            raise VerificationResultRegistryError(
                f"{label}[{index}] must be a non-empty string"
            )
        result.append(item)
    return result


def _require_non_empty_string(value: Any, label: str) -> str:
    if not isinstance(value, str) or value == "":
        raise VerificationResultRegistryError(f"{label} must be a non-empty string")
    if any(char in value for char in ("\n", "\r", "\0")):
        raise VerificationResultRegistryError(f"{label} contains unsupported characters")
    return value


def _json_copy(value: Any) -> Any:
    if isinstance(value, Mapping):
        return {str(key): _json_copy(nested) for key, nested in value.items()}
    if isinstance(value, list):
        return [_json_copy(nested) for nested in value]
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value
    raise VerificationResultRegistryError("value is not JSON-serializable")
