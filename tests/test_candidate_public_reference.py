"""Public-tree synthetic checks. No real replay, Ingress, or Witness."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCHEMAS = ROOT / "schemas"


def test_all_top_level_json_files_parse() -> None:
    json_files = list(SCHEMAS.glob("*.json"))
    json_files += list((ROOT / "cad" / "schemas").glob("*.json"))
    json_files += list((ROOT / "integrations" / "weaver").glob("*.json"))
    json_files += list((ROOT / "examples").glob("*.json"))
    json_files.append(ROOT / "PUBLIC_EXPORT_MANIFEST.json")
    assert json_files, "expected JSON files in the public tree"
    for path in json_files:
        with path.open(encoding="utf-8") as handle:
            json.load(handle)


def test_synthetic_decision_trace_is_labeled_synthetic() -> None:
    from decision_trace.synthetic_prototype import build_synthetic_decision_trace_v0

    trace = build_synthetic_decision_trace_v0()
    assert trace["artifact_class"] == "DecisionTrace"
    blob = json.dumps(trace)
    assert "synthetic://" in blob
    forbidden_user_root = "C:" + chr(92) + "Users" + chr(92)
    forbidden_dev_root = "C:" + chr(92) + "dev" + chr(92)
    assert forbidden_user_root not in blob
    assert forbidden_dev_root not in blob


def test_core_validators_import() -> None:
    import decision_process  # noqa: F401
    import ig01  # noqa: F401
    import ig02  # noqa: F401
    import replay_contract  # noqa: F401
    import verification_registry  # noqa: F401
    import weaver_handoff  # noqa: F401
    from ig03.chronicle_decision_input_reference import SCHEMA_ID
    from ig05.decision_trace_structural_verification import RECORD_CLASS
    from ig06.verification_pre_handoff_envelope import RECORD_CLASS as IG06_CLASS
    from ig07.decision_trace_human_explanation import RECORD_CLASS as IG07_CLASS

    assert SCHEMA_ID
    assert RECORD_CLASS
    assert IG06_CLASS
    assert IG07_CLASS


def test_cad_synthetic_intake_roundtrip(tmp_path: Path) -> None:
    from cad_vortex import ingest

    fixture = ROOT / "cad" / "tests" / "fixtures" / "canonical.txt"
    target = tmp_path / "canonical.txt"
    target.write_bytes(fixture.read_bytes())
    candidate = ingest(
        {
            "source_type": "local_file",
            "source_reference": str(target),
            "original_filename": target.name,
            "ingested_at": "2026-08-17T05:31:00Z",
        }
    )
    assert candidate.admissibility_label in {
        "accepted-for-structured-observation",
        "quarantined",
        "refused",
        "unsupported",
    }
    assert candidate.admissibility_posture == "BRIDGE_INADMISSIBLE"


def test_ig05_structural_check_on_synthetic_trace() -> None:
    jsonschema = pytest.importorskip("jsonschema")
    from decision_trace.synthetic_prototype import build_synthetic_decision_trace_v0
    from ig05.decision_trace_structural_verification import (
        DISPOSITION_FAILED,
        DISPOSITION_PASSED,
        verify_decision_trace_structure,
    )

    schema = json.loads((SCHEMAS / "decision_trace_v0.schema.json").read_text(encoding="utf-8"))
    trace = build_synthetic_decision_trace_v0()
    result = verify_decision_trace_structure(trace, schema)
    assert result["structural_disposition"] in {DISPOSITION_PASSED, DISPOSITION_FAILED}
    assert jsonschema is not None


def test_readme_links_resolve() -> None:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for name in (
        "ARCHITECTURE.md",
        "BOUNDARIES_AND_NONCLAIMS.md",
        "COMPONENT_MAP.md",
        "LICENSE",
        "LICENSE_DECISION.md",
        "NOTICE",
        "PUBLIC_EXPORT_MANIFEST.json",
        "docs/CHRONICLE_PUBLIC_INTERFACE.md",
        "docs/ERA_PRIVATE_PRESERVATION.md",
        "integrations/weaver/README.md",
    ):
        assert name.replace("\\", "/") in readme.replace("\\", "/")
        assert (ROOT / name).is_file(), name


def test_public_tree_preserves_nonclaims_and_publication_marker() -> None:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "Owner-authorized initial publication" in readme
    assert "NOT** Evidence admission" in readme or "NOT Evidence admission" in readme
    assert "Stage 6" in readme
    architecture = (ROOT / "ARCHITECTURE.md").read_text(encoding="utf-8")
    assert "already released" in architecture.lower()
    assert "not a governance authority" in architecture.lower()
    license_text = (ROOT / "LICENSE").read_text(encoding="utf-8")
    assert "Apache License" in license_text
    decision = (ROOT / "LICENSE_DECISION.md").read_text(encoding="utf-8")
    assert "OWNER_SELECTED_APACHE_2_0" in decision
