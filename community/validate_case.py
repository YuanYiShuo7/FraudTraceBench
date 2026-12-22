"""Validate one FraudTraceBench core or community case."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

import yaml
from pydantic import ValidationError

from eval.eval_agent import Rubrics


MANIFEST_FIELDS = {
    "version",
    "frozen_date",
    "benchmark_ids",
    "community_ids",
    "retired_ids",
}


class CaseValidationError(ValueError):
    """Raised when a case fails one or more validation rules."""

    def __init__(self, errors: list[str]) -> None:
        self.errors = errors
        super().__init__("\n".join(errors))


def _load_manifest(repo_root: Path) -> dict[str, Any]:
    manifest_path = repo_root / "core" / "MANIFEST.yaml"
    try:
        manifest = yaml.safe_load(manifest_path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as exc:
        raise CaseValidationError([f"cannot read {manifest_path}: {exc}"]) from exc
    if not isinstance(manifest, dict):
        raise CaseValidationError(["core/MANIFEST.yaml must contain a mapping"])
    if set(manifest) != MANIFEST_FIELDS:
        missing = sorted(MANIFEST_FIELDS - set(manifest))
        extra = sorted(set(manifest) - MANIFEST_FIELDS)
        raise CaseValidationError(
            [f"manifest fields are invalid (missing={missing}, extra={extra})"]
        )
    for key in ("benchmark_ids", "community_ids", "retired_ids"):
        if not isinstance(manifest[key], list) or not all(
            isinstance(item, str) for item in manifest[key]
        ):
            raise CaseValidationError([f"manifest {key} must be a list of strings"])
        if len(manifest[key]) != len(set(manifest[key])):
            raise CaseValidationError([f"manifest {key} contains duplicate IDs"])

    benchmark_ids = set(manifest["benchmark_ids"])
    community_ids = set(manifest["community_ids"])
    retired_ids = set(manifest["retired_ids"])
    if benchmark_ids & community_ids:
        raise CaseValidationError(["benchmark_ids and community_ids overlap"])
    if retired_ids & (benchmark_ids | community_ids):
        raise CaseValidationError(["retired_ids overlap active IDs"])
    if any(not re.fullmatch(r"FTB-[0-9a-f]{4}", item) for item in benchmark_ids):
        raise CaseValidationError(["benchmark_ids contains an invalid ID"])
    if any(not re.fullmatch(r"FTC-[0-9a-f]{4}", item) for item in community_ids):
        raise CaseValidationError(["community_ids contains an invalid ID"])
    if any(not re.fullmatch(r"FT[BC]-[0-9a-f]{4}", item) for item in retired_ids):
        raise CaseValidationError(["retired_ids contains an invalid ID"])
    return manifest


def _case_collection(case_dir: Path, repo_root: Path) -> str | None:
    resolved = case_dir.resolve()
    for collection in ("core", "community"):
        papers = (repo_root / collection / "papers").resolve()
        if resolved == papers or papers in resolved.parents:
            return collection
    return None


def _all_case_ids(repo_root: Path, current: Path) -> dict[str, list[Path]]:
    found: dict[str, list[Path]] = {}
    for collection in ("core", "community"):
        papers_root = repo_root / collection / "papers"
        if not papers_root.exists():
            continue
        for rubric_path in papers_root.glob("*/*/rubrics.json"):
            if rubric_path.resolve() == current.resolve():
                continue
            try:
                data = json.loads(rubric_path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                continue
            paper_id = data.get("paper_id")
            if isinstance(paper_id, str):
                found.setdefault(paper_id, []).append(rubric_path)
    return found


def validate_case(case_dir: str | Path, repo_root: str | Path | None = None) -> Rubrics:
    """Validate a case and return its parsed rubrics.

    ``repo_root`` defaults to the parent of this module's directory, which is
    the repository root in a standard checkout.
    """

    case_path = Path(case_dir).resolve()
    root = Path(repo_root).resolve() if repo_root else Path(__file__).parents[1]
    errors: list[str] = []

    if not case_path.is_dir():
        raise CaseValidationError([f"case directory does not exist: {case_path}"])

    required = {
        "paper.pdf": case_path / "paper.pdf",
        "rubrics.json": case_path / "rubrics.json",
        "evidence.md": case_path / "evidence.md",
    }
    for name, path in required.items():
        if not path.is_file():
            errors.append(f"missing required file: {name}")
    if errors:
        raise CaseValidationError(errors)

    try:
        raw = json.loads(required["rubrics.json"].read_text(encoding="utf-8"))
        rubrics = Rubrics.model_validate(raw)
    except (OSError, json.JSONDecodeError, ValidationError) as exc:
        raise CaseValidationError([f"rubrics.json is invalid: {exc}"]) from exc

    collection = _case_collection(case_path, root)
    if collection is None:
        errors.append("case must be under core/papers or community/papers")
    else:
        required_prefix = "FTB-" if collection == "core" else "FTC-"
        if not rubrics.paper_id.startswith(required_prefix):
            errors.append(
                f"{collection} case IDs must start with {required_prefix}"
            )

    if case_path.name != rubrics.paper_id:
        errors.append(
            f"case directory {case_path.name!r} must equal paper_id {rubrics.paper_id!r}"
        )

    try:
        evidence = required["evidence.md"].read_text(encoding="utf-8")
    except OSError as exc:
        errors.append(f"cannot read evidence.md: {exc}")
        evidence = ""
    for span in rubrics.spans:
        if span.source_quote not in evidence:
            errors.append(
                f"{span.span_id}: source_quote is not an exact substring of evidence.md"
            )

    try:
        manifest = _load_manifest(root)
    except CaseValidationError as exc:
        errors.extend(exc.errors)
        manifest = {"retired_ids": []}

    if rubrics.paper_id in manifest["retired_ids"]:
        errors.append(f"paper_id {rubrics.paper_id} is retired and cannot be reused")
    if collection == "community" and rubrics.paper_id in manifest["benchmark_ids"]:
        errors.append(f"paper_id {rubrics.paper_id} is already a core benchmark ID")
    if collection == "core" and rubrics.paper_id in manifest["community_ids"]:
        errors.append(f"paper_id {rubrics.paper_id} is already a community ID")

    duplicates = _all_case_ids(root, required["rubrics.json"]).get(
        rubrics.paper_id, []
    )
    if duplicates:
        locations = ", ".join(str(path.relative_to(root)) for path in duplicates)
        errors.append(f"paper_id {rubrics.paper_id} is already used by {locations}")

    if errors:
        raise CaseValidationError(errors)
    return rubrics


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case_dir", type=Path)
    parser.add_argument("--repo-root", type=Path, default=None)
    args = parser.parse_args(argv)
    try:
        rubrics = validate_case(args.case_dir, args.repo_root)
    except CaseValidationError as exc:
        for error in exc.errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print(f"valid: {rubrics.paper_id}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

