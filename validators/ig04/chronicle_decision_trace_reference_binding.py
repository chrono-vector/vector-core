"""IG-04-A Decision Trace Chronicle reference binding mapper/validator.

Maps one already-created IG-03-B in-memory reference into the existing
Decision Trace identifiable_reference shape. Fail-closed. Pure / in-memory.

Does not read git, Chronicle files, or the filesystem. Does not emit a
Decision Trace root. Does not persist. Does not modify Decision Trace v0.
"""

from __future__ import annotations

from typing import Any, Mapping

from ig03.chronicle_decision_input_reference import (
    ChronicleDecisionInputReferenceError,
    REFERENCE_KIND_INTERPRETATION,
    REFERENCE_KIND_OBSERVATION,
    validate_chronicle_decision_input_reference,
)

REFERENCE_CLASS_OBSERVATION = "Observation"
REFERENCE_CLASS_INTERPRETATION = "Interpretation"
ALLOWED_REFERENCE_CLASSES = frozenset(
    {REFERENCE_CLASS_OBSERVATION, REFERENCE_CLASS_INTERPRETATION}
)

PROVENANCE_STATUS_CLAIMED = "claimed"
PROVENANCE_STATUS_NOT_CHECKED = "not_checked"
ALLOWED_PROVENANCE_STATUSES = frozenset(
    {PROVENANCE_STATUS_CLAIMED, PROVENANCE_STATUS_NOT_CHECKED}
)

PREFERRED_LOCATOR_REPOSITORY = "vector-signal-chronicle"

_DT_REQUIRED_KEYS = (
    "reference_id",
    "reference_class",
    "provenance_status",
    "locator",
)
_DT_OPTIONAL_KEYS = (
    "content_address",
    "content_address_algorithm",
    "notes",
)
_DT_ALLOWED_KEYS = frozenset(_DT_REQUIRED_KEYS + _DT_OPTIONAL_KEYS)
_DT_IDENTIFIABLE_REFERENCE_KEYS = frozenset(
    {
        "reference_id",
        "reference_class",
        "locator",
        "content_address",
        "content_address_algorithm",
        "provenance_status",
        "temporal_basis",
        "notes",
    }
)

_REFERENCE_ID_MAX = 128
_NOTES_MAX = 2000
_CONTENT_ADDRESS_MAX = 128
_CONTENT_ADDRESS_ALGORITHM_MAX = 64
_REFERENCE_ID_CHARS = frozenset(
    "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789._:-"
)
_REPO_IDENTITY_CHARS = frozenset(
    "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789._-"
)
_AUTHORITY_CLAIM_KEYS = frozenset(
    {
        "approved",
        "admitted",
        "eligible",
        "verified",
        "execution_authorized",
        "forward",
        "APPROVED",
        "REGISTERED",
        "admit",
        "forwardable",
    }
)
_DECISION_TRACE_ROOT_KEYS = frozenset(
    {
        "plane_adjacency",
        "identity",
        "subject",
        "authority_references",
        "input_boundary",
        "evidence",
        "criteria",
        "process",
        "assurance",
        "human_review",
        "action_posture",
        "bridge_posture",
        "artifact_non_claims",
        "decision_trace_id",
    }
)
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
    }
)
_KIND_TO_CLASS = {
    REFERENCE_KIND_OBSERVATION: REFERENCE_CLASS_OBSERVATION,
    REFERENCE_KIND_INTERPRETATION: REFERENCE_CLASS_INTERPRETATION,
}


class ChronicleDecisionTraceReferenceBindingError(ValueError):
    """Fail-closed structural rejection of a Chronicle→Decision Trace reference binding."""


def bind_chronicle_decision_trace_reference(
    source: Mapping[str, Any],
    *,
    reference_id: Any = None,
    **extra: Any,
) -> dict[str, Any]:
    """Map one IG-03-B object to an in-memory Decision Trace identifiable_reference.

    Requires a caller-supplied trace-local reference_id. Does not reuse
    selection_reference_id. Does not emit a Decision Trace root.
    """
    if extra:
        _reject_extra_keys(extra)
        raise ChronicleDecisionTraceReferenceBindingError(
            "unsupported field: " + ", ".join(sorted(str(key) for key in extra))
        )
    if not isinstance(source, Mapping):
        raise ChronicleDecisionTraceReferenceBindingError(
            "IG-03-B object structurally invalid"
        )
    _reject_extra_keys(source)
    _reject_decision_trace_root(source)
    _reject_chronicle_record_v0(source)

    try:
        selected = validate_chronicle_decision_input_reference(source)
    except ChronicleDecisionInputReferenceError as exc:
        raise ChronicleDecisionTraceReferenceBindingError(
            f"IG-03-B object structurally invalid: {exc}"
        ) from exc

    assembled = _map_selected(selected, reference_id)
    return validate_chronicle_decision_trace_reference(assembled)


def validate_chronicle_decision_trace_reference(
    document: Mapping[str, Any],
) -> dict[str, Any]:
    """Validate one in-memory mapping against this profile of identifiable_reference.

    Returns a new mapping containing only existing Decision Trace
    identifiable_reference keys used by this profile.
    """
    if not isinstance(document, Mapping):
        raise ChronicleDecisionTraceReferenceBindingError("document must be a mapping")

    _reject_extra_keys(document)
    _reject_decision_trace_root(document)
    _reject_chronicle_record_v0(document)

    extra = {str(key) for key in document.keys()} - _DT_ALLOWED_KEYS
    if extra:
        raise ChronicleDecisionTraceReferenceBindingError(
            "unsupported field: " + ", ".join(sorted(extra))
        )

    missing = [key for key in _DT_REQUIRED_KEYS if key not in document]
    if missing:
        raise ChronicleDecisionTraceReferenceBindingError(
            "missing field: " + ", ".join(missing)
        )

    reference_id = _require_reference_id(document.get("reference_id"))
    reference_class = document.get("reference_class")
    if reference_class not in ALLOWED_REFERENCE_CLASSES:
        raise ChronicleDecisionTraceReferenceBindingError("unsupported reference_class")

    provenance_status = document.get("provenance_status")
    if provenance_status == "verified":
        raise ChronicleDecisionTraceReferenceBindingError(
            "provenance_status verified is not authorized for this profile"
        )
    if provenance_status not in ALLOWED_PROVENANCE_STATUSES:
        raise ChronicleDecisionTraceReferenceBindingError(
            "unsupported provenance_status"
        )

    locator = _require_bounded_string(document.get("locator"), "locator", 1024)
    _require_safe_locator(locator)

    result: dict[str, Any] = {
        "reference_id": reference_id,
        "reference_class": reference_class,
        "locator": locator,
        "provenance_status": provenance_status,
    }

    has_content_address = "content_address" in document
    has_algorithm = "content_address_algorithm" in document
    if has_content_address != has_algorithm:
        raise ChronicleDecisionTraceReferenceBindingError(
            "content_address and content_address_algorithm must be supplied together"
        )
    if has_content_address:
        result["content_address"] = _require_bounded_string(
            document.get("content_address"),
            "content_address",
            _CONTENT_ADDRESS_MAX,
        )
        result["content_address_algorithm"] = _require_bounded_string(
            document.get("content_address_algorithm"),
            "content_address_algorithm",
            _CONTENT_ADDRESS_ALGORITHM_MAX,
        )

    if "notes" in document:
        result["notes"] = _require_bounded_string(
            document.get("notes"), "notes", _NOTES_MAX
        )

    unexpected = set(result) - _DT_IDENTIFIABLE_REFERENCE_KEYS
    if unexpected:
        raise ChronicleDecisionTraceReferenceBindingError(
            "result contains keys outside identifiable_reference"
        )
    return result


def _map_selected(selected: Mapping[str, Any], reference_id: Any) -> dict[str, Any]:
    mapped_id = _require_reference_id(reference_id)
    selection_reference_id = selected["selection_reference_id"]
    if mapped_id == selection_reference_id:
        raise ChronicleDecisionTraceReferenceBindingError(
            "selection_reference_id must not be reused as Decision Trace reference_id"
        )

    reference_kind = selected["reference_kind"]
    reference_class = _KIND_TO_CLASS.get(reference_kind)
    if reference_class is None:
        raise ChronicleDecisionTraceReferenceBindingError("unsupported reference_kind")

    locator = _build_locator(selected)
    notes = (
        "IG-03-B selection_reference_id="
        + selection_reference_id
        + ". Pointer to AI_Lab-local selection object only; "
        "not Decision Trace identity; not Chronicle ID; "
        "not validation admission; not execution permission. "
        "Locator is recorded convention only; not canonical archive identity."
    )
    assembled: dict[str, Any] = {
        "reference_id": mapped_id,
        "reference_class": reference_class,
        "locator": locator,
        "provenance_status": selected["provenance_status"],
        "notes": notes,
    }
    if "content_address" in selected:
        assembled["content_address"] = selected["content_address"]
        assembled["content_address_algorithm"] = selected["content_address_algorithm"]
    return assembled


def _build_locator(selected: Mapping[str, Any]) -> str:
    repository = selected.get("chronicle_repository")
    commit = selected.get("chronicle_commit")
    relative_path = selected.get("relative_path")
    if not isinstance(commit, str) or commit == "":
        raise ChronicleDecisionTraceReferenceBindingError(
            "missing Chronicle commit needed for locator"
        )
    if not isinstance(relative_path, str) or relative_path == "":
        raise ChronicleDecisionTraceReferenceBindingError(
            "missing Chronicle path needed for locator"
        )
    _require_safe_repository_identity(repository)
    locator = f"{repository}@{commit}/{relative_path}"
    if "section" in selected:
        section = selected["section"]
        if not isinstance(section, str) or section == "":
            raise ChronicleDecisionTraceReferenceBindingError(
                "unsafe or malformed locator input"
            )
        if any(char in section for char in ("#", "\n", "\r", "@")):
            raise ChronicleDecisionTraceReferenceBindingError(
                "unsafe or malformed locator input"
            )
        locator = f"{locator}#{section}"
    _require_safe_locator(locator)
    return locator


def _require_safe_repository_identity(value: Any) -> None:
    if not isinstance(value, str) or value == "" or len(value) > 256:
        raise ChronicleDecisionTraceReferenceBindingError(
            "unsafe or malformed locator input"
        )
    if any(char not in _REPO_IDENTITY_CHARS for char in value):
        raise ChronicleDecisionTraceReferenceBindingError(
            "unsafe or malformed locator input"
        )


def _require_safe_locator(value: str) -> None:
    if "@" not in value or "/" not in value:
        raise ChronicleDecisionTraceReferenceBindingError(
            "unsafe or malformed locator input"
        )
    repository, remainder = value.split("@", 1)
    _require_safe_repository_identity(repository)
    if remainder.count("@") != 0:
        raise ChronicleDecisionTraceReferenceBindingError(
            "unsafe or malformed locator input"
        )
    commit_and_path = remainder
    fragment = None
    if "#" in remainder:
        commit_and_path, fragment = remainder.split("#", 1)
        if fragment == "" or "#" in fragment:
            raise ChronicleDecisionTraceReferenceBindingError(
                "unsafe or malformed locator input"
            )
    if "/" not in commit_and_path:
        raise ChronicleDecisionTraceReferenceBindingError(
            "unsafe or malformed locator input"
        )
    commit, relative_path = commit_and_path.split("/", 1)
    if len(commit) != 40 or any(char not in "0123456789abcdef" for char in commit):
        raise ChronicleDecisionTraceReferenceBindingError(
            "unsafe or malformed locator input"
        )
    if relative_path == "" or relative_path.startswith("/") or "\\" in relative_path:
        raise ChronicleDecisionTraceReferenceBindingError(
            "unsafe or malformed locator input"
        )
    if any(segment in ("", ".", "..") for segment in relative_path.split("/")):
        raise ChronicleDecisionTraceReferenceBindingError(
            "unsafe or malformed locator input"
        )


def _require_reference_id(value: Any) -> str:
    if value is None:
        raise ChronicleDecisionTraceReferenceBindingError(
            "missing required trace-local reference_id"
        )
    if not isinstance(value, str) or value == "" or len(value) > _REFERENCE_ID_MAX:
        raise ChronicleDecisionTraceReferenceBindingError("invalid reference_id")
    if value[0].isalnum() is False or any(
        char not in _REFERENCE_ID_CHARS for char in value
    ):
        raise ChronicleDecisionTraceReferenceBindingError("invalid reference_id")
    return value


def _require_bounded_string(value: Any, key: str, max_length: int) -> str:
    if not isinstance(value, str) or value == "" or len(value) > max_length:
        raise ChronicleDecisionTraceReferenceBindingError(f"invalid {key}")
    return value


def _reject_extra_keys(document: Mapping[str, Any]) -> None:
    extra_authority = [key for key in document.keys() if str(key) in _AUTHORITY_CLAIM_KEYS]
    if extra_authority:
        raise ChronicleDecisionTraceReferenceBindingError(
            "authority-like claim is not authorized: "
            + ", ".join(sorted(str(key) for key in extra_authority))
        )


def _reject_decision_trace_root(document: Mapping[str, Any]) -> None:
    present = [key for key in document.keys() if str(key) in _DECISION_TRACE_ROOT_KEYS]
    if present:
        raise ChronicleDecisionTraceReferenceBindingError(
            "Decision Trace root artifact emission is not authorized"
        )
    if document.get("artifact_class") == "DecisionTrace":
        raise ChronicleDecisionTraceReferenceBindingError(
            "Decision Trace root artifact emission is not authorized"
        )


def _reject_chronicle_record_v0(document: Mapping[str, Any]) -> None:
    overlap = {str(key) for key in document.keys()} & _CHRONICLE_RECORD_V0_KEYS
    if overlap:
        raise ChronicleDecisionTraceReferenceBindingError(
            "runtime ChronicleRecordV0-shaped input is not authorized"
        )
