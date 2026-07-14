import { useEffect, useRef, useState } from "react";
import { Document, Page, pdfjs } from "react-pdf";
import "react-pdf/dist/Page/AnnotationLayer.css";
import "react-pdf/dist/Page/TextLayer.css";
import { pdfUrl } from "../api.js";

// The PDF.js worker is loaded from a CDN pinned to the exact bundled version.
// For a fully-offline setup, self-host this file instead (see docs/SETUP.md).
pdfjs.GlobalWorkerOptions.workerSrc = `https://unpkg.com/pdfjs-dist@${pdfjs.version}/build/pdf.worker.min.mjs`;

export default function PdfViewer({ target, onClose }) {
  const [numPages, setNumPages] = useState(null);
  const [page, setPage] = useState(target.page || 1);
  const [dims, setDims] = useState(null); // original page size in PDF points
  const [width, setWidth] = useState(680);
  const wrapRef = useRef(null);

  const fileUrl = pdfUrl(target.paperId);

  // When a new citation is opened, jump to its page.
  useEffect(() => {
    setPage(target.page || 1);
    setDims(null);
  }, [target]);

  // Keep the rendered page width in sync with the panel size.
  useEffect(() => {
    function measure() {
      if (wrapRef.current) setWidth(Math.max(320, wrapRef.current.clientWidth - 32));
    }
    measure();
    window.addEventListener("resize", measure);
    return () => window.removeEventListener("resize", measure);
  }, []);

  const scale = dims ? width / dims.w : 1;
  const showHighlight =
    target.bbox && dims && page === (target.page || 1) && target.bbox.length === 4;

  return (
    <div className="h-full flex flex-col bg-white">
      <header className="px-3 py-2 border-b border-neutral-200 flex items-center gap-2">
        <div className="flex items-center gap-1">
          <button
            onClick={() => setPage((p) => Math.max(1, p - 1))}
            disabled={page <= 1}
            className="px-2 py-1 text-sm rounded hover:bg-neutral-100 disabled:opacity-40"
          >
            ‹
          </button>
          <span className="text-xs text-neutral-600 tabular-nums">
            {page}
            {numPages ? ` / ${numPages}` : ""}
          </span>
          <button
            onClick={() => setPage((p) => (numPages ? Math.min(numPages, p + 1) : p + 1))}
            disabled={numPages ? page >= numPages : false}
            className="px-2 py-1 text-sm rounded hover:bg-neutral-100 disabled:opacity-40"
          >
            ›
          </button>
        </div>
        {target.bbox && page !== target.page && (
          <button
            onClick={() => setPage(target.page)}
            className="text-xs text-accent hover:underline"
          >
            Back to citation (p.{target.page})
          </button>
        )}
        <button
          onClick={onClose}
          className="ml-auto text-sm text-neutral-500 hover:text-ink px-2 py-1 rounded hover:bg-neutral-100"
        >
          Close ✕
        </button>
      </header>

      <div ref={wrapRef} className="flex-1 overflow-auto bg-neutral-200 p-4">
        <div className="relative mx-auto shadow" style={{ width }}>
          <Document
            file={fileUrl}
            onLoadSuccess={({ numPages: n }) => setNumPages(n)}
            loading={<div className="text-sm text-neutral-500 p-4">Loading PDF…</div>}
            error={<div className="text-sm text-red-600 p-4">Could not load PDF.</div>}
          >
            <Page
              pageNumber={page}
              width={width}
              onLoadSuccess={(p) =>
                setDims({ w: p.originalWidth, h: p.originalHeight })
              }
              renderTextLayer
              renderAnnotationLayer={false}
            />
          </Document>

          {showHighlight && (
            <div
              className="absolute pointer-events-none rounded-sm bg-yellow-300/40 border border-yellow-500"
              style={{
                left: target.bbox[0] * scale,
                top: target.bbox[1] * scale,
                width: (target.bbox[2] - target.bbox[0]) * scale,
                height: (target.bbox[3] - target.bbox[1]) * scale,
              }}
            />
          )}
        </div>
      </div>
    </div>
  );
}
