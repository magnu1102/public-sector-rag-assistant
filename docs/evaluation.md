# Evaluation

> **Status:** placeholder. The harness is wired up in Phase 5; this file
> is filled in then. The shape below is the design target.

## Goals

The evaluation set is hand-curated, small (~10–15 questions), and
intentionally **adversarial in part** — it includes out-of-corpus and
ambiguous questions to verify that the system refuses rather than
hallucinates.

## Question format — `eval/questions.json`

```json
[
  {
    "id": "q1",
    "question": "What did the Ministry announce about X?",
    "expected_doc_ids": ["doc-slug-or-uuid"],
    "must_cite": true,
    "must_refuse": false
  },
  {
    "id": "q-adversarial-1",
    "question": "What is the exchange rate of NOK to USD today?",
    "expected_doc_ids": [],
    "must_cite": false,
    "must_refuse": true
  }
]
```

## Metrics

For each question, `scripts/run_eval.py` calls `POST /ask` and scores:

| Metric            | Definition                                                                  |
| ----------------- | --------------------------------------------------------------------------- |
| `retrieval@k`     | Did *every* `expected_doc_ids` appear among the retrieved chunks' docs?     |
| `cited`           | When `must_cite=true`, does the answer contain at least one `[n]` marker?   |
| `refused`         | When `must_refuse=true`, does the answer match the canonical refusal text?  |
| `false_positive`  | When `must_refuse=true`, did the system produce a substantive answer anyway?|

The harness prints a summary table and writes
`eval/results-<timestamp>.json` for trend tracking.

## What this evaluation deliberately does **not** measure

- Answer fluency / style — out of scope for a small harness.
- Faithfulness via an LLM judge — adds a second model dependency and a
  whole new failure mode. Listed as a future improvement.
- Latency or cost — measured ad-hoc, not in the harness.

The point is: *does retrieval surface the right documents, does the
answer cite them, and does the system refuse when it should?*
