import { useRef, useState } from "react";
import { uploadPaper, deletePaper } from "../api.js";

export default function Sidebar({
  papers,
  scopeId,
  onSelectScope,
  onRefresh,
  onOpenPaper,
}) {
  const fileRef = useRef(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  async function handleFiles(files) {
    setError("");
    setBusy(true);
    try {
      for (const f of files) {
        await uploadPaper(f);
        await onRefresh();
      }
    } catch (err) {
      setError(err.message || "Upload failed");
    } finally {
      setBusy(false);
      if (fileRef.current) fileRef.current.value = "";
    }
  }

  async function handleDelete(id) {
    if (!window.confirm("Delete this paper and its index?")) return;
    try {
      await deletePaper(id);
      if (scopeId === id) onSelectScope(null);
      await onRefresh();
    } catch (err) {
      setError(err.message || "Delete failed");
    }
  }

  return (
    <aside className="w-72 shrink-0 h-full border-r border-neutral-300 bg-white/70 flex flex-col">
      <div className="p-4 border-b border-neutral-200">
        <h1 className="text-lg font-semibold">PaperTrail</h1>
        <p className="text-xs text-neutral-500">Grounded answers from your PDFs</p>
      </div>

      <div className="p-3">
        <button
          onClick={() => fileRef.current?.click()}
          disabled={busy}
          className="w-full rounded-md bg-accent text-white text-sm py-2 hover:opacity-90 disabled:opacity-50"
        >
          {busy ? "Uploading & indexing…" : "+ Upload PDF"}
        </button>
        <input
          ref={fileRef}
          type="file"
          accept="application/pdf"
          multiple
          hidden
          onChange={(e) => handleFiles(Array.from(e.target.files || []))}
        />
        {error && <p className="text-xs text-red-600 mt-2">{error}</p>}
      </div>

      <nav className="px-2 pb-2 overflow-auto flex-1">
        <button
          onClick={() => onSelectScope(null)}
          className={`w-full text-left text-sm px-3 py-2 rounded-md mb-1 ${
            scopeId === null
              ? "bg-accent/10 text-accent font-medium"
              : "hover:bg-neutral-100"
          }`}
        >
          Whole library
        </button>

        {papers.length === 0 && (
          <p className="text-xs text-neutral-400 px-3 py-4">
            No papers yet. Upload a PDF to begin.
          </p>
        )}

        {papers.map((p) => (
          <div
            key={p.id}
            className={`group rounded-md mb-1 ${
              scopeId === p.id ? "bg-accent/10" : ""
            }`}
          >
            <button
              onClick={() => onSelectScope(p.id)}
              onDoubleClick={() => onOpenPaper(p)}
              className="w-full text-left px-3 py-2"
            >
              <div className="text-sm truncate" title={p.title}>
                {p.title}
              </div>
              <div className="text-[11px] text-neutral-500 flex items-center gap-2 mt-0.5">
                <StatusDot status={p.status} />
                <span>
                  {p.status === "ready"
                    ? `${p.num_pages} pp · ${p.num_chunks} chunks`
                    : p.status}
                </span>
              </div>
              {p.status === "error" && (
                <div className="text-[11px] text-red-600 mt-1">{p.error}</div>
              )}
            </button>
            <div className="px-3 pb-2 flex gap-3 opacity-0 group-hover:opacity-100 transition-opacity">
              <button
                onClick={() => onOpenPaper(p)}
                className="text-[11px] text-accent hover:underline"
              >
                Open
              </button>
              <button
                onClick={() => handleDelete(p.id)}
                className="text-[11px] text-red-600 hover:underline"
              >
                Delete
              </button>
            </div>
          </div>
        ))}
      </nav>

      <div className="p-3 text-[11px] text-neutral-400 border-t border-neutral-200">
        Click a paper to scope questions to it. Double-click (or Open) to view it.
      </div>
    </aside>
  );
}

function StatusDot({ status }) {
  const color =
    status === "ready"
      ? "bg-green-500"
      : status === "error"
      ? "bg-red-500"
      : "bg-amber-400";
  return <span className={`inline-block w-2 h-2 rounded-full ${color}`} />;
}
