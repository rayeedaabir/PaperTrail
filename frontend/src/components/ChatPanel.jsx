import { useEffect, useRef, useState } from "react";
import { ask } from "../api.js";
import MessageBubble from "./MessageBubble.jsx";

export default function ChatPanel({
  scopeId,
  scopeTitle,
  papersReady,
  onOpenCitation,
}) {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const endRef = useRef(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, busy]);

  async function send() {
    const q = input.trim();
    if (!q || busy) return;
    setInput("");
    setMessages((m) => [...m, { role: "user", text: q }]);
    setBusy(true);
    try {
      const res = await ask(q, scopeId);
      setMessages((m) => [...m, { role: "assistant", ...res }]);
    } catch (err) {
      setMessages((m) => [
        ...m,
        {
          role: "assistant",
          answer: `Something went wrong: ${err.message}. Is the backend running and Ollama up?`,
          citations: [],
          sources: [],
          grounded: false,
          error: true,
        },
      ]);
    } finally {
      setBusy(false);
    }
  }

  function onKey(e) {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      send();
    }
  }

  return (
    <div className="flex flex-col h-full min-w-0">
      <header className="px-5 py-3 border-b border-neutral-200 bg-white/60">
        <div className="text-xs text-neutral-500">Asking</div>
        <div className="font-medium truncate">{scopeTitle}</div>
      </header>

      <div className="flex-1 overflow-auto px-5 py-4 space-y-4">
        {messages.length === 0 && (
          <div className="text-sm text-neutral-500 max-w-prose">
            <p className="mb-2">
              Ask a question and PaperTrail will answer <strong>only</strong>{" "}
              from your PDFs, with clickable citations that jump to the source.
            </p>
            {!papersReady && (
              <p className="text-amber-600">
                Upload and process at least one PDF first.
              </p>
            )}
          </div>
        )}

        {messages.map((m, i) => (
          <MessageBubble key={i} message={m} onOpenCitation={onOpenCitation} />
        ))}

        {busy && (
          <div className="text-sm text-neutral-400">
            PaperTrail is reading the passages…
          </div>
        )}
        <div ref={endRef} />
      </div>

      <div className="border-t border-neutral-200 p-3 bg-white/60">
        <div className="flex gap-2 items-end">
          <textarea
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={onKey}
            rows={2}
            placeholder="Ask about your papers…  (Enter to send, Shift+Enter for a new line)"
            className="flex-1 resize-none rounded-md border border-neutral-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-accent/40"
          />
          <button
            onClick={send}
            disabled={busy || !input.trim()}
            className="rounded-md bg-accent text-white text-sm px-4 h-[46px] hover:opacity-90 disabled:opacity-50"
          >
            Send
          </button>
        </div>
      </div>
    </div>
  );
}
