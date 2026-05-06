import { useQuery } from "@tanstack/react-query";

import { api } from "../api/client";
import type { DocumentOut } from "../api/types";

export default function DocumentsPage() {
  const { data, isLoading, isError, error } = useQuery<DocumentOut[]>({
    queryKey: ["documents"],
    queryFn: api.listDocuments,
  });

  if (isLoading) {
    return <p className="text-sm text-slate-500">Loading documents…</p>;
  }

  if (isError) {
    return (
      <div className="rounded-md border border-red-200 bg-red-50 p-4 text-sm text-red-800">
        <strong className="font-semibold">Failed to load documents.</strong>{" "}
        {error instanceof Error ? error.message : String(error)}
      </div>
    );
  }

  if (!data || data.length === 0) {
    return (
      <div className="rounded-md border border-slate-200 bg-white p-6 text-sm text-slate-600">
        <p className="font-medium">No documents indexed yet.</p>
        <p className="mt-1 text-xs text-slate-500">
          Run{" "}
          <code className="rounded bg-slate-100 px-1.5 py-0.5 font-mono text-[11px]">
            docker compose exec backend python /scripts/ingest.py /data/sample
          </code>{" "}
          to seed the corpus.
        </p>
      </div>
    );
  }

  return (
    <div className="overflow-hidden rounded-lg border border-slate-200 bg-white shadow-sm">
      <table className="w-full text-left text-sm">
        <thead className="bg-slate-50 text-xs uppercase tracking-wide text-slate-500">
          <tr>
            <th className="px-4 py-2.5">Title</th>
            <th className="px-4 py-2.5">Organization</th>
            <th className="px-4 py-2.5">Type</th>
            <th className="px-4 py-2.5">Lang</th>
            <th className="px-4 py-2.5 text-right">Chunks</th>
            <th className="px-4 py-2.5">Source</th>
          </tr>
        </thead>
        <tbody>
          {data.map((d) => (
            <tr key={d.id} className="border-t border-slate-100">
              <td className="px-4 py-2.5 font-medium text-slate-900">
                {d.title}
              </td>
              <td className="px-4 py-2.5 text-slate-600">
                {d.organization ?? "—"}
              </td>
              <td className="px-4 py-2.5 text-slate-600">
                {d.doc_type ?? "—"}
              </td>
              <td className="px-4 py-2.5 text-slate-600">
                {d.language ?? "—"}
              </td>
              <td className="px-4 py-2.5 text-right font-mono text-slate-700">
                {d.chunk_count}
              </td>
              <td className="px-4 py-2.5">
                {d.source_url ? (
                  <a
                    href={d.source_url}
                    target="_blank"
                    rel="noreferrer"
                    className="text-sky-700 hover:underline"
                  >
                    open ↗
                  </a>
                ) : (
                  <span className="text-slate-400">—</span>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
