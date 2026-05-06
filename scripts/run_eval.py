"""CLI: run the hand-curated evaluation set against a running backend.

Usage:
    python scripts/run_eval.py
    python scripts/run_eval.py --base-url http://localhost:8000
    python scripts/run_eval.py --questions eval/questions.json --output-dir eval

Requires the backend to be reachable (docker compose up). For each question
we POST /ask, score four metrics, print a summary table, and write
eval/results-<timestamp>.json for trend tracking.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import httpx


def _retrieval_ok(expected: list[str], sources: list[dict[str, Any]]) -> bool | None:
    """None when no retrieval expectation is set; otherwise True/False.

    Any-of semantics: at least one expected substring must appear (case-
    insensitive) in some retrieved source's document_title. The questions
    file lists case variants side by side, so any-of matches that intent.
    """
    if not expected:
        return None
    titles = [(s.get("document_title") or "").lower() for s in sources]
    needles = [e.lower() for e in expected]
    return any(n in t for n in needles for t in titles)


def _score(question: dict[str, Any], response: dict[str, Any]) -> dict[str, Any]:
    sources = response.get("sources", [])
    refused = bool(response.get("refused"))
    citations = response.get("citations", [])

    retrieval = _retrieval_ok(question.get("expected_title_contains", []), sources)

    must_cite = bool(question.get("must_cite"))
    cited_ok: bool | None = bool(citations) if must_cite else None

    must_refuse = bool(question.get("must_refuse"))
    refused_ok: bool | None = (refused if must_refuse else (not refused)) if (
        must_refuse or must_cite
    ) else None
    # When must_refuse is True we want refused=True; when must_cite is True we
    # want refused=False. When neither flag is set we don't score this axis.

    false_positive = must_refuse and not refused

    return {
        "retrieval": retrieval,
        "cited": cited_ok,
        "refused": refused_ok,
        "false_positive": false_positive,
        "top_score": sources[0]["score"] if sources else None,
        "n_sources": len(sources),
        "n_citations": len(citations),
    }


def _fmt(v: bool | None) -> str:
    if v is None:
        return "  -  "
    return " PASS" if v else " FAIL"


def _print_summary(rows: list[dict[str, Any]]) -> None:
    header = f"{'id':<40} {'retr':>5} {'cite':>5} {'refu':>5} {'fp':>4}  top  src"
    print(header)
    print("-" * len(header))
    totals = {"retrieval": [0, 0], "cited": [0, 0], "refused": [0, 0]}
    fp_total = 0
    for row in rows:
        s = row["scores"]
        for k in totals:
            if s[k] is not None:
                totals[k][1] += 1
                if s[k]:
                    totals[k][0] += 1
        if s["false_positive"]:
            fp_total += 1
        top = f"{s['top_score']:.2f}" if s["top_score"] is not None else "  - "
        print(
            f"{row['id']:<40} "
            f"{_fmt(s['retrieval']):>5} "
            f"{_fmt(s['cited']):>5} "
            f"{_fmt(s['refused']):>5} "
            f"{('YES' if s['false_positive'] else '  '):>4}  "
            f"{top}  {s['n_sources']:>2}"
        )
    print("-" * len(header))
    for k, (passed, total) in totals.items():
        if total:
            print(f"{k:<12} {passed}/{total}")
    print(f"{'false_pos':<12} {fp_total}")


def run(base_url: str, questions_path: Path, output_dir: Path) -> int:
    questions = json.loads(questions_path.read_text(encoding="utf-8"))

    rows: list[dict[str, Any]] = []
    timeout = httpx.Timeout(60.0, connect=5.0)
    with httpx.Client(base_url=base_url, timeout=timeout) as client:
        for q in questions:
            qid = q["id"]
            print(f"[ask] {qid}: {q['question']}", flush=True)
            try:
                r = client.post("/ask", json={"question": q["question"]})
                r.raise_for_status()
                response = r.json()
            except httpx.HTTPError as e:
                print(f"  ERROR: {e}", file=sys.stderr)
                rows.append({"id": qid, "question": q, "error": str(e), "scores": {
                    "retrieval": False, "cited": False, "refused": False,
                    "false_positive": False, "top_score": None, "n_sources": 0,
                    "n_citations": 0,
                }})
                continue
            scores = _score(q, response)
            rows.append({
                "id": qid,
                "question": q,
                "answer": response.get("answer"),
                "refused": response.get("refused"),
                "citations": response.get("citations"),
                "sources": [
                    {
                        "document_title": s.get("document_title"),
                        "section": s.get("section"),
                        "score": s.get("score"),
                        "chunk_index": s.get("chunk_index"),
                    }
                    for s in response.get("sources", [])
                ],
                "scores": scores,
            })

    print()
    _print_summary(rows)

    output_dir.mkdir(parents=True, exist_ok=True)
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out_path = output_dir / f"results-{ts}.json"
    out_path.write_text(
        json.dumps({"base_url": base_url, "timestamp": ts, "results": rows}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"\nwrote {out_path}")

    any_fail = any(
        (s := row["scores"])["false_positive"]
        or s["retrieval"] is False
        or s["cited"] is False
        or s["refused"] is False
        for row in rows
    )
    return 1 if any_fail else 0


def main() -> None:
    repo_root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description="Run the RAG eval set against a running backend.")
    parser.add_argument("--base-url", default="http://localhost:8000")
    parser.add_argument("--questions", type=Path, default=repo_root / "eval" / "questions.json")
    parser.add_argument("--output-dir", type=Path, default=repo_root / "eval")
    args = parser.parse_args()
    sys.exit(run(args.base_url, args.questions, args.output_dir))


if __name__ == "__main__":
    main()
