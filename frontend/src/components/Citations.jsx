import { useState } from "react";

export default function Citations({ citations, sources, onOpenCitation }) {
  const [showAll, setShowAll] = useState(false);
  const hasCitations = citations && citations.length > 0;
  const hasSources = sources && sources.length > 0;
  if (!hasCitations && !hasSources) return null;

  return (
    <div className="mt-2">
      {hasCitations && (
        <div className="space-y-1">
          <div className="text-[11px] uppercase tracking-wide text-neutral-400">
            Citations
          </div>
          {citations.map((c) => (
            <CitationCard key={c.marker} c={c} onOpen={onOpenCitation} />
          ))}
        </div>
      )}

      {hasSources && (
        <div className="mt-2">
          <button
            onClick={() => setShowAll((s) => !s)}
            className="text-[11px] text-neutral-500 hover:underline"
          >
            {showAll ? "Hide" : "Show"} all {sources.length} retrieved passages
          </button>
          {showAll && (
            <div className="mt-1 space-y-1">
              {sources.map((c) => (
                <CitationCard key={`s-${c.marker}`} c={c} onOpen={onOpenCitation} dim />
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}

function CitationCard({ c, onOpen, dim }) {
  return (
    <button
      onClick={() => onOpen(c)}
      className={`block w-full text-left rounded-md border px-3 py-2 hover:border-accent transition-colors ${
        dim ? "border-neutral-200 bg-neutral-50" : "border-neutral-200 bg-white"
      }`}
    >
      <div className="flex items-center gap-2 text-[11px] text-neutral-500">
        <span className="font-semibold text-accent">[{c.marker}]</span>
        <span className="truncate">{c.paper_title}</span>
        <span className="ml-auto shrink-0">p.{c.page}</span>
      </div>
      <div className="text-xs text-neutral-600 mt-1 line-clamp-2">{c.snippet}</div>
    </button>
  );
}
