import Citations from "./Citations.jsx";

export default function MessageBubble({ message, onOpenCitation }) {
  if (message.role === "user") {
    return (
      <div className="flex justify-end">
        <div className="max-w-[80%] bg-accent text-white rounded-2xl rounded-br-sm px-4 py-2 text-sm whitespace-pre-wrap">
          {message.text}
        </div>
      </div>
    );
  }

  const citations = message.citations || [];
  const byMarker = Object.fromEntries(citations.map((c) => [c.marker, c]));
  const answer = message.answer || "";
  const showNotGrounded =
    !message.error && message.grounded === false && answer.trim() !== "";

  return (
    <div className="flex justify-start">
      <div className="max-w-[85%] w-full">
        <div
          className={`rounded-2xl rounded-bl-sm px-4 py-3 text-sm whitespace-pre-wrap ${
            message.error
              ? "bg-red-50 text-red-700 border border-red-200"
              : "bg-white border border-neutral-200"
          }`}
        >
          {renderWithMarkers(answer, byMarker, onOpenCitation)}
          {showNotGrounded && (
            <div className="mt-2 text-[11px] text-amber-600">
              No citation was attached — treat this with caution and verify
              against the sources below.
            </div>
          )}
        </div>
        <Citations
          citations={citations}
          sources={message.sources || []}
          onOpenCitation={onOpenCitation}
        />
      </div>
    </div>
  );
}

// Turn inline [n] markers into clickable superscripts that open the source PDF.
function renderWithMarkers(text, byMarker, onOpenCitation) {
  const parts = text.split(/(\[\d+\])/g);
  return parts.map((part, i) => {
    const match = part.match(/^\[(\d+)\]$/);
    if (match) {
      const n = parseInt(match[1], 10);
      const c = byMarker[n];
      if (c) {
        return (
          <button
            key={i}
            onClick={() => onOpenCitation(c)}
            title={`${c.paper_title}, p.${c.page}`}
            className="align-super text-[10px] text-accent font-semibold hover:underline mx-0.5"
          >
            [{n}]
          </button>
        );
      }
    }
    return <span key={i}>{part}</span>;
  });
}
