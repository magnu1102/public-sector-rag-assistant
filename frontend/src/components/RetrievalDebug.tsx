import { useState } from "react";
import type { RetrievedChunk } from "../api/types";

interface Props {
  chunks: RetrievedChunk[];
  citations: number[];
}

/**
 * Collapsible "why this answer?" panel — shows raw retrieval scores and
 * which chunks the LLM actually cited. Differentiator vs. a generic chat UI.
 */
export default function RetrievalDebug({ chunks, citations }: Props) {
  const [open, setOpen] = useState(false);
  const cited = new Set(citations);

  return (
    <details
      open={open}
      onToggle={(e) => setOpen((e.target as HTMLDetailsElement).open)}
      className="rounded-lg border border-slate-200 bg-white"
    >
      <summary className="cursor-pointer select-none px-4 py-2 text-sm font-medium text-slate-700">
        Why this answer? — {chunks.length} chunk{chunks.length === 1 ? "" : "s"} retrieved
        {", "}
        {cited.size} cited
      </summary>
      <div className="border-t border-slate-200 p-4">
        <table className="w-full text-left text-sm">
          <thead className="text-xs uppercase tracking-wide text-slate-500">
            <tr>
              <th className="pb-2">#</th>
              <th className="pb-2">Score</th>
              <th className="pb-2">Cited</th>
              <th className="pb-2">Document</th>
              <th className="pb-2">Section</th>
            </tr>
          </thead>
          <tbody>
            {chunks.map((c, i) => {
              const n = i + 1;
              return (
                <tr key={c.chunk_id} className="border-t border-slate-100">
                  <td className="py-1.5 font-mono">{n}</td>
                  <td className="py-1.5 font-mono">{c.score.toFixed(3)}</td>
                  <td className="py-1.5">{cited.has(n) ? "yes" : "—"}</td>
                  <td className="py-1.5">{c.document_title}</td>
                  <td className="py-1.5 text-slate-500">{c.section ?? "—"}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </details>
  );
}
