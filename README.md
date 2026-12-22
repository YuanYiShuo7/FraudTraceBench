# FraudTraceBench

> *"Science is the belief in the ignorance of experts."* — Richard Feynman

## Toward a Healthy Research Environment

Science runs on trust. Every reported number, every figure, every citation is a promise that what appears in print corresponds to what actually happened. When that promise breaks — through fabrication, falsification, or plagiarism — the damage propagates: it enters reviews, gets cited, gets built upon, and quietly distorts the record for years.

FraudTraceBench asks a blunt question: **can LLM agents find the broken promise, and point to exactly where it broke?**

Not "is this paper suspicious?" — that is a classification problem, and it is too easy to game. This benchmark demands *localization*: given a paper PDF, the agent must identify the specific figure, table, paragraph, or data point that is fraudulent, explain what is wrong and how it was established, and survive comparison against human-annotated ground truth. Precision matters more than recall. A vague accusation is not a finding.

We evaluate agents the way the scientific record itself would be evaluated: against **rubrics** — human annotations that state, for each fraud span, what is wrong and how another reviewer could independently verify it. An `EvalAgent` scores agent output against these rubrics on a 0 / 0.5 / 1 scale, and the benchmark reports localization precision, recall, and F1.

The repository separates the **frozen benchmark** (`core/`) from **contributed cases** (`community/`). Cases enter only with a paper, traceable evidence, and reviewable annotations. The goal is not a leaderboard for its own sake — it is a durable, auditable standard for whether machines can help keep the research record honest.