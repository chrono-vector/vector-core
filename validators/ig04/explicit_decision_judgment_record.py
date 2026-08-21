"""IG-04-F explicit Decision / Judgment record boundary v0.

Canonical research-only in-memory object representing an already-explicit
decision/judgment. Fail-closed. Pure / in-memory / deterministic.

This is a record boundary only. It does not decide, infer a judgment, run an
AI, assemble a Decision Trace, persist, call Guard/Gate, discover Chronicle
material, admit evidence, verify, or authorize execution.

The accepted IG-04-E producer already defines the consumable explicit-record
shape. This module formalizes that same shape: it validates and defensively
copies caller-supplied content and returns a mapping that
`build_decision_trace_v0_from_explicit_record` can consume directly.
"""

from __future__ import annotations

from typing import Any, Mapping

from ig04.decision_process_decision_trace_producer import (
    DecisionTraceProducerError,
    validate_explicit_decision_record,
)


class ExplicitDecisionJudgmentRecordError(ValueError):
    """Fail-closed structural rejection of an explicit Decision/Judgment record."""


def build_explicit_decision_judgment_record(
    data: Mapping[str, Any],
) -> dict[str, Any]:
    """Return a canonical explicit Decision/Judgment record.

    Validates fail-closed against the accepted IG-04-E explicit-record shape.
    Returns a new mapping containing only caller-supplied substantive fields.
    Does not invent judgment content, evidence, Chronicle citations, timestamps,
    identities, verified provenance, or execution authority.
    """
    if not isinstance(data, Mapping):
        raise ExplicitDecisionJudgmentRecordError(
            "explicit decision/judgment record must be a mapping"
        )
    snapshot = _json_copy(data)
    try:
        validated = validate_explicit_decision_record(snapshot)
    except DecisionTraceProducerError as exc:
        raise ExplicitDecisionJudgmentRecordError(str(exc)) from exc
    return _json_copy(validated)


def validate_explicit_decision_judgment_record(data: Mapping[str, Any]) -> None:
    """Validate an explicit caller-supplied Decision/Judgment record. Fail closed.

    Raises ExplicitDecisionJudgmentRecordError. Returns None on success.
    """
    build_explicit_decision_judgment_record(data)


def _json_copy(value: Any) -> Any:
    if isinstance(value, Mapping):
        return {str(key): _json_copy(nested) for key, nested in value.items()}
    if isinstance(value, list):
        return [_json_copy(nested) for nested in value]
    return value
