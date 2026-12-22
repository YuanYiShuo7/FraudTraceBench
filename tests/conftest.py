from __future__ import annotations

import json
from pathlib import Path

import pytest


@pytest.fixture
def case_repo(tmp_path: Path):
    (tmp_path / "core" / "papers").mkdir(parents=True)
    (tmp_path / "community" / "papers").mkdir(parents=True)
    (tmp_path / "core" / "MANIFEST.yaml").write_text(
        "\n".join(
            [
                "version: 0.1.0",
                "frozen_date: 2026-12-22",
                "benchmark_ids: []",
                "community_ids: []",
                "retired_ids: []",
                "",
            ]
        ),
        encoding="utf-8",
    )

    def create(
        paper_id: str = "FTC-ab12",
        *,
        collection: str = "community",
        quote: str = "The panel contains duplicated image regions.",
        evidence: str | None = None,
        directory_id: str | None = None,
    ) -> Path:
        case_dir = (
            tmp_path
            / collection
            / "papers"
            / "2026"
            / (directory_id or paper_id)
        )
        case_dir.mkdir(parents=True, exist_ok=True)
        (case_dir / "paper.pdf").write_bytes(b"%PDF-1.4\n")
        (case_dir / "evidence.md").write_text(
            evidence if evidence is not None else f"# Evidence\n\n{quote}\n",
            encoding="utf-8",
        )
        (case_dir / "rubrics.json").write_text(
            json.dumps(
                {
                    "paper_id": paper_id,
                    "source": "doi:10.0000/example",
                    "verdict": "confirmed",
                    "spans": [
                        {
                            "span_id": "s1",
                            "granularity": "figure",
                            "location": "Fig. 1A",
                            "evidence_type": "falsification",
                            "rubric": "Duplicated image regions misrepresent the result.",
                            "source_quote": quote,
                        }
                    ],
                },
                indent=2,
            ),
            encoding="utf-8",
        )
        return case_dir

    return tmp_path, create

