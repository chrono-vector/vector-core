"""CAD-Vortex additive v2 claimed-lineage contract tests.

Does not modify frozen v1 exact-key tests. Missing lineage remains the v1 path.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from cad_vortex import ingest
from cad_vortex.model import (
    ADMISSIBILITY_POSTURE,
    LABEL_ACCEPTED,
    LABEL_QUARANTINED,
    LABEL_REFUSED,
    LABEL_UNSUPPORTED,
    LINEAGE_KIND,
    NORMALIZATION_VERSION,
    OBSERVATION_POSTURE,
    SCHEMA_VERSION,
    SCHEMA_VERSION_V2,
)
from cad_vortex.normalize import observation_candidate_id, sha256_hex
from test_intake import (
    FIXTURE,
    INGESTED_AT,
    REQUIRED_FIELDS,
    SCHEMA_PATH,
    assert_conforms_to_v1_schema,
    make_envelope,
    runtime_source_text,
)

REPO_ROOT = Path(__file__).resolve().parents[1]
SCHEMA_V2_PATH = REPO_ROOT / "schemas" / "observation_candidate_v2.schema.json"
V2_REQUIRED_FIELDS = REQUIRED_FIELDS[:10] + ("lineage",) + REQUIRED_FIELDS[10:]
LINEAGE_KEYS = (
    "kind",
    "era_inventory_ref",
    "era_source_dump_id",
    "era_relative_path",
    "era_sha256",
)


def make_lineage(path: Path, **overrides):
    lineage = {
        "kind": LINEAGE_KIND,
        "era_inventory_ref": "inv-00001",
        "era_source_dump_id": "raw_void_os_dump",
        "era_relative_path": "cathedral_main.py",
        "era_sha256": sha256_hex(path.read_bytes()),
    }
    lineage.update(overrides)
    return lineage


def assert_conforms_to_v2_schema(document: dict) -> None:
    schema = json.loads(SCHEMA_V2_PATH.read_text(encoding="utf-8"))
    properties = schema["properties"]
    assert set(document.keys()) == set(schema["required"]) == set(V2_REQUIRED_FIELDS)
    assert schema.get("additionalProperties") is False
    assert document["schema_version"] == properties["schema_version"]["const"] == SCHEMA_VERSION_V2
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

    provenance = document["provenance"]
    assert set(provenance.keys()) == {"original_filename", "byte_length"}

    lineage = document["lineage"]
    assert set(lineage.keys()) == set(LINEAGE_KEYS)
    assert "assertion" not in lineage
    assert "assertion" not in properties["lineage"]["properties"]
    assert "assertion" not in properties["lineage"]["required"]
    assert lineage["kind"] == properties["lineage"]["properties"]["kind"]["const"] == LINEAGE_KIND
    assert re.fullmatch(r"inv-[0-9]{5}", lineage["era_inventory_ref"])
    assert re.fullmatch(r"raw_[a-z0-9_]+_dump", lineage["era_source_dump_id"])
    assert isinstance(lineage["era_relative_path"], str)
    assert lineage["era_relative_path"] != ""
    assert "\\" not in lineage["era_relative_path"]
    assert re.fullmatch(r"[0-9a-f]{64}", lineage["era_sha256"])
    if digest is not None:
        assert lineage["era_sha256"] == digest


class TestMissingLineageRemainsV1:
    def test_omitted_lineage_emits_frozen_v1(self):
        candidate = ingest(make_envelope(FIXTURE))
        document = candidate.to_dict()
        assert candidate.admissibility_label == LABEL_ACCEPTED
        assert document["schema_version"] == SCHEMA_VERSION
        assert "lineage" not in document
        assert_conforms_to_v1_schema(document)

    def test_null_lineage_emits_frozen_v1(self):
        candidate = ingest(make_envelope(FIXTURE, lineage=None))
        document = candidate.to_dict()
        assert candidate.admissibility_label == LABEL_ACCEPTED
        assert document["schema_version"] == SCHEMA_VERSION
        assert "lineage" not in document
        assert_conforms_to_v1_schema(document)

    def test_v1_schema_file_unchanged_has_no_lineage_property(self):
        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        assert schema["properties"]["schema_version"]["const"] == SCHEMA_VERSION
        assert "lineage" not in schema["properties"]
        assert schema["properties"]["normalization_version"]["const"] == NORMALIZATION_VERSION


class TestValidClaimedLineage:
    def test_valid_lineage_emits_v2_claimed_object(self):
        lineage = make_lineage(FIXTURE)
        candidate = ingest(make_envelope(FIXTURE, lineage=lineage))
        document = candidate.to_dict()
        assert candidate.admissibility_label == LABEL_ACCEPTED
        assert document["schema_version"] == SCHEMA_VERSION_V2
        assert document["lineage"]["kind"] == LINEAGE_KIND
        assert "assertion" not in document["lineage"]
        assert document["lineage"]["era_inventory_ref"] == "inv-00001"
        assert document["lineage"]["era_source_dump_id"] == "raw_void_os_dump"
        assert document["lineage"]["era_relative_path"] == "cathedral_main.py"
        assert document["lineage"]["era_sha256"] == candidate.raw_sha256
        assert_conforms_to_v2_schema(document)

    def test_omitted_pin_plus_valid_lineage_emits_v2(self):
        envelope = make_envelope(FIXTURE, lineage=make_lineage(FIXTURE))
        assert "schema_version" not in envelope
        candidate = ingest(envelope)
        assert candidate.schema_version == SCHEMA_VERSION_V2
        assert candidate.admissibility_label == LABEL_ACCEPTED

    def test_v2_pin_plus_valid_lineage_emits_v2(self):
        candidate = ingest(
            make_envelope(
                FIXTURE,
                schema_version=SCHEMA_VERSION_V2,
                lineage=make_lineage(FIXTURE),
            )
        )
        assert candidate.schema_version == SCHEMA_VERSION_V2
        assert candidate.admissibility_label == LABEL_ACCEPTED
        assert_conforms_to_v2_schema(candidate.to_dict())

    def test_canonical_dump_ids_accepted(self):
        for dump_id in (
            "raw_void_os_dump",
            "raw_vois_os_2_dump",
            "raw_cathedral_constitutional_dump",
        ):
            candidate = ingest(
                make_envelope(FIXTURE, lineage=make_lineage(FIXTURE, era_source_dump_id=dump_id))
            )
            assert candidate.admissibility_label == LABEL_ACCEPTED
            assert candidate.to_dict()["lineage"]["era_source_dump_id"] == dump_id

    def test_backslash_relative_path_canonicalized(self):
        candidate = ingest(
            make_envelope(
                FIXTURE,
                lineage=make_lineage(FIXTURE, era_relative_path="notes\\04 VECTOR\\file.txt"),
            )
        )
        assert candidate.admissibility_label == LABEL_ACCEPTED
        assert candidate.to_dict()["lineage"]["era_relative_path"] == "notes/04 VECTOR/file.txt"

    def test_valid_explicit_kind_era_claimed_accepted(self):
        lineage = make_lineage(FIXTURE, kind="era_claimed")
        candidate = ingest(make_envelope(FIXTURE, lineage=lineage))
        document = candidate.to_dict()
        assert candidate.admissibility_label == LABEL_ACCEPTED
        assert document["schema_version"] == SCHEMA_VERSION_V2
        assert document["lineage"]["kind"] == "era_claimed"
        assert "assertion" not in document["lineage"]
        assert_conforms_to_v2_schema(document)


class TestIdentityUnchanged:
    def test_lineage_does_not_change_candidate_id(self):
        without = ingest(make_envelope(FIXTURE))
        with_lineage = ingest(make_envelope(FIXTURE, lineage=make_lineage(FIXTURE)))
        expected = observation_candidate_id(
            raw_sha256=without.raw_sha256,
            source_reference=without.source_reference,
            source_type="local_file",
        )
        assert without.observation_candidate_id == with_lineage.observation_candidate_id == expected
        assert with_lineage.observation_candidate_id.startswith("cv-oc-v1-")
        assert without.raw_sha256 == with_lineage.raw_sha256
        assert without.normalization_version == with_lineage.normalization_version == NORMALIZATION_VERSION

    def test_different_claimed_path_keeps_same_id(self):
        first = ingest(
            make_envelope(FIXTURE, lineage=make_lineage(FIXTURE, era_relative_path="a.py"))
        )
        second = ingest(
            make_envelope(FIXTURE, lineage=make_lineage(FIXTURE, era_relative_path="b.py"))
        )
        assert first.observation_candidate_id == second.observation_candidate_id
        assert first.to_dict()["lineage"]["era_relative_path"] != second.to_dict()["lineage"][
            "era_relative_path"
        ]


class TestMalformedLineageRefused:
    def test_historical_inventory_id_refused(self):
        candidate = ingest(
            make_envelope(
                FIXTURE,
                lineage=make_lineage(FIXTURE, era_inventory_ref="inv-20260704-001"),
            )
        )
        document = candidate.to_dict()
        assert candidate.admissibility_label == LABEL_REFUSED
        assert "lineage" not in document
        assert_conforms_to_v1_schema(document)

    def test_cv_inv_and_cv_dump_refs_refused(self):
        for value in ("cv-inv-00001", "cv-dump-00001", "cv-inv-20260817-001"):
            candidate = ingest(
                make_envelope(FIXTURE, lineage=make_lineage(FIXTURE, era_inventory_ref=value))
            )
            assert candidate.admissibility_label == LABEL_REFUSED
            assert "lineage" not in candidate.to_dict()

    def test_historical_dump_id_refused(self):
        candidate = ingest(
            make_envelope(
                FIXTURE,
                lineage=make_lineage(FIXTURE, era_source_dump_id="dump-20260704-void"),
            )
        )
        assert candidate.admissibility_label == LABEL_REFUSED
        assert "lineage" not in candidate.to_dict()

    def test_missing_inner_field_refused(self):
        lineage = make_lineage(FIXTURE)
        del lineage["era_relative_path"]
        candidate = ingest(make_envelope(FIXTURE, lineage=lineage))
        assert candidate.admissibility_label == LABEL_REFUSED
        assert "lineage" not in candidate.to_dict()

    def test_extra_inner_key_refused(self):
        lineage = make_lineage(FIXTURE, verified=True)
        candidate = ingest(make_envelope(FIXTURE, lineage=lineage))
        assert candidate.admissibility_label == LABEL_REFUSED
        assert "lineage" not in candidate.to_dict()

    def test_missing_kind_refused(self):
        lineage = make_lineage(FIXTURE)
        del lineage["kind"]
        candidate = ingest(make_envelope(FIXTURE, lineage=lineage))
        document = candidate.to_dict()
        assert candidate.admissibility_label == LABEL_REFUSED
        assert "lineage" not in document
        assert_conforms_to_v1_schema(document)

    def test_null_kind_refused(self):
        candidate = ingest(make_envelope(FIXTURE, lineage=make_lineage(FIXTURE, kind=None)))
        assert candidate.admissibility_label == LABEL_REFUSED
        assert "lineage" not in candidate.to_dict()

    def test_empty_kind_refused(self):
        candidate = ingest(make_envelope(FIXTURE, lineage=make_lineage(FIXTURE, kind="")))
        assert candidate.admissibility_label == LABEL_REFUSED
        assert "lineage" not in candidate.to_dict()

    def test_wrong_kind_refused(self):
        candidate = ingest(
            make_envelope(FIXTURE, lineage=make_lineage(FIXTURE, kind="era_verified"))
        )
        assert candidate.admissibility_label == LABEL_REFUSED
        assert "lineage" not in candidate.to_dict()

    def test_wrong_type_kind_refused(self):
        for value in (1, True, ["era_claimed"], {"kind": "era_claimed"}):
            candidate = ingest(make_envelope(FIXTURE, lineage=make_lineage(FIXTURE, kind=value)))
            assert candidate.admissibility_label == LABEL_REFUSED
            assert "lineage" not in candidate.to_dict()

    def test_assertion_extra_key_refused(self):
        candidate = ingest(
            make_envelope(
                FIXTURE,
                lineage=make_lineage(FIXTURE, assertion="caller_supplied_unverified"),
            )
        )
        document = candidate.to_dict()
        assert candidate.admissibility_label == LABEL_REFUSED
        assert "lineage" not in document
        assert_conforms_to_v1_schema(document)

    def test_era_sha256_mismatch_refused(self):
        candidate = ingest(
            make_envelope(FIXTURE, lineage=make_lineage(FIXTURE, era_sha256="0" * 64))
        )
        document = candidate.to_dict()
        assert candidate.admissibility_label == LABEL_REFUSED
        assert candidate.raw_sha256 == sha256_hex(FIXTURE.read_bytes())
        assert "lineage" not in document
        assert_conforms_to_v1_schema(document)

    def test_uppercase_era_sha256_refused(self):
        digest = sha256_hex(FIXTURE.read_bytes()).upper()
        candidate = ingest(
            make_envelope(FIXTURE, lineage=make_lineage(FIXTURE, era_sha256=digest))
        )
        assert candidate.admissibility_label == LABEL_REFUSED
        assert "lineage" not in candidate.to_dict()

    def test_dotdot_relative_path_refused(self):
        candidate = ingest(
            make_envelope(
                FIXTURE,
                lineage=make_lineage(FIXTURE, era_relative_path="notes/../secret.txt"),
            )
        )
        assert candidate.admissibility_label == LABEL_REFUSED
        assert "lineage" not in candidate.to_dict()

    def test_absolute_relative_path_refused(self):
        posix_abs = ingest(
            make_envelope(FIXTURE, lineage=make_lineage(FIXTURE, era_relative_path="/tmp/file.txt"))
        )
        drive_abs = ingest(
            make_envelope(
                FIXTURE,
                lineage=make_lineage(FIXTURE, era_relative_path="C:/tmp/file.txt"),
            )
        )
        assert posix_abs.admissibility_label == LABEL_REFUSED
        assert drive_abs.admissibility_label == LABEL_REFUSED
        assert "lineage" not in posix_abs.to_dict()
        assert "lineage" not in drive_abs.to_dict()

    def test_scheme_relative_path_refused(self):
        candidate = ingest(
            make_envelope(
                FIXTURE,
                lineage=make_lineage(FIXTURE, era_relative_path="https://example.invalid/a.py"),
            )
        )
        assert candidate.admissibility_label == LABEL_REFUSED

    def test_top_level_era_fields_are_extra_keys_refused(self):
        envelope = make_envelope(FIXTURE)
        envelope["era_inventory_ref"] = "inv-00001"
        envelope["era_source_dump_id"] = "raw_void_os_dump"
        envelope["era_relative_path"] = "cathedral_main.py"
        envelope["era_sha256"] = sha256_hex(FIXTURE.read_bytes())
        candidate = ingest(envelope)
        assert candidate.admissibility_label == LABEL_REFUSED
        assert "lineage" not in candidate.to_dict()

    def test_v1_pin_plus_lineage_refused(self):
        candidate = ingest(
            make_envelope(
                FIXTURE,
                schema_version=SCHEMA_VERSION,
                lineage=make_lineage(FIXTURE),
            )
        )
        document = candidate.to_dict()
        assert candidate.admissibility_label == LABEL_REFUSED
        assert document["schema_version"] == SCHEMA_VERSION
        assert "lineage" not in document
        assert_conforms_to_v1_schema(document)

    def test_v2_pin_without_lineage_refused(self):
        candidate = ingest(make_envelope(FIXTURE, schema_version=SCHEMA_VERSION_V2))
        document = candidate.to_dict()
        assert candidate.admissibility_label == LABEL_REFUSED
        assert document["schema_version"] == SCHEMA_VERSION
        assert "lineage" not in document
        assert_conforms_to_v1_schema(document)

    def test_directory_plus_lineage_refused(self, tmp_path: Path):
        directory = tmp_path / "incoming"
        directory.mkdir()
        candidate = ingest(make_envelope(directory, lineage=make_lineage(FIXTURE)))
        assert candidate.admissibility_label == LABEL_REFUSED
        assert candidate.raw_sha256 is None
        assert "lineage" not in candidate.to_dict()

    def test_lineage_wrong_type_refused(self):
        candidate = ingest(make_envelope(FIXTURE, lineage="inv-00001"))
        assert candidate.admissibility_label == LABEL_REFUSED
        assert "lineage" not in candidate.to_dict()


class TestLineageDoesNotOverrideLabels:
    def test_empty_file_plus_valid_lineage_quarantined_v2(self, tmp_path: Path):
        path = tmp_path / "empty.txt"
        path.write_bytes(b"")
        candidate = ingest(make_envelope(path, lineage=make_lineage(path)))
        assert candidate.admissibility_label == LABEL_QUARANTINED
        assert candidate.schema_version == SCHEMA_VERSION_V2
        assert_conforms_to_v2_schema(candidate.to_dict())

    def test_non_utf8_plus_valid_lineage_unsupported_v2(self, tmp_path: Path):
        path = tmp_path / "binary.bin"
        path.write_bytes(b"\xff\xfe\x00\x00not-utf8")
        candidate = ingest(make_envelope(path, lineage=make_lineage(path)))
        assert candidate.admissibility_label == LABEL_UNSUPPORTED
        assert candidate.schema_version == SCHEMA_VERSION_V2
        assert_conforms_to_v2_schema(candidate.to_dict())

    def test_filename_conflict_plus_valid_lineage_refused_v2(self):
        candidate = ingest(
            make_envelope(
                FIXTURE,
                original_filename="other.txt",
                lineage=make_lineage(FIXTURE),
            )
        )
        assert candidate.admissibility_label == LABEL_REFUSED
        assert candidate.schema_version == SCHEMA_VERSION_V2
        assert_conforms_to_v2_schema(candidate.to_dict())

    def test_valid_lineage_does_not_raise_toward_accepted(self, tmp_path: Path):
        empty = tmp_path / "empty.txt"
        empty.write_bytes(b"")
        quarantined = ingest(make_envelope(empty, lineage=make_lineage(empty)))
        assert quarantined.admissibility_label == LABEL_QUARANTINED
        assert quarantined.admissibility_posture == ADMISSIBILITY_POSTURE
        assert quarantined.observation_posture == OBSERVATION_POSTURE


class TestClaimedNotVerifiedBoundary:
    def test_v2_document_is_not_a_v1_document(self):
        document = ingest(make_envelope(FIXTURE, lineage=make_lineage(FIXTURE))).to_dict()
        v1_schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        assert "lineage" in document
        assert "lineage" not in v1_schema["properties"]
        assert set(document.keys()) != set(v1_schema["required"])

    def test_output_does_not_claim_verified_lineage(self):
        document = ingest(make_envelope(FIXTURE, lineage=make_lineage(FIXTURE))).to_dict()
        serialized = json.dumps(document)
        assert document["lineage"]["kind"] == "era_claimed"
        assert "assertion" not in document["lineage"]
        assert "caller_supplied_unverified" not in serialized
        assert "era_verified" not in serialized
        assert "verified_lineage" not in serialized

    def test_runtime_does_not_read_era_archive_or_issue_ids(self):
        text = runtime_source_text()
        assert "external_research_archive" not in text
        assert "INVENTORY_MANIFEST" not in text
        document = ingest(make_envelope(FIXTURE, lineage=make_lineage(FIXTURE))).to_dict()
        serialized = json.dumps(document)
        assert document["lineage"]["era_inventory_ref"].startswith("inv-")
        assert not document["lineage"]["era_inventory_ref"].startswith("cv-")
        assert "cv-inv-" not in serialized
        assert "cv-dump-" not in serialized
        assert "ChronicleRecordV0" not in serialized

    def test_valid_lineage_does_not_open_non_presented_files(self, tmp_path: Path, monkeypatch):
        presented = tmp_path / "presented.txt"
        payload = FIXTURE.read_bytes()
        presented.write_bytes(payload)
        lineage = {
            "kind": "era_claimed",
            "era_inventory_ref": "inv-00001",
            "era_source_dump_id": "raw_void_os_dump",
            "era_relative_path": "cathedral_main.py",
            "era_sha256": sha256_hex(payload),
        }
        opened: list[str] = []
        original_read_bytes = Path.read_bytes

        def spy_read_bytes(self: Path):
            opened.append(str(self))
            return original_read_bytes(self)

        monkeypatch.setattr(Path, "read_bytes", spy_read_bytes)
        ingest(make_envelope(presented, lineage=lineage))
        assert opened
        assert all(Path(path).name == "presented.txt" for path in opened)
