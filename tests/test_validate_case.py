from __future__ import annotations

import json

import pytest

from community.validate_case import CaseValidationError, validate_case


def test_valid_community_case(case_repo):
    root, create = case_repo
    case_dir = create()

    result = validate_case(case_dir, root)

    assert result.paper_id == "FTC-ab12"
    assert result.spans[0].span_id == "s1"


@pytest.mark.parametrize(
    ("mutation", "expected"),
    [
        (lambda data: data.update(verdict="unverified"), "rubrics.json is invalid"),
        (
            lambda data: data["spans"][0].update(granularity="page"),
            "rubrics.json is invalid",
        ),
        (
            lambda data: data["spans"].append(dict(data["spans"][0])),
            "span_id values must be unique",
        ),
    ],
)
def test_schema_rules(case_repo, mutation, expected):
    root, create = case_repo
    case_dir = create()
    rubric_path = case_dir / "rubrics.json"
    data = json.loads(rubric_path.read_text(encoding="utf-8"))
    mutation(data)
    rubric_path.write_text(json.dumps(data), encoding="utf-8")

    with pytest.raises(CaseValidationError, match=expected):
        validate_case(case_dir, root)


def test_source_quote_must_match_evidence_exactly(case_repo):
    root, create = case_repo
    case_dir = create(evidence="# Evidence\n\nDifferent capitalization and wording.\n")

    with pytest.raises(CaseValidationError, match="exact substring"):
        validate_case(case_dir, root)


def test_directory_and_collection_prefix_must_match(case_repo):
    root, create = case_repo
    case_dir = create(paper_id="FTB-ab12", directory_id="FTC-ab12")

    with pytest.raises(CaseValidationError) as exc_info:
        validate_case(case_dir, root)

    message = str(exc_info.value)
    assert "community case IDs must start with FTC-" in message
    assert "must equal paper_id" in message


def test_ids_are_globally_unique(case_repo):
    root, create = case_repo
    create()
    duplicate = create(collection="core", directory_id="FTC-ab12-copy")

    with pytest.raises(CaseValidationError, match="already used"):
        validate_case(duplicate, root)


def test_retired_id_cannot_be_reused(case_repo):
    root, create = case_repo
    case_dir = create()
    manifest = root / "core" / "MANIFEST.yaml"
    manifest.write_text(
        manifest.read_text(encoding="utf-8").replace(
            "retired_ids: []", "retired_ids: [FTC-ab12]"
        ),
        encoding="utf-8",
    )

    with pytest.raises(CaseValidationError, match="retired"):
        validate_case(case_dir, root)

