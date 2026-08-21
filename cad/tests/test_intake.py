"""CAD-Vortex v1 intake contract tests."""

from __future__ import annotations

import ast
import hashlib
import json
import re
import sys
from datetime import datetime
from pathlib import Path

import pytest

from cad_vortex import ingest
from cad_vortex.model import (
    ADMISSIBILITY_POSTURE,
    LABEL_ACCEPTED,
    LABEL_QUARANTINED,
    LABEL_REFUSED,
    LABEL_UNSUPPORTED,
    NORMALIZATION_VERSION,
    OBSERVATION_POSTURE,
    SCHEMA_VERSION,
)
from cad_vortex.normalize import observation_candidate_id, sha256_hex

REPO_ROOT = Path(__file__).resolve().parents[1]
RUNTIME_DIR = REPO_ROOT / "cad_vortex"
SCHEMA_PATH = REPO_ROOT / "schemas" / "observation_candidate_v1.schema.json"
FIXTURE = Path(__file__).resolve().parent / "fixtures" / "canonical.txt"
INGESTED_AT = "2026-08-17T05:31:00Z"
OBSERVED_AT = "2026-08-17T14:31:00+09:00"

REQUIRED_FIELDS = (
    "schema_version",
    "observation_candidate_id",
    "raw_sha256",
    "source_type",
    "source_reference",
    "observed_at",
    "ingested_at",
    "content_type",
    "normalization_version",
    "provenance",
    "classification",
    "admissibility_label",
    "admissibility_posture",
    "observation_posture",
    "raw_reference",
    "normalized_payload_reference",
)

FORBIDDEN_IMPORT_ROOTS = frozenset(
    {
        "AI_Lab",
        "ai_lab",
        "requests",
        "httpx",
        "socket",
        "urllib",
        "http",
        "aiohttp",
        "mcp",
        "openai",
        "anthropic",
        "grok",
    }
)

FORBIDDEN_RUNTIME_PATTERNS = (
    ("AI_Lab", re.compile(r"AI_Lab")),
    ("stage5", re.compile(r"stage5", re.IGNORECASE)),
    ("Guard", re.compile(r"\bGuard\b")),
    ("Gate", re.compile(r"\bGate\b")),
    ("executor", re.compile(r"\bexecutor\b")),
    ("ChronicleRecordV0", re.compile(r"ChronicleRecordV0")),
    ("requests", re.compile(r"\brequests\b")),
    ("httpx", re.compile(r"\bhttpx\b")),
    ("socket", re.compile(r"\bsocket\b")),
    ("mcp", re.compile(r"\bmcp\b", re.IGNORECASE)),
    ("openai", re.compile(r"\bopenai\b", re.IGNORECASE)),
    ("anthropic", re.compile(r"\banthropic\b", re.IGNORECASE)),
    ("grok", re.compile(r"\bgrok\b", re.IGNORECASE)),
    (
        "External Execution Control Bridge",
        re.compile(r"External Execution Control Bridge"),
    ),
)

CLOCK_CALL_RE = re.compile(
    r"datetime\.now\s*\(|datetime\.utcnow\s*\(|date\.today\s*\("
    r"|time\.time\s*\(|time\.monotonic\s*\(|time\.gmtime\s*\("
    r"|time\.localtime\s*\(|time\.clock_gettime\s*\("
)


def make_envelope(path: Path, **overrides):
    envelope = {
        "source_type": "local_file",
        "source_reference": str(path),
        "original_filename": path.name,
        "ingested_at": INGESTED_AT,
    }
    envelope.update(overrides)
    return envelope


def runtime_python_sources() -> list[Path]:
    return sorted(RUNTIME_DIR.glob("*.py"))


def runtime_source_text() -> str:
    return "\n".join(path.read_text(encoding="utf-8") for path in runtime_python_sources())


def assert_conforms_to_v1_schema(document: dict) -> None:
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    properties = schema["properties"]
    assert set(document.keys()) == set(schema["required"]) == set(REQUIRED_FIELDS)
    assert schema.get("additionalProperties") is False
    assert document["schema_version"] == properties["schema_version"]["const"] == SCHEMA_VERSION
    assert (
        document["normalization_version"]
        == properties["normalization_version"]["const"]
        == NORMALIZATION_VERSION
    )
    assert (
        document["admissibility_posture"]
        == properties["admissibility_posture"]["const"]
        == ADMISSIBILITY_POSTURE
    )
    assert (
        document["observation_posture"]
        == properties["observation_posture"]["const"]
        == OBSERVATION_POSTURE
    )
    assert document["admissibility_label"] in properties["admissibility_label"]["enum"]
    assert document["normalized_payload_reference"] is None
    assert document["classification"] == []
    assert properties["classification"]["maxItems"] == 0

    ocid = document["observation_candidate_id"]
    if ocid is not None:
        assert isinstance(ocid, str)
        assert re.fullmatch(r"cv-oc-v1-[0-9a-f]{32}", ocid)

    digest = document["raw_sha256"]
    if digest is not None:
        assert isinstance(digest, str)
        assert re.fullmatch(r"[0-9a-f]{64}", digest)

    source_type = document["source_type"]
    assert source_type in ("local_file", None)
    if document["source_reference"] is not None:
        assert isinstance(document["source_reference"], str)
        assert document["source_reference"] != ""
        assert "\\" not in document["source_reference"]

    if document["ingested_at"] is not None:
        assert isinstance(document["ingested_at"], str)
    if document["observed_at"] is not None:
        assert isinstance(document["observed_at"], str)
    assert document["content_type"] in ("text/plain; charset=utf-8", None)

    provenance = document["provenance"]
    assert set(provenance.keys()) == {"original_filename", "byte_length"}
    assert provenance["original_filename"] is None or isinstance(
        provenance["original_filename"], str
    )
    assert provenance["byte_length"] is None or (
        isinstance(provenance["byte_length"], int) and provenance["byte_length"] >= 0
    )

    raw_reference = document["raw_reference"]
    if raw_reference is not None:
        assert set(raw_reference.keys()) == {"kind", "source_reference", "byte_length"}
        assert raw_reference["kind"] == "local_file"
        assert isinstance(raw_reference["source_reference"], str)
        assert isinstance(raw_reference["byte_length"], int)
        assert raw_reference["byte_length"] >= 0


class TestPositive:
    def test_01_canonical_utf8_input_accepted(self):
        candidate = ingest(make_envelope(FIXTURE, observed_at=OBSERVED_AT))
        document = candidate.to_dict()
        assert candidate.admissibility_label == LABEL_ACCEPTED
        assert candidate.content_type == "text/plain; charset=utf-8"
        assert_conforms_to_v1_schema(document)

    def test_02_raw_sha256_stable(self):
        payload = FIXTURE.read_bytes()
        expected = hashlib.sha256(payload).hexdigest()
        first = ingest(make_envelope(FIXTURE)).raw_sha256
        second = ingest(make_envelope(FIXTURE)).raw_sha256
        assert first == second == expected == sha256_hex(payload)
        assert first == first.lower()
        assert len(first) == 64

    def test_03_candidate_id_deterministic(self):
        candidate = ingest(make_envelope(FIXTURE))
        expected = observation_candidate_id(
            raw_sha256=candidate.raw_sha256,
            source_reference=candidate.source_reference,
            source_type="local_file",
        )
        again = ingest(make_envelope(FIXTURE))
        assert candidate.observation_candidate_id == expected == again.observation_candidate_id
        assert candidate.observation_candidate_id.startswith("cv-oc-v1-")
        assert len(candidate.observation_candidate_id) == len("cv-oc-v1-") + 32

    def test_04_payload_bytes_unchanged(self):
        before = FIXTURE.read_bytes()
        candidate = ingest(make_envelope(FIXTURE))
        after = FIXTURE.read_bytes()
        assert before == after
        assert candidate.normalized_payload_reference is None
        assert candidate.raw_sha256 == hashlib.sha256(before).hexdigest()
        assert candidate.provenance.byte_length == len(before)

    def test_05_valid_provenance_accepted(self):
        candidate = ingest(make_envelope(FIXTURE, observed_at=OBSERVED_AT))
        payload = FIXTURE.read_bytes()
        assert candidate.admissibility_label == LABEL_ACCEPTED
        assert candidate.provenance.original_filename == FIXTURE.name
        assert candidate.provenance.byte_length == len(payload)
        assert candidate.raw_reference is not None
        assert candidate.raw_reference.kind == "local_file"
        assert candidate.raw_reference.byte_length == len(payload)
        assert candidate.raw_reference.source_reference == candidate.source_reference
        assert candidate.ingested_at == INGESTED_AT
        assert candidate.observed_at == OBSERVED_AT

    def test_06_repeat_input_identical_structural_candidate(self):
        envelope = make_envelope(FIXTURE, observed_at=OBSERVED_AT)
        first = ingest(envelope).to_dict()
        second = ingest(envelope).to_dict()
        assert first == second

    def test_07_missing_observed_at_remains_null(self):
        candidate = ingest(make_envelope(FIXTURE))
        assert "observed_at" not in make_envelope(FIXTURE)
        assert candidate.observed_at is None
        assert candidate.admissibility_label == LABEL_ACCEPTED


class TestDedup:
    def test_08_same_bytes_same_source_same_id(self, tmp_path: Path):
        path = tmp_path / "canonical.txt"
        path.write_bytes(FIXTURE.read_bytes())
        first = ingest(make_envelope(path))
        second = ingest(make_envelope(path))
        assert first.raw_sha256 == second.raw_sha256
        assert first.observation_candidate_id == second.observation_candidate_id
        assert first.to_dict() == second.to_dict()

    def test_09_same_bytes_different_source_same_hash_different_id(self, tmp_path: Path):
        payload = FIXTURE.read_bytes()
        left = tmp_path / "left.txt"
        right = tmp_path / "right.txt"
        left.write_bytes(payload)
        right.write_bytes(payload)
        first = ingest(make_envelope(left))
        second = ingest(make_envelope(right))
        assert first.raw_sha256 == second.raw_sha256
        assert first.observation_candidate_id != second.observation_candidate_id

    def test_10_changed_bytes_same_source_different_hash_and_id(self, tmp_path: Path):
        path = tmp_path / "mutable.txt"
        path.write_bytes(b"cad-vortex-v1-one\n")
        first = ingest(make_envelope(path))
        path.write_bytes(b"cad-vortex-v1-two\n")
        second = ingest(make_envelope(path))
        assert first.source_reference == second.source_reference
        assert first.raw_sha256 != second.raw_sha256
        assert first.observation_candidate_id != second.observation_candidate_id


class TestNegative:
    def test_11_missing_source_reference_refused(self):
        envelope = make_envelope(FIXTURE)
        del envelope["source_reference"]
        candidate = ingest(envelope)
        assert candidate.admissibility_label == LABEL_REFUSED
        assert candidate.source_reference is None
        assert candidate.observation_candidate_id is None
        assert_conforms_to_v1_schema(candidate.to_dict())

    def test_12_filename_conflict_refused(self):
        candidate = ingest(make_envelope(FIXTURE, original_filename="other.txt"))
        assert candidate.admissibility_label == LABEL_REFUSED

    def test_13_directory_unsupported(self, tmp_path: Path):
        directory = tmp_path / "incoming"
        directory.mkdir()
        candidate = ingest(make_envelope(directory))
        assert candidate.admissibility_label == LABEL_UNSUPPORTED
        assert candidate.observation_candidate_id is None
        assert_conforms_to_v1_schema(candidate.to_dict())

    def test_14_invalid_observed_at_refused(self):
        candidate = ingest(make_envelope(FIXTURE, observed_at="2026-08-17T05:31:00"))
        assert candidate.admissibility_label == LABEL_REFUSED
        assert candidate.observed_at is None

    def test_15_expected_sha256_mismatch_refused(self):
        candidate = ingest(make_envelope(FIXTURE, expected_sha256="0" * 64))
        assert candidate.admissibility_label == LABEL_REFUSED
        assert candidate.raw_sha256 == sha256_hex(FIXTURE.read_bytes())
        assert candidate.observation_candidate_id is not None

    def test_16_https_live_source_refused(self):
        envelope = {
            "source_type": "local_file",
            "source_reference": "https://example.invalid/canonical.txt",
            "original_filename": "canonical.txt",
            "ingested_at": INGESTED_AT,
        }
        candidate = ingest(envelope)
        assert candidate.admissibility_label == LABEL_REFUSED
        assert candidate.observation_candidate_id is None
        live = ingest(
            {
                "source_type": "https",
                "source_reference": "https://example.invalid/canonical.txt",
                "original_filename": "canonical.txt",
                "ingested_at": INGESTED_AT,
            }
        )
        assert live.admissibility_label == LABEL_REFUSED

    def test_17_non_utf8_unsupported(self, tmp_path: Path):
        path = tmp_path / "binary.bin"
        path.write_bytes(b"\xff\xfe\x00\x00not-utf8")
        candidate = ingest(make_envelope(path))
        assert candidate.admissibility_label == LABEL_UNSUPPORTED
        assert candidate.content_type is None
        assert candidate.raw_sha256 == sha256_hex(path.read_bytes())
        assert_conforms_to_v1_schema(candidate.to_dict())


class TestBoundary:
    def test_18_no_chronicle_record_v0_generation_or_write(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
        monkeypatch.chdir(tmp_path)
        before = {path.relative_to(tmp_path) for path in tmp_path.rglob("*")}
        candidate = ingest(make_envelope(FIXTURE))
        after = {path.relative_to(tmp_path) for path in tmp_path.rglob("*")}
        assert after == before
        document = json.dumps(candidate.to_dict())
        assert "ChronicleRecordV0" not in document
        assert "chronicle_record" not in document
        assert "ChronicleRecordV0" not in runtime_source_text()

    def test_19_no_ai_lab_import_or_call(self):
        before = set(sys.modules)
        ingest(make_envelope(FIXTURE))
        added = set(sys.modules) - before
        assert not any("AI_Lab" in name or "ai_lab" in name.lower() for name in added)
        assert not any(
            name == "AI_Lab" or name.startswith("AI_Lab.") or name.startswith("ai_lab")
            for name in sys.modules
        )
        for source in runtime_python_sources():
            tree = ast.parse(source.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        assert alias.name.split(".")[0] not in {"AI_Lab", "ai_lab"}
                if isinstance(node, ast.ImportFrom) and node.module:
                    assert node.module.split(".")[0] not in {"AI_Lab", "ai_lab"}

    def test_20_no_guard_gate_executor_import_or_call(self):
        text = runtime_source_text()
        assert re.search(r"\bGuard\b", text) is None
        assert re.search(r"\bGate\b", text) is None
        assert re.search(r"\bexecutor\b", text) is None
        for source in runtime_python_sources():
            tree = ast.parse(source.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                names: list[str] = []
                if isinstance(node, ast.Import):
                    names.extend(alias.name.split(".")[0] for alias in node.names)
                if isinstance(node, ast.ImportFrom) and node.module:
                    names.append(node.module.split(".")[0])
                for name in names:
                    assert name not in {"Guard", "Gate", "executor", "guard", "gate"}

    def test_21_no_network_access(self, monkeypatch: pytest.MonkeyPatch):
        def forbid_socket(*_args, **_kwargs):
            raise AssertionError("network access is not permitted")

        monkeypatch.setattr("socket.socket", forbid_socket)
        ingest(make_envelope(FIXTURE))
        ingest(
            {
                "source_type": "https",
                "source_reference": "https://example.invalid/canonical.txt",
                "original_filename": "canonical.txt",
                "ingested_at": INGESTED_AT,
            }
        )
        for source in runtime_python_sources():
            tree = ast.parse(source.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                names: list[str] = []
                if isinstance(node, ast.Import):
                    names.extend(alias.name.split(".")[0] for alias in node.names)
                if isinstance(node, ast.ImportFrom) and node.module:
                    names.append(node.module.split(".")[0])
                for name in names:
                    assert name not in FORBIDDEN_IMPORT_ROOTS

    def test_22_no_external_execution_control_bridge(self):
        text = runtime_source_text()
        assert "External Execution Control Bridge" not in text
        assert "external_execution_control_bridge" not in text.lower()

    def test_23_admissibility_posture_always_bridge_inadmissible(self, tmp_path: Path):
        empty = tmp_path / "empty.txt"
        empty.write_bytes(b"")
        binary = tmp_path / "binary.bin"
        binary.write_bytes(b"\xff\xff")
        directory = tmp_path / "dir"
        directory.mkdir()
        samples = [
            ingest(make_envelope(FIXTURE)),
            ingest(make_envelope(empty)),
            ingest(make_envelope(binary)),
            ingest(make_envelope(directory)),
            ingest(make_envelope(FIXTURE, original_filename="nope.txt")),
        ]
        for candidate in samples:
            assert candidate.admissibility_posture == ADMISSIBILITY_POSTURE
            assert candidate.observation_posture == OBSERVATION_POSTURE
            assert candidate.classification == []

    def test_24_implementation_does_not_read_system_current_time(self, monkeypatch: pytest.MonkeyPatch):
        import cad_vortex.normalize as normalize_mod

        class FrozenDateTime(datetime):
            @classmethod
            def now(cls, tz=None):
                raise AssertionError("system current time must not be read")

            @classmethod
            def utcnow(cls):
                raise AssertionError("system current time must not be read")

            @classmethod
            def today(cls):
                raise AssertionError("system current time must not be read")

        monkeypatch.setattr(normalize_mod, "datetime", FrozenDateTime)
        first = ingest(make_envelope(FIXTURE, observed_at=OBSERVED_AT)).to_dict()
        second = ingest(make_envelope(FIXTURE, observed_at=OBSERVED_AT)).to_dict()
        assert first == second
        assert first["ingested_at"] == INGESTED_AT
        assert first["observed_at"] == OBSERVED_AT
        assert CLOCK_CALL_RE.search(runtime_source_text()) is None


class TestAdditional:
    def test_invalid_ingested_at_refused(self):
        candidate = ingest(make_envelope(FIXTURE, ingested_at="not-a-timestamp"))
        assert candidate.admissibility_label == LABEL_REFUSED
        assert candidate.ingested_at is None

    def test_naive_timestamp_refused(self):
        naive = ingest(make_envelope(FIXTURE, ingested_at="2026-08-17T05:31:00"))
        assert naive.admissibility_label == LABEL_REFUSED
        offset = ingest(make_envelope(FIXTURE, ingested_at="2026-08-17T14:31:00+09:00"))
        assert offset.admissibility_label == LABEL_REFUSED

    def test_empty_file_quarantined(self, tmp_path: Path):
        path = tmp_path / "empty.txt"
        path.write_bytes(b"")
        candidate = ingest(make_envelope(path))
        assert candidate.admissibility_label == LABEL_QUARANTINED
        assert candidate.raw_sha256 == sha256_hex(b"")
        assert candidate.provenance.byte_length == 0
        assert candidate.content_type == "text/plain; charset=utf-8"
        assert_conforms_to_v1_schema(candidate.to_dict())

    def test_dot_and_dotdot_source_path_refused(self, tmp_path: Path):
        path = tmp_path / "canonical.txt"
        path.write_bytes(FIXTURE.read_bytes())
        dotted = str(tmp_path).replace("\\", "/") + "/./canonical.txt"
        traversed = str(tmp_path).replace("\\", "/") + "/subdir/../canonical.txt"
        dot = ingest(
            {
                "source_type": "local_file",
                "source_reference": dotted,
                "original_filename": "canonical.txt",
                "ingested_at": INGESTED_AT,
            }
        )
        dotdot = ingest(
            {
                "source_type": "local_file",
                "source_reference": traversed,
                "original_filename": "canonical.txt",
                "ingested_at": INGESTED_AT,
            }
        )
        assert dot.admissibility_label == LABEL_REFUSED
        assert dotdot.admissibility_label == LABEL_REFUSED
        assert dot.observation_candidate_id is None
        assert dotdot.observation_candidate_id is None

    def test_file_scheme_source_refused(self):
        candidate = ingest(
            {
                "source_type": "local_file",
                "source_reference": "file:///C:/tmp/canonical.txt",
                "original_filename": "canonical.txt",
                "ingested_at": INGESTED_AT,
            }
        )
        assert candidate.admissibility_label == LABEL_REFUSED
        assert candidate.observation_candidate_id is None

    def test_era_inventory_reference_unsupported(self):
        candidate = ingest(
            {
                "source_type": "era_inventory",
                "source_reference": "inv-20260704-001",
                "original_filename": "inv-20260704-001",
                "ingested_at": INGESTED_AT,
            }
        )
        assert candidate.admissibility_label == LABEL_UNSUPPORTED

    def test_schema_correspondence_all_dispositions(self, tmp_path: Path):
        empty = tmp_path / "empty.txt"
        empty.write_bytes(b"")
        binary = tmp_path / "binary.bin"
        binary.write_bytes(b"\x80\x81")
        directory = tmp_path / "dir"
        directory.mkdir()
        accepted = ingest(make_envelope(FIXTURE)).to_dict()
        quarantined = ingest(make_envelope(empty)).to_dict()
        refused = ingest(make_envelope(FIXTURE, original_filename="nope.txt")).to_dict()
        unsupported = ingest(make_envelope(directory)).to_dict()
        assert accepted["admissibility_label"] == LABEL_ACCEPTED
        assert quarantined["admissibility_label"] == LABEL_QUARANTINED
        assert refused["admissibility_label"] == LABEL_REFUSED
        assert unsupported["admissibility_label"] == LABEL_UNSUPPORTED
        for document in (accepted, quarantined, refused, unsupported):
            assert_conforms_to_v1_schema(document)

    def test_forbidden_runtime_terms_absent_from_implementation(self):
        text = runtime_source_text()
        for label, pattern in FORBIDDEN_RUNTIME_PATTERNS:
            assert pattern.search(text) is None, label
