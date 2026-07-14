// Thin wrapper around the PaperTrail backend. All calls go through /api, which
// Vite proxies to the FastAPI server on :8000 during development.

const BASE = "/api";

async function asJson(res) {
  if (!res.ok) {
    let detail = res.statusText;
    try {
      const body = await res.json();
      detail = body.detail || detail;
    } catch {
      /* ignore non-JSON error bodies */
    }
    throw new Error(detail);
  }
  return res.json();
}

export async function listPapers() {
  return asJson(await fetch(`${BASE}/papers`));
}

export async function uploadPaper(file) {
  const form = new FormData();
  form.append("file", file);
  return asJson(await fetch(`${BASE}/papers`, { method: "POST", body: form }));
}

export async function deletePaper(id) {
  return asJson(await fetch(`${BASE}/papers/${id}`, { method: "DELETE" }));
}

export async function ask(question, paperId) {
  return asJson(
    await fetch(`${BASE}/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question, paper_id: paperId || null }),
    })
  );
}

export function pdfUrl(id) {
  return `${BASE}/papers/${id}/file`;
}
