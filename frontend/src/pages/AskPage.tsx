import { Fragment, useState } from "react";
import { useMutation } from "@tanstack/react-query";

import { api } from "../api/client";
import type { AskResponse } from "../api/types";
import CitationLink from "../components/CitationLink";
import RetrievalDebug from "../components/RetrievalDebug";
import SourceCard from "../components/SourceCard";

const CITATION_RE = /\[(\d+)\]/g;

/**
 * Render an answer string, replacing every `[n]` marker with a CitationLink
 * that scrolls to the matching source card. Plain text segments are kept
 * verbatim, including newlines (the wrapping <p> uses whitespace-pre-wrap).
 */
function renderAnswer(answer: string, validRange: number) {
  const parts: Array<string | { n: number }> = [];
  let lastIndex = 0;
  for (const m of answer.matchAll(CITATION_RE)) {
    // RegExp matches always have group 0; group 1 is our (\d+).
    const full = m[0]!;
    const digits = m[1] ?? "";
    const start = m.index ?? 0;
    if (start > lastIndex) parts.push(answer.slice(lastIndex, start));
    const n = Number(digits);
    if (n >= 1 && n <= validRange) {
      parts.push({ n });
    } else {
      parts.push(full); // keep out-of-range markers as plain text
    }
    lastIndex = start + full.length;
  }
  if (lastIndex < answer.length) parts.push(answer.slice(lastIndex));

  return parts.map((part, i) =>
    typeof part === "string" ? (
      <Fragment key={i}>{part}</Fragment>
    ) : (
      <CitationLink key={i} n={part.n} />
    )
  );
}

export default function AskPage() {
  const [question, setQuestion] = useState("");
  const mutation = useMutation<AskResponse, Error, string>({
    mutationFn: (q: string) => api.ask({ question: q }),
  });

  const onSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const trimmed = question.trim();
    if (!trimmed) return;
    mutation.mutate(trimmed);
  };

  const result = mutation.data;

  return (
    <div className="space-y-6">
      <form onSubmit={onSubmit} className="space-y-3">
        <label className="block text-sm font-medium text-slate-700" htmlFor="q">
          Ask a question about the indexed documents
        </label>
        <div className="flex gap-2">
          <input
            id="q"
            type="text"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="e.g. Hva er foreldrepenger?"
            className="flex-1 rounded-md border border-slate-300 bg-white px-3 py-2 text-sm shadow-sm focus:border-sky-500 focus:outline-none focus:ring-1 focus:ring-sky-500"
            disabled={mutation.isPending}
          />
          <button
            type="submit"
            disabled={mutation.isPending || !question.trim()}
            className="rounded-md bg-slate-900 px-4 py-2 text-sm font-medium text-white shadow-sm hover:bg-slate-800 disabled:cursor-not-allowed disabled:opacity-50"
          >
            {mutation.isPending ? "Asking…" : "Ask"}
          </button>
        </div>
        <p className="text-xs text-slate-500">
          Answers come only from retrieved excerpts. The system will say so
          when it doesn&rsquo;t have enough source support.
        </p>
      </form>

      {mutation.isError && (
        <div className="rounded-md border border-red-200 bg-red-50 p-4 text-sm text-red-800">
          <strong className="font-semibold">Request failed.</strong>{" "}
          {mutation.error.message}
        </div>
      )}

      {result && (
        <section className="space-y-4">
          <div
            className={`rounded-lg border p-5 shadow-sm ${
              result.refused
                ? "border-amber-200 bg-amber-50"
                : "border-slate-200 bg-white"
            }`}
          >
            <h2 className="mb-2 text-xs font-semibold uppercase tracking-wide text-slate-500">
              {result.refused ? "No source support" : "Answer"}
            </h2>
            <p className="whitespace-pre-wrap text-sm leading-relaxed text-slate-900">
              {renderAnswer(result.answer, result.sources.length)}
            </p>
          </div>

          {result.sources.length > 0 && (
            <RetrievalDebug
              chunks={result.sources}
              citations={result.citations}
            />
          )}

          {result.sources.length > 0 && (
            <div className="space-y-3">
              <h2 className="text-xs font-semibold uppercase tracking-wide text-slate-500">
                Retrieved sources
              </h2>
              {result.sources.map((chunk, i) => (
                <SourceCard
                  key={chunk.chunk_id}
                  n={i + 1}
                  chunk={chunk}
                  cited={result.citations.includes(i + 1)}
                />
              ))}
            </div>
          )}
        </section>
      )}
    </div>
  );
}
