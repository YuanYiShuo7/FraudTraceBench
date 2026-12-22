# Annotation guide

FraudTraceBench records documented fraud claims at the smallest location that the evidence supports. An annotation is an evaluation target, so it must be specific enough for another reviewer to decide whether an agent found the same issue.

## Verdict

Use `confirmed` only when an authoritative investigation, court finding, institutional finding, or similarly conclusive source establishes the fraud. A retraction alone does not necessarily establish fraud; read its stated basis.

Use `suspected` when credible, traceable evidence raises a fraud concern but no conclusive finding is available. State the uncertainty plainly in `evidence.md` and do not turn an error, weak method, or unexplained anomaly into an allegation.

## Granularity

- `paragraph`: a prose passage, claim, or block of text. Identify the section, page, and opening words where practical.
- `figure`: a whole figure or panel. Prefer a panel label when the evidence is panel-specific.
- `table`: a whole table or a named part of one.
- `data_point`: an individual value, observation, image element, or record. Give coordinates, labels, rows, columns, or another precise locator.

Choose the narrowest level supported by the evidence. Split distinct issues into separate spans. Do not split multiple descriptions of the same underlying manipulation merely to increase the span count.

## Evidence type

- `fabrication`: data or results were made up without the represented underlying observation or experiment.
- `falsification`: research materials, processes, images, or data were manipulated or selectively altered so the record is misrepresented.
- `plagiarism`: words, ideas, or material were used without appropriate attribution.
- `other`: documented research fraud that does not fit the other categories. Explain the category choice.

## Rubric fields

`location` identifies the paper content, using the labels printed in the PDF where possible. `rubric` states the observable reason that an agent must identify for credit. Avoid relying on hidden reviewer knowledge.

`source_quote` must be copied exactly into `evidence.md` from a traceable source. Preserve wording and punctuation. Place the source URL, DOI, report title, or other locator beside the quotation in `evidence.md`. Keep quotations no longer than needed to substantiate the annotation.

Each span has a unique ID within its paper: `s1`, `s2`, and so on. The case-level `source` records the paper identity, while `evidence.md` records the sources supporting the verdict and individual spans.

