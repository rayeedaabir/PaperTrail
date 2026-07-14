# PaperTrail — Build Guide

A phased, check-off-as-you-go plan. **Phase 0 is already built** (the v0.1.0 starter). Phases 1+ take you from a working prototype to the full vision, one shippable step at a time. Each phase ends in something usable — never a half-finished mess.

> Convention: `⬜` = to do. Ship each phase, then update [`CHANGELOG.md`](../CHANGELOG.md) before starting the next.

---

## Phase 0 — Run the starter *(built — just do this)*

**Goal:** see a grounded, cited answer come back from your own machine.

- ⬜ Follow [`SETUP.md`](SETUP.md) to install deps and configure `.env`.
- ⬜ Start Ollama; confirm `ollama list` shows `llama3` and `nomic-embed-text`.
- ⬜ Run the backend (`python run.py`) and open http://localhost:8000/docs — click around the API.
- ⬜ Run the frontend (`npm run dev`) and open http://localhost:5173.
- ⬜ Upload a PDF, wait for the green status dot, ask a question, click a citation.

**Done when:** a citation opens the PDF to the right page with a highlight, and asking something *not* in your papers returns the refusal message.

---

## Phase 1 — Understand the code *(learning, no code)*

Read the files in this order — it follows one question from click to answer:

1. `backend/app/schemas.py` — the API contract (start here; it's the vocabulary).
2. `backend/app/services/pdf_service.py` → `chunk_service.py` — how a PDF becomes chunks with coordinates.
3. `embedding_service.py` → `vector_service.py` — how chunks become searchable.
4. `llm_service.py` → `rag_service.py` — how a question becomes a grounded answer. **This is the heart of the project.**
5. `routers/papers.py`, `routers/chat.py`, `main.py` — how it's exposed over HTTP.
6. `frontend/src/api.js` → `App.jsx` → the components — how the UI drives it.

- ⬜ Re-read [`ARCHITECTURE.md`](ARCHITECTURE.md) §3 (anti-hallucination) with the code open.
- ⬜ In `/docs`, try `POST /api/chat` by hand and watch `grounded` flip true/false.

**Done when:** you can explain, out loud, the three anti-hallucination layers and where each lives.

---

## Phase 2 — Streaming answers + export *(v0.2)*

**Goal:** answers stream in token-by-token, and you can save an answer as Word/PDF (your feature #7).

**Streaming**
- ⬜ Add `POST /api/chat/stream` that calls Ollama with `"stream": true` and yields with FastAPI's `StreamingResponse` (Server-Sent Events).
- ⬜ Send citations as a final SSE event after the text (you already compute them in `rag_service`).
- ⬜ On the frontend, read the stream with `fetch` + `ReadableStream` and append tokens to the message.
- 📚 Learn: FastAPI `StreamingResponse`, the [Ollama streaming API](https://github.com/ollama/ollama/blob/main/docs/api.md#generate-a-chat-completion), the browser Streams API.

**Export**
- ⬜ Add a "Save answer" button on each assistant message with a format picker (Word / PDF / Markdown).
- ⬜ Backend endpoint builds the file (use `python-docx` for `.docx`, `reportlab` for `.pdf`) including the answer text and a formatted reference list from its citations.
- ⬜ Let the user pick a default format and export folder (store it in `.env` or a settings row).

**Done when:** answers stream, and a saved `.docx` contains the answer plus a clean, numbered reference list.

---

## Phase 3 — Sentence-level highlights *(v0.3)*

**Goal:** highlight the specific sentence a citation supports, not the whole chunk.

- ⬜ In `chunk_service`, also store per-sentence spans with their own bounding boxes (keep word coordinates around).
- ⬜ After generation, match the model's cited claim to the closest sentence in the chunk (embedding similarity or fuzzy match) and return *that* sentence's bbox.
- ⬜ Frontend already draws a bbox — just feed it the tighter one.

**Done when:** clicking a citation highlights a sentence or two, not a half page.

---

## Phase 4 — Multiple projects / notebooks *(v0.4)*

**Goal:** separate paper sets for separate research projects, switchable in the sidebar (your feature #4).

- ⬜ Add a `Project` model; give `Paper` a nullable `project_id` (see [`ARCHITECTURE.md`](ARCHITECTURE.md) §6).
- ⬜ Add `project_id` to ChromaDB metadata and to the query filter in `vector_service`.
- ⬜ Endpoints: create/rename/delete project; scope upload, list, and chat to the active project.
- ⬜ Sidebar: a project switcher above the paper list; the active project scopes everything.
- ⬜ Write a one-off migration that assigns existing papers to a "Default" project.

**Done when:** two projects with different PDFs never leak citations into each other.

---

## Phase 5 — Faithful tables, charts & figures *(v0.5)*

**Goal:** generate tables/charts strictly from numbers in the PDFs (your feature #5) — with the same no-hallucination rule.

- ⬜ Use PyMuPDF table extraction (`page.find_tables()`) to pull real tabular data into structured JSON with source coordinates.
- ⬜ For a chart request, retrieve the relevant table(s), have the LLM *select and label* data points (never invent them), and render with a charting lib.
- ⬜ Every generated figure links back to the source table's page + bbox, exactly like a citation.
- ⬜ Guardrail: if the requested quantity isn't found in an extracted table, refuse rather than estimate.

**Done when:** a generated chart's every value can be traced to a cell in a source PDF.

---

## Phase 6 — OCR for scanned PDFs *(v0.6)*

- ⬜ Detect image-only pages (already flagged as an error in v0.1.0).
- ⬜ Run OCR (`pytesseract` or PyMuPDF's OCR via Tesseract) to produce text *with* coordinates so citations still work.
- ⬜ Cache OCR output so it runs once per paper.

**Done when:** a scanned paper is searchable and citable like a native one.

---

## Phase 7 — Other media *(v0.7)*

- ⬜ Web links: fetch + extract clean article text (e.g. `trafilatura`), store as a "paper" with `source_url`.
- ⬜ Images: caption/describe with a local vision model (e.g. `llava` via Ollama); index the description.
- ⬜ Video: transcribe (e.g. `faster-whisper`) and index the transcript with timestamps as "pages".

**Done when:** a link or a transcript answers questions as well as a PDF does.

---

## Phase 8 — JARVIS integration *(parallel, any time after v0.1.0)*

**Goal:** let your JARVIS assistant query PaperTrail.

- ⬜ JARVIS calls `POST /api/chat` and reads back `{answer, citations}` — the OpenAPI spec at `/openapi.json` documents it.
- ⬜ Optional: add a tiny API key check if JARVIS runs as a separate process/user.
- ⬜ Optional: expose a `/api/ask` convenience route returning plain text for quick voice answers.

**Done when:** JARVIS can ask a question and speak back a cited answer.

---

## Phase 9 — CS50 submission polish

- ⬜ Record the ≤3-minute demo video. **Open with:** project title, your name, GitHub + edX usernames, city & country, recording date (CS50 requires this exact opening).
- ⬜ Put the video URL at the top of this repo's `README.md`.
- ⬜ Make sure `README.md` is comfortably over ~750 words and explains what each file does (it already is — keep it current).
- ⬜ Confirm AI-assistance is noted in code comments and the README (academic honesty).
- ⬜ Push to a **public** GitHub repo (portfolio + submission).
- ⬜ Submit with `submit50 cs50/problems/2026/x/project` and check your gradebook.
- ⬜ Deadline: **Friday, January 1, 2027, 5:59 AM GMT+6.**

**Done when:** the green "completed" banner shows in your CS50 gradebook.
