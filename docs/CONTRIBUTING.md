# Contributing cases

Community cases enter through pull requests. Every case must be independently reviewable from its paper, rubric, and evidence record.

## Prepare the ID

Use `FTC-<4-hex-hash>`, where the suffix is the first four lowercase hexadecimal characters of SHA-256 over the paper DOI. Use the paper title when no DOI exists. Keep the input stable and omit resolver URL prefixes from a DOI. For example:

```python
import hashlib

source_key = "10.xxxx/example"
print("FTC-" + hashlib.sha256(source_key.encode()).hexdigest()[:4])
```

IDs must be globally unique across `core/` and `community/`. Retired IDs are never reused. `FTC-PENDING` may be used as a local working directory, but it will not pass validation or be accepted in a pull request.

## Create the case

1. Copy `community/templates/case_template` to `community/papers/<year>/<paper_id>/`.
2. Add the publication as `paper.pdf` and confirm redistribution is allowed.
3. Complete `rubrics.json` according to the annotation guide.
4. Record traceable evidence in `evidence.md`. Every `source_quote` must appear there verbatim.
5. Remove all template text.

The `source` value can record a DOI, arXiv ID, venue, title, or URL. Source values are informative and need not be unique.

## Validate the pull request

Run:

```bash
python -m community.validate_case community/papers/<year>/<paper_id>
python -m community.build_index
```

Commit the regenerated `community/INDEX.md`. Continuous integration validates all cases and checks that the index is current.

Validation requires:

- valid `rubrics.json` fields and enum values;
- unique sequential-style span IDs such as `s1` and `s2`;
- an exact directory and `paper_id` match;
- the `FTC-` prefix for community cases;
- global ID uniqueness and no retired ID reuse;
- `paper.pdf`, `rubrics.json`, and `evidence.md`;
- every `source_quote` as an exact substring of `evidence.md`.

Reviewers may request stronger sourcing, narrower spans, or a different verdict. A passing validator establishes structural validity; it does not establish that an allegation is true.

