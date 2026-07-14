# PaperTrail 📄

#### Video Demo: `<URL HERE>`

#### Description

**PaperTrail is a local, privacy-first research assistant that answers questions about your PDFs — and *only* your PDFs.** You drop in academic papers, and PaperTrail lets you ask questions in plain English and get answers that are grounded in the source text, with clickable citations that jump to the exact passage on the exact page the answer came from. Think of it as a self-hosted, offline cousin of NotebookLM, built for people who read a lot of papers and cannot afford to have an AI make things up.

Everything runs on your own machine. The language model (`llama3`) and the embedding model (`nomic-embed-text`) both run locally through [Ollama](https://ollama.com), so your papers never leave your computer and there are no API keys or usage bills. This matters for unpublished research, sensitive documents, and anyone who simply wants to own their tools.

The whole project is built around one non-negotiable principle: **no hallucinations.** A citation tool that invents facts is worse than useless. PaperTrail enforces this at three layers — a retrieval guard that refuses to answer when nothing relevant is found, a strict system prompt that forbids outside knowledge and mandates citations, and a citation-verification step that flags any answer the model failed to ground. See [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) for the full design.

---

## What it does (v0.1.0)

- **Upload PDFs** through a clean web UI, or point PaperTrail at a folder of your choosing.
- **Ask questions** over your whole library or a single paper.
- **Get grounded answers** with inline `[1]`, `[2]` citation markers.
- **Click any citation** to open the source PDF in a side-by-side viewer, jumped to the right page with the passage highlighted.
- **Verify everything** — every answer shows the exact passages that were retrieved, so you can check the model's work.
- **Honest refusals** — when the answer isn't in your papers, PaperTrail says so instead of guessing.

## Roadmap (planned iterations)

| # | Feature | Status |
|---|---------|--------|
| 1 | Streaming answers (token-by-token) | Planned — v0.2 |
| 2 | Export a chat answer to Word/PDF in a format of your choosing | Planned — v0.2 |
| 3 | Sentence-level citation highlights (tighter than chunk-level) | Planned — v0.3 |
| 4 | Multiple projects / notebooks, each with its own paper set | Planned — v0.4 |
| 5 | Faithful tables, charts & figures generated from PDF data | Planned — v0.5 |
| 6 | OCR for scanned PDFs | Planned — v0.6 |
| 7 | Other media: images, web links, video transcripts | Planned — v0.7 |

The full running history lives in [`CHANGELOG.md`](CHANGELOG.md), which is updated every iteration with features added and bugs fixed.

---

## Architecture at a glance

PaperTrail is a full-stack app: a **FastAPI** (Python) backend that does the retrieval-augmented generation, and a **React** frontend for the chat + PDF viewer. They talk over a small REST API — which doubles as the interface your JARVIS project can call later.

```mermaid
flowchart LR
    A[React UI<br/>chat · sidebar · PDF viewer] -- REST /api --> B[FastAPI backend]
    B --> C[PyMuPDF<br/>text + coordinates]
    B --> D[(SQLite<br/>paper metadata)]
    B --> E[(ChromaDB<br/>vector store)]
    B <--> F[Ollama<br/>llama3 + nomic-embed-text]
```

**The RAG flow when you ask a question:**

1. Your question is embedded with `nomic-embed-text` (via Ollama).
2. ChromaDB returns the most similar text chunks from your papers.
3. A **distance guard** drops anything not close enough — if nothing survives, PaperTrail refuses without ever calling the LLM.
4. The surviving passages (with their page numbers) are handed to `llama3` under a strict "answer only from these passages, cite everything" prompt.
5. The `[n]` markers in the answer are mapped back to real page + bounding-box citations you can click.

Why these choices (FastAPI over Flask, PyMuPDF over pdfplumber, Ollama for embeddings, local-first over the cloud design in the original plan) are all explained in [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

---

## Quickstart

> Full, machine-specific setup (Windows, RTX 4060, your `F:\Ollama` install) is in [`docs/SETUP.md`](docs/SETUP.md). This is the short version.

**Prerequisites:** [Ollama](https://ollama.com) installed with the two models pulled, Python 3.11+, and Node.js 18+.

```powershell
# 0. Make sure Ollama has the models (one-time)
ollama pull llama3
ollama pull nomic-embed-text

# 1. Backend
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env          # then edit PAPERTRAIL_DATA_DIR if you like
python run.py                    # serves http://localhost:8000  (docs at /docs)

# 2. Frontend (in a second terminal)
cd frontend
npm install
npm run dev                      # opens http://localhost:5173
```

Open **http://localhost:5173**, upload a PDF, wait for the status dot to turn green, and ask away.

---

## Project structure

```
PaperTrail/
├── README.md              ← you are here
├── CHANGELOG.md           ← patch notes, updated every iteration
├── LICENSE                ← MIT
├── docs/
│   ├── ARCHITECTURE.md    ← design decisions + anti-hallucination strategy
│   ├── BUILD_GUIDE.md     ← phased, step-by-step build instructions
│   └── SETUP.md           ← install & run on your exact machine
├── backend/               ← FastAPI + RAG core
│   ├── app/
│   │   ├── main.py            app factory, CORS, routes
│   │   ├── config.py          settings from .env
│   │   ├── db.py / models.py  SQLite metadata (the papers table)
│   │   ├── schemas.py         API request/response contracts
│   │   ├── routers/           papers.py (upload/list/serve/delete) · chat.py
│   │   └── services/          pdf · chunk · embedding · vector · llm · rag
│   ├── requirements.txt
│   └── run.py
└── frontend/              ← React + Vite + Tailwind
    └── src/
        ├── App.jsx
        ├── api.js
        └── components/    Sidebar · ChatPanel · MessageBubble · Citations · PdfViewer
```

Each backend file is small and single-purpose; the `services/` modules contain the business logic and have no FastAPI imports, so they stay easy to test and reuse.

---

## Tech stack

**Backend:** Python · FastAPI · SQLAlchemy (SQLite) · ChromaDB · PyMuPDF · httpx
**AI (all local):** Ollama running `llama3:8b` (generation) and `nomic-embed-text` (embeddings)
**Frontend:** React · Vite · Tailwind CSS · react-pdf (PDF.js)

---

## A note on how this was built (CS50 academic honesty)

This project was scaffolded and documented with AI assistance (Claude), used as a helper in the spirit CS50 permits — to accelerate boilerplate and explain trade-offs — while the design decisions, integration, testing, and understanding are my own. AI-assisted portions are noted in code comments where relevant. The essence of the work, and responsibility for it, is mine.

## License

[MIT](LICENSE) — open-source and free to use, modify, and self-host.
