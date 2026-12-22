# Evaluation

`EvalAgent` compares the agent's localized spans with every human span in `rubrics.json`. A candidate agent span can match at most one rubric span.

## Rubric scores

- `1.0`: the location, evidence type, and rationale identify the same documented issue.
- `0.5`: the location and evidence type identify the issue, but the rationale or supporting quotation is incomplete or partly incorrect.
- `0.0`: no agent span identifies the documented issue.

Locations do not need identical strings. The judge may accept equivalent labels and overlapping locations that clearly refer to the same paper content. Granularity should align, although a more precise span nested within the annotated location is acceptable. A broad span that covers unrelated content should not receive full credit.

The evaluator assigns each agent span to at most one rubric item. Agent spans without IDs receive stable IDs (`a1`, `a2`, and so on) in input order.

## Metrics

Let `credit` be the sum of rubric scores:

```text
loc_precision = credit / number of agent spans
loc_recall    = credit / number of rubric spans
loc_f1        = harmonic mean of precision and recall
```

An empty denominator produces `0.0`. Metrics are rounded to four decimal places. Fractional rubric credit therefore affects both precision and recall. Unmatched agent spans reduce precision, while unmatched rubric spans reduce recall.

## Prompt principles

The judge sees one rubric item at a time, all still-available agent spans, and the explicit scoring rules. It must return structured output, cite the matched agent ID, and explain its decision. The full result preserves the paper ID and rubric span IDs, making every aggregate score auditable.
