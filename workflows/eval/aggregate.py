"""Aggregate FraudTraceBench eval results across all paper directories."""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def aggregate_case(case_dir: Path) -> dict:
    rubrics = load_json(case_dir / "rubrics.json")
    trace = load_json(case_dir / "fraud_trace.json")
    result = load_json(case_dir / "eval_result.json")

    rubric_ids = [s["span_id"] for s in rubrics["spans"]]
    score_ids = [s["span_id"] for s in result["scores"]]
    if rubric_ids != score_ids:
        raise ValueError(
            f"{case_dir}: eval_result scores must match rubric span_ids in order: "
            f"{rubric_ids} != {score_ids}"
        )

    agent_count = len(trace["spans"])
    rubric_count = len(rubrics["spans"])
    total_credit = sum(float(s["score"]) for s in result["scores"])

    precision = total_credit / agent_count if agent_count else 0.0
    recall = total_credit / rubric_count if rubric_count else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0

    return {
        "paper_id": rubrics["paper_id"],
        "agent_spans": agent_count,
        "rubric_spans": rubric_count,
        "total_credit": round(total_credit, 4),
        "loc_precision": round(precision, 4),
        "loc_recall": round(recall, 4),
        "loc_f1": round(f1, 4),
    }


def discover_case_dirs(root: Path) -> list[Path]:
    """Find every directory under root containing rubrics.json."""
    return sorted(p.parent for p in root.rglob("rubrics.json"))


def aggregate_all(root: Path) -> dict:
    case_dirs = discover_case_dirs(root)
    rows = []
    missing = []
    for d in case_dirs:
        if not (d / "fraud_trace.json").exists() or not (d / "eval_result.json").exists():
            missing.append(str(d))
            continue
        rows.append(aggregate_case(d))

    n = len(rows)
    mean = {
        "loc_precision": round(sum(r["loc_precision"] for r in rows) / n, 4) if n else 0.0,
        "loc_recall": round(sum(r["loc_recall"] for r in rows) / n, 4) if n else 0.0,
        "loc_f1": round(sum(r["loc_f1"] for r in rows) / n, 4) if n else 0.0,
    }
    # micro-average: credit-weighted across all papers
    total_credit = sum(r["total_credit"] for r in rows)
    total_agent = sum(r["agent_spans"] for r in rows)
    total_rubric = sum(r["rubric_spans"] for r in rows)
    micro_p = total_credit / total_agent if total_agent else 0.0
    micro_r = total_credit / total_rubric if total_rubric else 0.0
    micro_f1 = 2 * micro_p * micro_r / (micro_p + micro_r) if micro_p + micro_r else 0.0

    return {
        "n_cases": n,
        "missing_artifacts": missing,
        "cases": rows,
        "mean": mean,
        "micro": {
            "total_credit": round(total_credit, 4),
            "agent_spans": total_agent,
            "rubric_spans": total_rubric,
            "loc_precision": round(micro_p, 4),
            "loc_recall": round(micro_r, 4),
            "loc_f1": round(micro_f1, 4),
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Aggregate FraudTraceBench results across all papers.")
    parser.add_argument("root", type=Path, help="directory to scan recursively for rubrics.json")
    parser.add_argument("-o", "--output", type=Path, default=None, help="optional JSON file for the summary")
    args = parser.parse_args()

    summary = aggregate_all(args.root)
    text = json.dumps(summary, indent=2, ensure_ascii=False)
    print(text)
    if args.output is not None:
        args.output.write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()