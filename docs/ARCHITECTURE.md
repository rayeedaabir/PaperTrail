# PaperTrail — Architecture & Design Decisions

This document explains *why* PaperTrail is built the way it is. It is written so a hiring manager (or future-you) can understand the engineering judgment behind the code, not just the code itself.

---

## 1. The pivot: from cloud multi-user app to local-first tool

The first draft of PaperTrail (the original `README.md`) described a **multi-user, cloud-hosted web app**: Flask + Claude API + Render deployment + user accounts + PostgreSQL. That is a perfectly good design — for a public SaaS product.

But the real requirements changed the picture:

- **Privacy is the point.** The papers include your own unpublished research. Sending them to a cloud API is exactly what we want to avoid.
- **You already run models locally.** `llama3:8b` and `nomic-embed-text` are installed under Ollama on your machine.
- **It's a single-user tool** that you (and later your JARVIS project) drive.

So the architecture was re-centered on **local-first, single-user, offline-capable**. Concretely, this removed three whole subsystems from the original plan — **authentication, multi-tenancy, and cloud deployment** — which is a net simplification, not a loss. Everything that made the original plan "impressive" (a real backend, a vector database, a proper RAG pipeline, a polished frontend) is still here; the parts that were pure overhead for a personal tool are gone.

> If PaperTrail is ever turned into a hosted product, auth and Postgres come back. The data model already leaves room for it (see §6).

---

## 2. Stack decisions

| Decision | Chosen | Over | Why |
|----------|--------|------|-----|
| Backend framework | **FastAPI** | Flask (original plan) | Async-native (matters for streaming LLM output in v0.2), automatic OpenAPI docs at `/docs` — which is *exactly* the machine-readable interface your JARVIS project can consume — and it is the de-facto standard for Python ML services, so it reads well on a portfolio. |
| PDF parsing | **PyMuPDF (`fitz`)** | pdfplumber (original plan) | PyMuPDF returns the **bounding box of every word**. Those coordinates are what make "click a citation → highlight the exact passage" possible. pdfplumber can do coordinates too but PyMuPDF is faster and cleaner for this. |
| Embeddings | **Ollama `nomic-embed-text`** | sentence-transformers (original plan) | One inference engine (Ollama) for *both* embeddings and generation means one thing to install and manage. `nomic-embed-text` is a strong 768-dim retrieval model that fits easily alongside `llama3` on 8 GB of VRAM. |
| Vector store | **ChromaDB** | pgvector / Pinecone | Runs in-process, persists to disk, zero setup, free. The `vector_service.py` wrapper isolates it so it can be swapped later. |
| Metadata store | **SQLite + SQLAlchemy** | Postgres | Local, zero-config, and SQLAlchemy keeps a clean migration path to Postgres if this ever goes multi-user. |
| Frontend | **React + Vite + Tailwind** | Server-rendered Jinja | A real SPA is needed for the chat + live PDF viewer, and React is the strongest full-stack signal for job applications. `react-pdf` wraps PDF.js for the in-app viewer. |

---

## 3. The anti-hallucination strategy (the core of the project)

Hallucination is the one failure mode that would make this tool worthless. PaperTrail fights it at **three independent layers**, so a failure in one is caught by another.

### Layer 1 — Retrieval guard (before the LLM runs)
In `rag_service.py`, retrieved chunks are filtered by cosine distance against `MAX_DISTANCE`. If **nothing** is close enough, PaperTrail returns the fixed refusal string *without ever calling the language model*. The model cannot hallucinate about a paper it was never shown.

### Layer 2 — Constrained generation (the system prompt)
`llm_service.py` sends a system prompt that:
- forbids all outside/prior knowledge — only the numbered passages may be used;
- requires a `[n]` citation marker after every factual claim;
- specifies an **exact** refusal string for when the passages are insufficient;
- runs at **temperature 0** for deterministic, non-creative answers.

### Layer 3 — Citation verification (after the LLM runs)
The answer is parsed for `[n]` markers. Each is mapped back to a real retrieved passage (page + bounding box). An answer that is *not* the refusal string but carries *no valid citations* is flagged `grounded: false` in the API and shown with a caution banner in the UI. The user always sees the retrieved passages and can verify every claim.

**Net effect:** the model is boxed in on both sides — it can only see your papers, and its output is checked against them.

---

## 4. Data flow

**Ingesting a PDF** (`POST /api/papers`):
```
PDF file
  → PyMuPDF extracts words + coordinates, page by page   (pdf_service)
  → chunked into page-bounded ~220-word windows w/ overlap (chunk_service)
  → each chunk embedded with nomic-embed-text             (embedding_service)
  → stored in ChromaDB with {paper_id, page, bbox}        (vector_service)
  → metadata row written to SQLite                        (models/db)
```

**Answering a question** (`POST /api/chat`):
```
question
  → embedded as a query                                   (embedding_service)
  → top-K similar chunks retrieved                        (vector_service)
  → distance guard; refuse if nothing close               (rag_service)
  → grounded prompt → llama3                               (llm_service)
  → parse [n] markers → citations with page + bbox        (rag_service)
  → {answer, citations, sources, grounded}                → UI
```

The UI turns each `[n]` into a button; clicking it opens the PDF at that page and draws the highlight from the stored bounding box.

---

## 5. Why chunks are page-bounded

A chunk never spans two pages. This is a deliberate trade-off: it means every chunk maps to **exactly one page and one bounding box**, which is what a clickable citation needs. The cost — a slightly shorter final chunk on each page — is negligible. (v0.3 will tighten highlights from chunk-level to sentence-level.)

---

## 6. Forward-compatibility for multiple projects (roadmap #4)

v0.1.0 is a single library. The schema is intentionally ready for the multi-project feature:

- The `Paper` table gets a nullable `project_id` foreign key; a new `Project` table is added.
- ChromaDB metadata already carries `paper_id`; a `project_id` filter is added alongside it.
- The sidebar gains a project switcher above the paper list.

Nothing in v0.1.0 has to be rewritten — this is why the metadata store and the vector store were kept separate and wrapped behind small service modules.

---

## 7. Known limitations in v0.1.0 (honest list)

- **Scanned/image PDFs** have no extractable text; PaperTrail detects this and marks the paper as an error rather than failing silently. OCR is roadmap #6.
- **Answers are not streamed yet** — you wait for the full response. Streaming is v0.2.
- **Highlights are chunk-level**, so the highlighted region can be a paragraph rather than a single sentence. Tightening this is v0.3.
- **Processing is synchronous** — a very large PDF will hold the upload request open while it embeds. Background processing with progress is a v0.2 candidate.
- **The PDF.js worker loads from a CDN** by default; see `docs/SETUP.md` to self-host it for fully-offline use.

These are written down on purpose. Knowing the edges of your own system is part of the engineering.
