import { useCallback, useEffect, useState } from "react";
import Sidebar from "./components/Sidebar.jsx";
import ChatPanel from "./components/ChatPanel.jsx";
import PdfViewer from "./components/PdfViewer.jsx";
import { listPapers } from "./api.js";

export default function App() {
  const [papers, setPapers] = useState([]);
  const [scopeId, setScopeId] = useState(null); // null = whole library
  const [viewer, setViewer] = useState(null); // { paperId, page, bbox }

  const refresh = useCallback(async () => {
    try {
      setPapers(await listPapers());
    } catch (err) {
      console.error("Could not load papers:", err);
    }
  }, []);

  useEffect(() => {
    refresh();
  }, [refresh]);

  const openCitation = useCallback((c) => {
    setViewer({ paperId: c.paper_id, page: c.page, bbox: c.bbox || null });
  }, []);

  const openPaper = useCallback((p) => {
    setViewer({ paperId: p.id, page: 1, bbox: null });
  }, []);

  const scopeTitle =
    scopeId === null
      ? "Whole library"
      : papers.find((p) => p.id === scopeId)?.title || "Selected paper";

  const papersReady = papers.some((p) => p.status === "ready");

  return (
    <div className="h-full flex text-ink bg-paper">
      <Sidebar
        papers={papers}
        scopeId={scopeId}
        onSelectScope={setScopeId}
        onRefresh={refresh}
        onOpenPaper={openPaper}
      />

      <main className="flex-1 flex min-w-0">
        <div
          className={
            viewer
              ? "w-1/2 border-r border-neutral-300 flex flex-col min-w-0"
              : "flex-1 flex flex-col min-w-0"
          }
        >
          <ChatPanel
            scopeId={scopeId}
            scopeTitle={scopeTitle}
            papersReady={papersReady}
            onOpenCitation={openCitation}
          />
        </div>

        {viewer && (
          <div className="w-1/2 flex flex-col min-w-0">
            <PdfViewer target={viewer} onClose={() => setViewer(null)} />
          </div>
        )}
      </main>
    </div>
  );
}
