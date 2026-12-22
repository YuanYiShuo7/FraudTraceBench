# Sandbox

Use this directory to run experiments and evaluation. Nothing under `sandbox/` is part of the benchmark.

## Directory layout

Each experimental run gets its own `paper_id` directory:

```
sandbox/
└── <paper_id>/
    ├── paper.pdf            # input paper under inspection
    ├── fraud_trace.json     # agent output
    ├── eval_result.json     # EvalAgent output
    └── work/                # scratch: scripts, extracted text/figures, results
        ├── extracted/
        ├── scripts/
        └── results/
```

## Rules

- `<paper_id>` follows the same ID format as the benchmark (`FTB-<4-hex-hash>` or `FTC-<4-hex-hash>`), or a free-form label prefixed `sandbox-` when the paper is not yet assigned an ID (e.g. `sandbox-draft-01`).
- One paper per directory. Do not mix papers or reuse a directory for a different paper.
- `paper.pdf` is the only required file. Everything else is optional and depends on how far the experiment has progressed.
- `work/` is scratch space: extracted text, figure images, scripts, logs, numeric results. Safe to delete and regenerate.
- **`rubrics.json` and `evidence.md` are visible only at evaluation time and are not part of the experiment workspace; do not place them here.**