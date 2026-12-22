from __future__ import annotations

import json

import pytest

from eval.eval_agent import EvalAgent


def rubrics():
    return {
        "paper_id": "FTB-ab12",
        "source": "doi:10.0000/example",
        "verdict": "confirmed",
        "spans": [
            {
                "span_id": "s1",
                "granularity": "figure",
                "location": "Fig. 1A",
                "evidence_type": "falsification",
                "rubric": "Duplicated regions",
                "source_quote": "Quote one",
            },
            {
                "span_id": "s2",
                "granularity": "table",
                "location": "Table 2",
                "evidence_type": "fabrication",
                "rubric": "Values have no underlying observations",
                "source_quote": "Quote two",
            },
        ],
    }


def agent_spans():
    return [
        {
            "granularity": "figure",
            "location": "Figure 1, panel A",
            "evidence_type": "falsification",
            "rubric": "Duplicated regions",
        },
        {
            "span_id": "custom",
            "granularity": "table",
            "location": "Table 2",
            "evidence_type": "fabrication",
            "rubric": "Questionable values",
        },
        {
            "granularity": "paragraph",
            "location": "Discussion, paragraph 1",
            "evidence_type": "other",
            "rubric": "Unmatched claim",
        },
    ]


def test_eval_output_contract_and_fractional_metrics(tmp_path):
    def judge(rubric, available):
        if rubric.span_id == "s1":
            return {
                "score": 1.0,
                "matched_agent_span_id": "a1",
                "rationale": "location, type, and evidence match",
            }
        return {
            "score": 0.5,
            "matched_agent_span_id": "custom",
            "rationale": "location and type match but evidence is incomplete",
        }

    output_path = tmp_path / "eval_output.json"
    result = EvalAgent(judge=judge).evaluate(
        rubrics(), agent_spans(), output_path=output_path
    )
    serialized = json.loads(output_path.read_text(encoding="utf-8"))

    assert result.paper_id == "FTB-ab12"
    assert [span.span_id for span in result.agent_spans] == ["a1", "custom", "a3"]
    assert {score.span_id for score in result.scores} == {"s1", "s2"}
    assert result.metrics.loc_precision == 0.5
    assert result.metrics.loc_recall == 0.75
    assert result.metrics.loc_f1 == 0.6
    assert serialized == result.model_dump(mode="json")


def test_agent_span_can_only_match_once():
    def judge(_rubric, available):
        return {
            "score": 1.0,
            "matched_agent_span_id": available[0].span_id,
            "rationale": "match",
        }

    result = EvalAgent(judge=judge).evaluate(rubrics(), agent_spans()[:1])

    assert result.scores[0].score == 1.0
    assert result.scores[1].score == 0.0
    assert result.scores[1].matched_agent_span_id is None


def test_judge_cannot_reference_unknown_agent_span():
    def bad_judge(_rubric, _available):
        return {
            "score": 1.0,
            "matched_agent_span_id": "missing",
            "rationale": "invalid",
        }

    with pytest.raises(ValueError, match="unavailable"):
        EvalAgent(judge=bad_judge).evaluate(rubrics(), agent_spans())

