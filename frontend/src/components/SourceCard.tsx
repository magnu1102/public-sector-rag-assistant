import type { RetrievedChunk } from "../api/types";

interface Props {
  n: number;
  chunk: RetrievedChunk;
  cited: boolean;
}

export default function SourceCard({ n, chunk, cited }: Props) {
  return (
    <article
      id={`source-${n}`}
      className={`rounded-lg border bg-white p-4 shadow-sm transition-colors ${
        cited ? "border-sky-300" : "border-slate-200"
      }`}
    >
      <header className="mb-2 flex items-start justify-between gap-3">
        <div className="min-w-0">
          <div className="flex items-center gap-2">
            <span className="inline-flex h-6 min-w-6 items-center justify-center rounded bg-slate-900 px-1.5 text-xs font-semibold text-white">
              {n}
            </span>
            <h3 className="truncate text-sm font-semibold text-slate-900">
              {chunk.document_title}
            </h3>
            {cited && (
              <span className="rounded bg-sky-100 px-1.5 py-0.5 text-[10px] font-medium uppercase tracking-wide text-sky-800">
                cited
              </span>
            )}
          </div>
          <p className="mt-0.5 text-xs text-slate-500">
            {chunk.organization ?? "unknown source"}
            {chunk.section ? ` · ${chunk.section}` : null}
            {chunk.page ? ` · page ${chunk.page}` : null}
          </p>
        </div>
        <div className="shrink-0 text-right text-xs text-slate-500">
          <div>
            score{" "}
            <span className="font-mono font-semibold text-slate-700">
              {chunk.score.toFixed(3)}
            </span>
          </div>
          {chunk.source_url && (
            <a
              href={chunk.source_url}
              target="_blank"
              rel="noreferrer"
              className="text-sky-700 hover:underline"
            >
              source ↗
            </a>
          )}
        </div>
      </header>
      <p className="whitespace-pre-wrap text-sm text-slate-700">
        {chunk.content}
      </p>
    </article>
  );
}
