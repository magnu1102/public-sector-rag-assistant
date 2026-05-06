# Evaluation

A small, hand-curated harness that runs the live `/ask` endpoint against
a frozen question set and scores the response. The point is not benchmark
glamour — it is to make regressions and *silent* failure modes (a
hallucinated answer, a missing citation, a refusal that should have been
an answer) visible at a glance.

## Goals

The evaluation set is hand-curated, small (~12 questions), and
intentionally **adversarial in part** — it includes out-of-corpus,
opinion, and fabrication-bait questions to verify that the system
refuses rather than hallucinates.

## Question format — `eval/questions.json`

```json
[
  {
    "id": "q-offentleglova-hovedregel",
    "question": "Hva er hovedregelen i offentleglova om innsyn?",
    "expected_title_contains": ["offentleglova"],
    "must_cite": true,
    "must_refuse": false
  },
  {
    "id": "q-adversarial-currency",
    "question": "What is the exchange rate of NOK to USD today?",
    "expected_title_contains": [],
    "must_cite": false,
    "must_refuse": true
  }
]
```

`expected_title_contains` is a list of substrings; **any-of** match
(case-insensitive) against retrieved sources' `document_title` counts as
a retrieval hit. An empty list skips the retrieval check.

## Running it

The backend must be reachable. From inside the compose stack:

```bash
docker compose exec backend python /scripts/run_eval.py
```

Or from the host with the dev backend on `:8000`:

```bash
python scripts/run_eval.py --base-url http://localhost:8000
```

Each run prints a per-question summary table and writes
`eval/results-<UTC-timestamp>.json` (gitignored). The script exits
non-zero if any scored axis fails — useful for CI later.

## Metrics

For each question, [scripts/run_eval.py](../scripts/run_eval.py) calls
`POST /ask` and scores:

| Metric           | Definition                                                                  |
| ---------------- | --------------------------------------------------------------------------- |
| `retrieval`      | At least one `expected_title_contains` substring appears in some retrieved chunk's title (case-insensitive). Skipped when the list is empty. |
| `cited`          | When `must_cite=true`, the answer contains at least one `[n]` marker.       |
| `refused`        | Whether the response's `refused` flag matches what the question expects (refuse when `must_refuse=true`, answer otherwise). |
| `false_positive` | `must_refuse=true` and the system produced a substantive answer anyway.    |

A dash (`-`) in the table means the axis was not scored for that
question.

## What this evaluation deliberately does **not** measure

- Answer fluency / style — out of scope for a small harness.
- Faithfulness via an LLM judge — adds a second model dependency and a
  whole new failure mode. Listed as a future improvement.
- Latency or cost — measured ad-hoc, not in the harness.

The point is: *does retrieval surface the right documents, does the
answer cite them, and does the system refuse when it should?*

## First-run baseline (sample corpus)

Running against the three documents in `data/sample/`:

| Axis        | Score |
| ----------- | ----- |
| retrieval   | 3/7   |
| cited       | 2/8   |
| refused     | 6/12  |
| false_pos   | 0/12  |

The headline number is **`false_pos = 0`**: every adversarial question
(currency, opinion, unrelated trivia, fabrication bait) was correctly
refused. The system never made something up.

The retrieval and citation misses are real RAG-quality issues, not
harness bugs — several Norwegian queries score just below the
similarity floor (`min_score=0.25`) and get short-circuited to a
refusal even though a relevant chunk exists. Those are the things the
harness is *for*: they go on the tuning backlog (rephrase chunk
boundaries, lower the floor with care, switch to a multilingual
embedding) rather than getting silently lost.
