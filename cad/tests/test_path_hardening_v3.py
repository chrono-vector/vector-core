"""CAD-Vortex additive v3 emitted-path schema tests.

Does not modify frozen v1 or accepted v2 tests. Default lineage emission remains v2.
v3 is emitted only when the caller explicitly pins it.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from cad_vortex import ingest
from cad_vortex.model import (
    ADMISSIBILITY_POSTURE,
    LABEL_ACCEPTED,
    LABEL_REFUSED,
    LINEAGE_KIND,
    NORMALIZATION_VERSION,
    OBSERVATION_POSTURE,
    SCHEMA_VERSION,
    SCHEMA_VERSION_V2,
    SCHEMA_VERSION_V3,
)
from cad_vortex.normalize import canonicalize_era_relative_path, observation_candidate_id
from test_intake import (
    FIXTURE,
    REQUIRED_FIELDS,
    SCHEMA_PATH,
    assert_conforms_to_v1_schema,
    make_envelope,
    runtime_source_text,
)
from test_lineage_v2 import (
    LINEAGE_KEYS,
    SCHEMA_V2_PATH,
    assert_conforms_to_v2_schema,
    make_lineage,
)

REPO_ROOT = Path(__file__).resolve().parents[1]
SCHEMA_V3_PATH = REPO_ROOT / "schemas" / "observation_candidate_v3.schema.json"
V3_REQUIRED_FIELDS = REQUIRED_FIELDS[:10] + ("lineage",) + REQUIRED_FIELDS[10:]

CANONICAL_EMITTED_ACCEPT = (
    "cathedral_main.py",
    "dir/file.txt",
    "notes/04 VECTOR/file.txt",
    "ドキュメント/ファイル.txt",
    "café/naïve.txt",
    ".hidden",
    "file..txt",
    "dir/foo:bar.txt",
)

CANONICAL_OUTPUT_REJECT = (
    "",
    ".",
    "..",
    "a/../b",
    "a/../b.txt",
    "notes/../secret.txt",
    "a/./b",
    "a/./b.txt",
    "/tmp/file.txt",
    "C:/tmp/file.txt",
    "c:/tmp/file.txt",
    "C:foo",
    "https://example.invalid/a.py",
    "http:",
    "ftp:",
    "file:",
    "foo://bar",
    "a/",
    "a//b",
)


def load_schema(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def v3_schema_accepts_path(value: object) -> bool:
    path_schema = load_schema(SCHEMA_V3_PATH)["properties"]["lineage"]["properties"]["era_relative_path"]
    if not isinstance(value, str):
        return False
    if len(value) < path_schema.get("minLength", 0):
        return False
    for clause in path_schema["allOf"]:
        if "pattern" in clause:
            if re.search(clause["pattern"], value) is None:
                return False
        elif "not" in clause and "pattern" in clause["not"]:
            if re.search(clause["not"]["pattern"], value) is not None:
                return False
        else:
            raise AssertionError(f"unexpected v3 path clause: {clause!r}")
    return True


def assert_conforms_to_v3_schema(document: dict) -> None:
    schema = load_schema(SCHEMA_V3_PATH)
    properties = schema["properties"]
    assert set(document.keys()) == set(schema["required"]) == set(V3_REQUIRED_FIELDS)
    assert schema.get("additionalProperties") is False
    assert document["schema_version"] == properties["schema_version"]["const"] == SCHEMA_VERSION_V3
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
    assert "digest_binding" not in lineage
    assert lineage["kind"] == properties["lineage"]["properties"]["kind"]["const"] == LINEAGE_KIND
    assert re.fullmatch(r"inv-[0-9]{5}", lineage["era_inventory_ref"])
    assert re.fullmatch(r"raw_[a-z0-9_]+_dump", lineage["era_source_dump_id"])
    assert v3_schema_accepts_path(lineage["era_relative_path"])
    assert "\\" not in lineage["era_relative_path"]
    assert re.fullmatch(r"[0-9a-f]{64}", lineage["era_sha256"])
    if digest is not None:
        assert lineage["era_sha256"] == digest


class TestFrozenSchemasUnchanged:
    def test_v1_schema_file_still_has_no_lineage(self):
        schema = load_schema(SCHEMA_PATH)
        assert schema["properties"]["schema_version"]["const"] == SCHEMA_VERSION
        assert "lineage" not in schema["properties"]
        assert schema["properties"]["normalization_version"]["const"] == NORMALIZATION_VERSION

    def test_v2_path_constraint_remains_min_length_only(self):
        schema = load_schema(SCHEMA_V2_PATH)
        path_schema = schema["properties"]["lineage"]["properties"]["era_relative_path"]
        assert schema["properties"]["schema_version"]["const"] == SCHEMA_VERSION_V2
        assert path_schema == {"type": "string", "minLength": 1}

    def test_v2_schema_still_accepts_dot_as_nonempty_string(self):
        path_schema = load_schema(SCHEMA_V2_PATH)["properties"]["lineage"]["properties"]["era_relative_path"]
        assert isinstance(".", str) and len(".") >= path_schema["minLength"]
        assert not v3_schema_accepts_path(".")


class TestEmittedPathSchemaGrammar:
    def test_schema_accepts_canonical_emitted_paths(self):
        for path in CANONICAL_EMITTED_ACCEPT:
            assert v3_schema_accepts_path(path), path

    def test_schema_rejects_canonical_malformed_output_forms(self):
        for path in CANONICAL_OUTPUT_REJECT:
            assert not v3_schema_accepts_path(path), path

    def test_schema_rejects_backslash_form_because_it_is_not_emitted_output(self):
        raw = "notes\\04 VECTOR\\file.txt"
        emitted = "notes/04 VECTOR/file.txt"
        assert canonicalize_era_relative_path(raw) == emitted
        assert v3_schema_accepts_path(emitted)
        assert not v3_schema_accepts_path(raw)

    def test_schema_does_not_reject_spaces_unicode_hidden_or_ordinary_colon(self):
        for path in (
            "notes/04 VECTOR/file.txt",
            "ドキュメント/ファイル.txt",
            ".hidden",
            "file..txt",
            "dir/foo:bar.txt",
        ):
            assert v3_schema_accepts_path(path), path
            assert canonicalize_era_relative_path(path) == path


class TestSchemaRuntimeCorrespondence:
    def test_accepted_emitted_paths_match_runtime(self):
        for path in CANONICAL_EMITTED_ACCEPT:
            canonical = canonicalize_era_relative_path(path)
            assert canonical == path
            assert v3_schema_accepts_path(canonical)

    def test_rejected_output_forms_match_runtime(self):
        for path in CANONICAL_OUTPUT_REJECT:
            assert canonicalize_era_relative_path(path) is None
            assert not v3_schema_accepts_path(path)

    def test_runtime_canonicalizes_before_emitted_schema_meaning(self):
        raw = "notes\\04 VECTOR\\file.txt"
        canonical = canonicalize_era_relative_path(raw)
        assert canonical == "notes/04 VECTOR/file.txt"
        assert v3_schema_accepts_path(canonical)
        candidate = ingest(
            make_envelope(
                FIXTURE,
                schema_version=SCHEMA_VERSION_V3,
                lineage=make_lineage(FIXTURE, era_relative_path=raw),
            )
        )
        document = candidate.to_dict()
        assert candidate.admissibility_label == LABEL_ACCEPTED
        assert document["lineage"]["era_relative_path"] == canonical
        assert_conforms_to_v3_schema(document)


class TestExplicitV3PinSelection:
    def test_explicit_v3_pin_plus_valid_lineage_emits_v3(self):
        candidate = ingest(
            make_envelope(
                FIXTURE,
                schema_version=SCHEMA_VERSION_V3,
                lineage=make_lineage(FIXTURE),
            )
        )
        document = candidate.to_dict()
        assert candidate.admissibility_label == LABEL_ACCEPTED
        assert document["schema_version"] == SCHEMA_VERSION_V3
        assert document["lineage"]["era_relative_path"] == "cathedral_main.py"
        assert_conforms_to_v3_schema(document)

    def test_omitted_pin_plus_valid_lineage_still_emits_v2(self):
        envelope = make_envelope(FIXTURE, lineage=make_lineage(FIXTURE))
        assert "schema_version" not in envelope
        candidate = ingest(envelope)
        document = candidate.to_dict()
        assert candidate.admissibility_label == LABEL_ACCEPTED
        assert document["schema_version"] == SCHEMA_VERSION_V2
        assert_conforms_to_v2_schema(document)

    def test_explicit_v2_pin_plus_valid_lineage_still_emits_v2(self):
        candidate = ingest(
            make_envelope(
                FIXTURE,
                schema_version=SCHEMA_VERSION_V2,
                lineage=make_lineage(FIXTURE),
            )
        )
        document = candidate.to_dict()
        assert candidate.admissibility_label == LABEL_ACCEPTED
        assert document["schema_version"] == SCHEMA_VERSION_V2
        assert_conforms_to_v2_schema(document)

    def test_v3_pin_without_lineage_refused_and_does_not_emit_v3(self):
        candidate = ingest(make_envelope(FIXTURE, schema_version=SCHEMA_VERSION_V3))
        document = candidate.to_dict()
        assert candidate.admissibility_label == LABEL_REFUSED
        assert document["schema_version"] == SCHEMA_VERSION
        assert "lineage" not in document
        assert_conforms_to_v1_schema(document)

    def test_v3_is_not_an_automatic_migration_from_v2(self):
        omitted = ingest(make_envelope(FIXTURE, lineage=make_lineage(FIXTURE)))
        pinned_v2 = ingest(
            make_envelope(
                FIXTURE,
                schema_version=SCHEMA_VERSION_V2,
                lineage=make_lineage(FIXTURE),
            )
        )
        assert omitted.schema_version == pinned_v2.schema_version == SCHEMA_VERSION_V2
        assert omitted.schema_version != SCHEMA_VERSION_V3

    def test_v3_pin_with_malformed_path_refused_and_does_not_emit_v3(self):
        candidate = ingest(
            make_envelope(
                FIXTURE,
                schema_version=SCHEMA_VERSION_V3,
                lineage=make_lineage(FIXTURE, era_relative_path="notes/../secret.txt"),
            )
        )
        document = candidate.to_dict()
        assert candidate.admissibility_label == LABEL_REFUSED
        assert document["schema_version"] == SCHEMA_VERSION
        assert "lineage" not in document
        assert_conforms_to_v1_schema(document)

    def test_unsupported_schema_version_refuses_and_does_not_emit_v3(self):
        candidate = ingest(
            make_envelope(
                FIXTURE,
                schema_version="cad-vortex-observation-candidate-v9",
                lineage=make_lineage(FIXTURE),
            )
        )
        document = candidate.to_dict()
        assert candidate.admissibility_label == LABEL_REFUSED
        assert document["schema_version"] != "cad-vortex-observation-candidate-v9"
        assert document["schema_version"] != SCHEMA_VERSION_V3


class TestV3AcceptedAndRejectedPathsThroughIntake:
    def test_v3_pin_accepts_authorized_emitted_paths(self):
        for path in CANONICAL_EMITTED_ACCEPT:
            candidate = ingest(
                make_envelope(
                    FIXTURE,
                    schema_version=SCHEMA_VERSION_V3,
                    lineage=make_lineage(FIXTURE, era_relative_path=path),
                )
            )
            document = candidate.to_dict()
            assert candidate.admissibility_label == LABEL_ACCEPTED, path
            assert document["lineage"]["era_relative_path"] == path
            assert_conforms_to_v3_schema(document)

    def test_v3_pin_refuses_malformed_output_forms(self):
        for path in CANONICAL_OUTPUT_REJECT:
            candidate = ingest(
                make_envelope(
                    FIXTURE,
                    schema_version=SCHEMA_VERSION_V3,
                    lineage=make_lineage(FIXTURE, era_relative_path=path),
                )
            )
            document = candidate.to_dict()
            assert candidate.admissibility_label == LABEL_REFUSED, path
            assert "lineage" not in document
            assert document["schema_version"] == SCHEMA_VERSION


class TestIdentityAndNormalizationUnchanged:
    def test_v3_does_not_change_candidate_id_or_normalization(self):
        v1 = ingest(make_envelope(FIXTURE))
        v2 = ingest(make_envelope(FIXTURE, lineage=make_lineage(FIXTURE)))
        v3 = ingest(
            make_envelope(
                FIXTURE,
                schema_version=SCHEMA_VERSION_V3,
                lineage=make_lineage(FIXTURE),
            )
        )
        expected = observation_candidate_id(
            raw_sha256=v1.raw_sha256,
            source_reference=v1.source_reference,
            source_type="local_file",
        )
        assert v1.observation_candidate_id == v2.observation_candidate_id == v3.observation_candidate_id == expected
        assert v3.observation_candidate_id.startswith("cv-oc-v1-")
        assert v1.normalization_version == v2.normalization_version == v3.normalization_version == NORMALIZATION_VERSION
        assert v3.to_dict()["normalization_version"] == "cad-vortex-normalize-v1"

    def test_different_claimed_path_keeps_same_id_on_v3(self):
        first = ingest(
            make_envelope(
                FIXTURE,
                schema_version=SCHEMA_VERSION_V3,
                lineage=make_lineage(FIXTURE, era_relative_path="a.py"),
            )
        )
        second = ingest(
            make_envelope(
                FIXTURE,
                schema_version=SCHEMA_VERSION_V3,
                lineage=make_lineage(FIXTURE, era_relative_path="b.py"),
            )
        )
        assert first.observation_candidate_id == second.observation_candidate_id
        assert first.to_dict()["lineage"]["era_relative_path"] != second.to_dict()["lineage"][
            "era_relative_path"
        ]


class TestClaimedLineageRemainsUnverified:
    def test_v3_output_does_not_claim_verified_lineage(self):
        document = ingest(
            make_envelope(
                FIXTURE,
                schema_version=SCHEMA_VERSION_V3,
                lineage=make_lineage(FIXTURE),
            )
        ).to_dict()
        serialized = json.dumps(document)
        assert document["lineage"]["kind"] == "era_claimed"
        assert "assertion" not in document["lineage"]
        assert "digest_binding" not in document["lineage"]
        assert "era_verified" not in serialized
        assert "verified_lineage" not in serialized

    def test_v3_document_is_not_a_v2_document(self):
        document = ingest(
            make_envelope(
                FIXTURE,
                schema_version=SCHEMA_VERSION_V3,
                lineage=make_lineage(FIXTURE),
            )
        ).to_dict()
        v2_schema = load_schema(SCHEMA_V2_PATH)
        assert document["schema_version"] != v2_schema["properties"]["schema_version"]["const"]
        assert document["schema_version"] == SCHEMA_VERSION_V3


class TestV3Boundary:
    def test_no_lineage_still_emits_frozen_v1(self):
        candidate = ingest(make_envelope(FIXTURE))
        document = candidate.to_dict()
        assert candidate.admissibility_label == LABEL_ACCEPTED
        assert document["schema_version"] == SCHEMA_VERSION
        assert "lineage" not in document
        assert_conforms_to_v1_schema(document)

    def test_bridge_inadmissible_and_descriptive_only_preserved(self):
        document = ingest(
            make_envelope(
                FIXTURE,
                schema_version=SCHEMA_VERSION_V3,
                lineage=make_lineage(FIXTURE),
            )
        ).to_dict()
        assert document["admissibility_posture"] == ADMISSIBILITY_POSTURE == "BRIDGE_INADMISSIBLE"
        assert document["observation_posture"] == OBSERVATION_POSTURE == "descriptive_only"

    def test_runtime_does_not_read_era_or_write_chronicle(self):
        text = runtime_source_text()
        assert "external_research_archive" not in text
        assert "INVENTORY_MANIFEST" not in text
        document = ingest(
            make_envelope(
                FIXTURE,
                schema_version=SCHEMA_VERSION_V3,
                lineage=make_lineage(FIXTURE),
            )
        ).to_dict()
        serialized = json.dumps(document)
        assert "ChronicleRecordV0" not in serialized
        assert "chronicle_record" not in serialized
        assert "cv-inv-" not in serialized
        assert "cv-dump-" not in serialized
        assert "assertion" not in document["lineage"]
        assert "digest_binding" not in document["lineage"]
        assert "verification_status" not in document["lineage"]
        assert document["lineage"]["kind"] == "era_claimed"
