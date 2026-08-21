"""IG-02-M2 AI_Lab-local non-admitted staging writer v0.

Persist exactly one already-built M1 non-admitted staging envelope as a
JSON file under an explicit caller-supplied staging_root.

This writer is callable-only. It does not write Chronicle, does not
promote, does not invoke CAD or ERA, and does not enter Stage 6.

`staging_root` must be an explicitly Owner-authorized AI_Lab-local
noncanonical staging location. v0 does not prove repository ownership
through Git and does not invent a hidden default path.
"""

from __future__ import annotations

import errno
import json
import os
from pathlib import Path
from typing import Any, Mapping, Union

from ig02.cad_non_admitted_staging_transform import (
    BRIDGE_POSTURE,
    validate_non_admitted_staging_envelope,
)

WRITER_VERSION = 0
WRITER_ID = "cad_non_admitted_staging_writer_v0"

DISPOSITION_DRY_RUN_READY = "DRY_RUN_READY"
DISPOSITION_STAGING_ARTIFACT_WRITTEN = "STAGING_ARTIFACT_WRITTEN"
DISPOSITION_ALREADY_PRESENT = "ALREADY_PRESENT"
DISPOSITION_COLLISION_REFUSED = "COLLISION_REFUSED"

ERROR_STAGING_ROOT_EMPTY = "STAGING_ROOT_EMPTY"
ERROR_STAGING_ROOT_NOT_DIRECTORY = "STAGING_ROOT_NOT_DIRECTORY"
ERROR_STAGING_ROOT_TRAVERSAL = "STAGING_ROOT_TRAVERSAL"
ERROR_STAGING_ROOT_CHRONICLE_FORBIDDEN = "STAGING_ROOT_CHRONICLE_FORBIDDEN"
ERROR_STAGING_ROOT_INVALID = "STAGING_ROOT_INVALID"

NULL_ID_TOKEN = "nullid"
_SAFE_ID_CHARS = frozenset(
    "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789._-"
)
# Comparison-only rejection prefixes. The writer never opens these paths.
# Host-absolute Owner roots are not encoded. Chronicle-likeness is detected
# from destination names and logical repository folder names only.
_REJECT_CHRONICLE_POSIX_PREFIXES: tuple[str, ...] = ()
_REJECT_DESTINATION_NAMES = frozenset(
    {"signals", "signal_index.md", "vector-signal-chronicle"}
)
_JSON_NEWLINE = "\n"

PathLike = Union[str, os.PathLike[str], Path]


class CADNonAdmittedStagingWriterError(ValueError):
    """Fail-closed rejection of an unsafe destination or writer input."""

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


def write_non_admitted_staging_envelope(
    envelope: Mapping[str, Any],
    *,
    staging_root: PathLike,
    dry_run: bool = True,
) -> dict[str, Any]:
    """Validate one M1 envelope and persist it only when dry_run is False.

    Default dry_run=True performs no directory or file creation.
    Real write requires an explicit caller-supplied staging_root.
    """
    validated = validate_non_admitted_staging_envelope(envelope)
    root = _validate_staging_root(staging_root)
    filename = _derive_filename(validated)
    payload = _canonical_json_bytes(validated)
    local_path = str(root / filename)
    result_kwargs = {
        "filename": filename,
        "digest": validated["staging_content_sha256"],
        "bytes_length": len(payload),
        "local_path": local_path,
    }

    if dry_run:
        return _write_result(
            disposition=DISPOSITION_DRY_RUN_READY,
            dry_run=True,
            **result_kwargs,
        )

    root.mkdir(parents=True, exist_ok=True)
    dest = root / filename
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
                    disposition=DISPOSITION_COLLISION_REFUSED,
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
        disposition=DISPOSITION_STAGING_ARTIFACT_WRITTEN,
        dry_run=False,
        **result_kwargs,
    )


def _validate_staging_root(staging_root: Any) -> Path:
    if staging_root is None:
        raise CADNonAdmittedStagingWriterError(
            ERROR_STAGING_ROOT_EMPTY,
            "staging_root must be an explicitly Owner-authorized "
            "AI_Lab-local noncanonical staging location",
            reasons=("empty_destination",),
        )
    if not isinstance(staging_root, (str, os.PathLike, Path)):
        raise CADNonAdmittedStagingWriterError(
            ERROR_STAGING_ROOT_INVALID,
            "staging_root must be a path-like directory",
            reasons=("invalid_destination_type",),
        )
    if isinstance(staging_root, str) and not staging_root.strip():
        raise CADNonAdmittedStagingWriterError(
            ERROR_STAGING_ROOT_EMPTY,
            "staging_root must not be empty",
            reasons=("empty_destination",),
        )

    path = Path(staging_root)
    if path.parts == () or path == Path("."):
        raise CADNonAdmittedStagingWriterError(
            ERROR_STAGING_ROOT_EMPTY,
            "staging_root must be an explicit directory, not cwd discovery",
            reasons=("empty_destination",),
        )
    if ".." in path.parts:
        raise CADNonAdmittedStagingWriterError(
            ERROR_STAGING_ROOT_TRAVERSAL,
            "staging_root must not contain path traversal components",
            reasons=("path_traversal",),
        )
    if _is_forbidden_chronicle_destination(path):
        raise CADNonAdmittedStagingWriterError(
            ERROR_STAGING_ROOT_CHRONICLE_FORBIDDEN,
            "staging_root must not resolve inside canonical Chronicle paths",
            reasons=("chronicle_destination_forbidden",),
        )

    try:
        is_file = path.is_file()
    except OSError as exc:
        raise CADNonAdmittedStagingWriterError(
            ERROR_STAGING_ROOT_INVALID,
            "staging_root could not be examined as a directory",
            reasons=("invalid_destination",),
        ) from exc
    if is_file:
        raise CADNonAdmittedStagingWriterError(
            ERROR_STAGING_ROOT_NOT_DIRECTORY,
            "staging_root must be a directory, not a file",
            reasons=("file_path_not_directory",),
        )
    return path


def _is_forbidden_chronicle_destination(path: Path) -> bool:
    folded = _posix_folded(path)
    for prefix in _REJECT_CHRONICLE_POSIX_PREFIXES:
        if folded == prefix or folded.startswith(prefix + "/"):
            return True
    names = _path_names_folded(path)
    return any(name in _REJECT_DESTINATION_NAMES for name in names)


def _posix_folded(path: Path) -> str:
    return str(path).replace("\\", "/").casefold().rstrip("/")


def _path_names_folded(path: Path) -> tuple[str, ...]:
    names: list[str] = []
    for part in path.parts:
        names.append(part.replace("\\", "").rstrip(":").casefold())
    return tuple(names)


def _derive_filename(envelope: Mapping[str, Any]) -> str:
    source_only = envelope["source_only"]
    raw_id = source_only.get("observation_candidate_id")
    stem = _sanitize_candidate_id(raw_id)
    digest = envelope["staging_content_sha256"]
    return f"{stem}-{digest[:16]}.json"


def _sanitize_candidate_id(raw_id: Any) -> str:
    if not isinstance(raw_id, str) or not raw_id:
        return NULL_ID_TOKEN
    sanitized = "".join(char for char in raw_id if char in _SAFE_ID_CHARS)
    if not sanitized or sanitized in {".", ".."}:
        return NULL_ID_TOKEN
    return sanitized


def _canonical_json_bytes(envelope: Mapping[str, Any]) -> bytes:
    blob = json.dumps(
        envelope,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    )
    return (blob + _JSON_NEWLINE).encode("utf-8")


def _write_result(
    *,
    disposition: str,
    dry_run: bool,
    filename: str,
    digest: str,
    bytes_length: int,
    local_path: str,
) -> dict[str, Any]:
    return {
        "writer_version": WRITER_VERSION,
        "disposition": disposition,
        "dry_run": dry_run,
        "filename": filename,
        "staging_content_sha256": digest,
        "bytes_length": bytes_length,
        "staging_non_admission": True,
        "chronicle_admitted": False,
        "bridge_posture": BRIDGE_POSTURE,
        "local_noncanonical_path": local_path,
    }


def _existing_dest_disposition(dest: Path, payload: bytes) -> str | None:
    if not dest.exists():
        return None
    if dest.is_dir():
        raise CADNonAdmittedStagingWriterError(
            ERROR_STAGING_ROOT_INVALID,
            "target filename already exists as a directory",
            reasons=("target_is_directory",),
        )
    existing = dest.read_bytes()
    if existing == payload:
        return DISPOSITION_ALREADY_PRESENT
    return DISPOSITION_COLLISION_REFUSED


def _write_temp_payload(temp_path: Path, payload: bytes) -> None:
    _unlink_quietly(temp_path)
    with open(temp_path, "wb") as handle:
        handle.write(payload)
        handle.flush()
        os.fsync(handle.fileno())


def _publish_exclusive(temp_path: Path, dest_path: Path) -> None:
    """Place temp onto dest only if dest is absent. Never overwrite dest."""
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
