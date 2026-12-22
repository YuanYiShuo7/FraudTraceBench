from __future__ import annotations

from community.build_index import build_index, render_index


def test_index_is_sorted_and_contains_case_metadata(case_repo):
    root, create = case_repo
    create(paper_id="FTC-bbbb")
    create(paper_id="FTC-aaaa")

    rendered = render_index(root)

    assert "[FTC-aaaa](papers/2026/FTC-aaaa)" in rendered
    assert "| confirmed | doi:10.0000/example | 1 |" in rendered
    assert rendered.index("FTC-aaaa") < rendered.index("FTC-bbbb")


def test_build_and_check_index(case_repo):
    root, _ = case_repo
    (root / "community" / "INDEX.md").write_text("stale", encoding="utf-8")

    assert build_index(root, check=True) is False
    assert build_index(root) is True
    assert build_index(root, check=True) is True

