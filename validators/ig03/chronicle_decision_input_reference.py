"""IG-03-B human-selected Chronicle decision-input reference builder/validator.

Produces one in-memory AI_Lab-local structural mapping. Fail-closed.
Does not read git, Chronicle files, or the filesystem. Does not emit
Decision Trace. Does not persist. Does not authenticate selectors.
"""

from __future__ import annotations

from typing import Any, Mapping

SCHEMA_ID = "vector-chronicle-decision-input-reference-v0"
SCHEMA_VERSION = "0"
ARTIFACT_CLASS = "human_selected_chronicle_decision_input_reference"

REFERENCE_KIND_OBSERVATION = "observation"
REFERENCE_KIND_INTERPRETATION = "interpretation"
ALLOWED_REFERENCE_KINDS = frozenset(
    {REFERENCE_KIND_OBSERVATION, REFERENCE_KIND_INTERPRETATION}
)

PROVENANCE_STATUS_CLAIMED = "claimed"
PROVENANCE_STATUS_NOT_CHECKED = "not_checked"
ALLOWED_PROVENANCE_STATUSES = frozenset(
    {PROVENANCE_STATUS_CLAIMED, PROVENANCE_STATUS_NOT_CHECKED}
)

NON_CLAIMS = {
    "does_not_claim_chronicle_truth": True,
    "does_not_claim_observer_approval": True,
    "does_not_claim_validation_admission": True,
    "does_not_claim_verified_provenance": True,
    "does_not_claim_era_archive_verification": True,
    "does_not_claim_decision_trace_admission": True,
    "does_not_claim_execution_permission": True,
}

_INPUT_REQUIRED_KEYS = (
    "selection_reference_id",
    "chronicle_repository",
    "chronicle_commit",
    "relative_path",
    "reference_kind",
    "provenance_status",
    "owner_or_authorized_selector",
)
_INPUT_OPTIONAL_KEYS = (
    "section",
    "rationale",
    "content_address",
    "content_address_algorithm",
)
_INPUT_ALLOWED_KEYS = frozenset(_INPUT_REQUIRED_KEYS + _INPUT_OPTIONAL_KEYS)

_OUTPUT_REQUIRED_KEYS = frozenset(
    (
        "schema_id",
        "schema_version",
        "artifact_class",
        "selection_reference_id",
        "chronicle_repository",
        "chronicle_commit",
        "relative_path",
        "reference_kind",
        "provenance_status",
        "owner_or_authorized_selector",
        "non_claims",
    )
)
_OUTPUT_OPTIONAL_KEYS = frozenset(_INPUT_OPTIONAL_KEYS)
_OUTPUT_ALLOWED_KEYS = _OUTPUT_REQUIRED_KEYS | _OUTPUT_OPTIONAL_KEYS

_SELECTION_REFERENCE_ID_MAX = 128
_CHRONICLE_REPOSITORY_MAX = 256
_RELATIVE_PATH_MAX = 512
_SECTION_MAX = 256
_RATIONALE_MAX = 2000
_CONTENT_ADDRESS_MAX = 128
_CONTENT_ADDRESS_ALGORITHM_MAX = 64
_COMMIT_HEX_LENGTH = 40
_HEX_DIGITS = frozenset("0123456789abcdef")
_SELECTION_ID_CHARS = frozenset(
    "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789._:-"
)
_RELATIVE_PATH_SEGMENT_CHARS = frozenset(
    "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789._-"
)
_FORBIDDEN_PATH_TOKENS = ("://", "http:", "https:", "ftp:", "file:")

# Evidence: IG-03-A §7.2 and WAVE-IG03-B package §7.
_KNOWN_INTERPRETATION_SECTIONS = frozenset(
    {
        "summary",
        "observed narrative",
        "personal observation",
        "confidence",
        "keywords",
        "visual motifs",
        "observer review conclusions",
    }
)


class ChronicleDecisionInputReferenceError(ValueError):
    """Fail-closed structural rejection of a Chronicle decision-input reference."""


def build_chronicle_decision_input_reference(
    **fields: Any,
) -> dict[str, Any]:
    """Build one in-memory reference from caller-supplied primitive fields.

    Fills schema identity, artifact class, and non_claims. Validates fail-closed.
    """
    extra = set(fields) - _INPUT_ALLOWED_KEYS
    if extra:
        raise ChronicleDecisionInputReferenceError(
            "unsupported field: " + ", ".join(sorted(str(key) for key in extra))
        )
    assembled: dict[str, Any] = {
        "schema_id": SCHEMA_ID,
        "schema_version": SCHEMA_VERSION,
        "artifact_class": ARTIFACT_CLASS,
        "non_claims": dict(NON_CLAIMS),
    }
    for key in _INPUT_REQUIRED_KEYS:
        if key not in fields:
            raise ChronicleDecisionInputReferenceError(f"missing field: {key}")
        assembled[key] = fields[key]
    for key in _INPUT_OPTIONAL_KEYS:
        if key in fields and fields[key] is not None:
            assembled[key] = fields[key]
    return validate_chronicle_decision_input_reference(assembled)


def validate_chronicle_decision_input_reference(
    document: Mapping[str, Any],
) -> dict[str, Any]:
    """Validate one in-memory mapping against the v0 structural contract.

    Returns a new mapping containing only schema-authorized keys.
    """
    if not isinstance(document, Mapping):
        raise ChronicleDecisionInputReferenceError("document must be a mapping")

    extra = {str(key) for key in document.keys()} - _OUTPUT_ALLOWED_KEYS
    if extra:
        raise ChronicleDecisionInputReferenceError(
            "unsupported field: " + ", ".join(sorted(extra))
        )

    missing = [key for key in _INPUT_REQUIRED_KEYS if key not in document]
    for key in ("schema_id", "schema_version", "artifact_class", "non_claims"):
        if key not in document:
            missing.append(key)
    if missing:
        raise ChronicleDecisionInputReferenceError(
            "missing field: " + ", ".join(missing)
        )

    _require_const(document, "schema_id", SCHEMA_ID)
    _require_const(document, "schema_version", SCHEMA_VERSION)
    _require_const(document, "artifact_class", ARTIFACT_CLASS)
    _require_const(document, "owner_or_authorized_selector", True)

    selection_reference_id = _require_bounded_string(
        document,
        "selection_reference_id",
        max_length=_SELECTION_REFERENCE_ID_MAX,
    )
    if selection_reference_id[0].isalnum() is False or any(
        char not in _SELECTION_ID_CHARS for char in selection_reference_id
    ):
        raise ChronicleDecisionInputReferenceError(
            "selection_reference_id is not a bounded local tracking identity"
        )

    _require_bounded_string(
        document,
        "chronicle_repository",
        max_length=_CHRONICLE_REPOSITORY_MAX,
    )
    _require_commit(document.get("chronicle_commit"))
    _require_safe_relative_path(document.get("relative_path"))

    reference_kind = document.get("reference_kind")
    if reference_kind not in ALLOWED_REFERENCE_KINDS:
        raise ChronicleDecisionInputReferenceError(
            "unsupported reference_kind"
        )
    provenance_status = document.get("provenance_status")
    if provenance_status not in ALLOWED_PROVENANCE_STATUSES:
        raise ChronicleDecisionInputReferenceError(
            "unsupported provenance_status"
        )

    if "section" in document:
        section = _require_bounded_string(document, "section", max_length=_SECTION_MAX)
        if (
            reference_kind == REFERENCE_KIND_OBSERVATION
            and _normalize_section(section) in _KNOWN_INTERPRETATION_SECTIONS
        ):
            raise ChronicleDecisionInputReferenceError(
                "known interpretation section cannot be labeled observation"
            )
    if "rationale" in document:
        _require_bounded_string(document, "rationale", max_length=_RATIONALE_MAX)

    has_content_address = "content_address" in document
    has_algorithm = "content_address_algorithm" in document
    if has_content_address != has_algorithm:
        raise ChronicleDecisionInputReferenceError(
            "content_address and content_address_algorithm must be supplied together"
        )
    if has_content_address:
        _require_bounded_string(
            document,
            "content_address",
            max_length=_CONTENT_ADDRESS_MAX,
        )
        _require_bounded_string(
            document,
            "content_address_algorithm",
            max_length=_CONTENT_ADDRESS_ALGORITHM_MAX,
        )

    _require_non_claims(document.get("non_claims"))

    result: dict[str, Any] = {}
    for key in (
        "schema_id",
        "schema_version",
        "artifact_class",
        "selection_reference_id",
        "chronicle_repository",
        "chronicle_commit",
        "relative_path",
        "reference_kind",
        "provenance_status",
        "owner_or_authorized_selector",
        "non_claims",
        "section",
        "rationale",
        "content_address",
        "content_address_algorithm",
    ):
        if key in document:
            value = document[key]
            if key == "non_claims":
                result[key] = dict(NON_CLAIMS)
            else:
                result[key] = value
    return result


def _require_const(document: Mapping[str, Any], key: str, expected: Any) -> None:
    if document.get(key) != expected:
        raise ChronicleDecisionInputReferenceError(f"invalid {key}")


def _require_bounded_string(
    document: Mapping[str, Any],
    key: str,
    *,
    max_length: int,
) -> str:
    value = document.get(key)
    if not isinstance(value, str) or value == "" or len(value) > max_length:
        raise ChronicleDecisionInputReferenceError(f"invalid {key}")
    return value


def _require_commit(value: Any) -> None:
    if not isinstance(value, str) or len(value) != _COMMIT_HEX_LENGTH:
        raise ChronicleDecisionInputReferenceError("missing or invalid chronicle_commit")
    if any(char not in _HEX_DIGITS for char in value):
        raise ChronicleDecisionInputReferenceError("invalid chronicle_commit")


def _require_safe_relative_path(value: Any) -> None:
    if not isinstance(value, str) or value == "" or len(value) > _RELATIVE_PATH_MAX:
        raise ChronicleDecisionInputReferenceError("missing or invalid relative_path")
    if value.startswith("/") or value.startswith("\\"):
        raise ChronicleDecisionInputReferenceError("unsafe relative_path")
    if len(value) >= 2 and value[0].isalpha() and value[1] == ":":
        raise ChronicleDecisionInputReferenceError("unsafe relative_path")
    lowered = value.lower()
    if any(token in lowered for token in _FORBIDDEN_PATH_TOKENS):
        raise ChronicleDecisionInputReferenceError("unsafe relative_path")
    if "\\" in value:
        raise ChronicleDecisionInputReferenceError("unsafe relative_path")
    segments = value.split("/")
    if any(segment in ("", ".", "..") for segment in segments):
        raise ChronicleDecisionInputReferenceError("unsafe relative_path")
    for segment in segments:
        if any(char not in _RELATIVE_PATH_SEGMENT_CHARS for char in segment):
            raise ChronicleDecisionInputReferenceError("unsafe relative_path")


def _normalize_section(value: str) -> str:
    stripped = value.strip().lstrip("#").strip()
    return " ".join(stripped.lower().split())


def _require_non_claims(value: Any) -> None:
    if not isinstance(value, Mapping):
        raise ChronicleDecisionInputReferenceError("invalid non_claims")
    expected_keys = frozenset(NON_CLAIMS)
    actual_keys = {str(key) for key in value.keys()}
    if actual_keys != expected_keys:
        raise ChronicleDecisionInputReferenceError("invalid non_claims")
    for key, expected in NON_CLAIMS.items():
        if value.get(key) is not expected:
            raise ChronicleDecisionInputReferenceError("invalid non_claims")
