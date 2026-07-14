# PaperTrail — Setup & Run (Windows)

Written for your exact machine: **Windows · RTX 4060 (8 GB) · Ryzen 5 7600X · 32 GB RAM**, with Ollama and its models already living on `F:\Ollama`, and your working copy of the code in `D:\Codes\PaperTrail`.

> **Where the files are:** I delivered this project to `F:\Claude Pro\Projects\PaperTrail`. Copy the whole folder into `D:\Codes\PaperTrail` and work there — the instructions below assume that.

---

## 1. Prerequisites

| Tool | Check | If missing |
|------|-------|------------|
| Python 3.11+ | `python --version` | [python.org](https://www.python.org/downloads/) — tick "Add to PATH" |
| Node.js 18+ | `node --version` | [nodejs.org](https://nodejs.org) (LTS) |
| Ollama | `ollama --version` | [ollama.com](https://ollama.com) |
| Git | `git --version` | [git-scm.com](https://git-scm.com) |

---

## 2. Ollama & your models

Your models already run from `F:\Ollama`, so there's nothing to move. Just confirm they're visible and the server is up.

```powershell
# Confirm both models are present
ollama list
#   NAME                        ...
#   llama3:latest               ...
#   nomic-embed-text:latest     ...

# Make sure the server is running (Ollama usually runs as a background service;
# if not, run this in its own terminal and leave it open)
ollama serve
```

- If `ollama list` is empty but the files are on `F:\Ollama`, tell Ollama where to look by setting a **User environment variable** `OLLAMA_MODELS = F:\Ollama\models` (or wherever the blobs live), then restart Ollama.
- Ollama listens on `http://localhost:11434` by default — that's what `.env` expects.

**RTX 4060 (8 GB VRAM) reality check:** `llama3:8b` at 4-bit (~4.7 GB) plus `nomic-embed-text` (~0.3 GB) fit comfortably in 8 GB, so both run on the GPU together. Expect the **first** question after startup to pause a few seconds while the model loads into VRAM; subsequent answers are quick. If you ever see it running slowly on CPU, close other GPU-heavy apps and confirm Ollama is using the GPU (`ollama ps` shows the processor).

---

## 3. Backend

```powershell
cd D:\Codes\PaperTrail\backend

python -m venv .venv
.venv\Scripts\activate

pip install -r requirements.txt

copy .env.example .env
```

Open `.env` and set your data folder — **this is feature #6, the folder of your choosing.** Everything (uploaded PDFs, the database, the vector index) lives under it:

```ini
# e.g. keep all PaperTrail data on F: next to Ollama
PAPERTRAIL_DATA_DIR=F:/PaperTrailData
```

Then run it:

```powershell
python run.py
```

- API: **http://localhost:8000**
- Interactive docs: **http://localhost:8000/docs** (this is also what JARVIS will read)
- Health check: **http://localhost:8000/api/health** — should echo your model names and data dir.

Leave this terminal running.

---

## 4. Frontend

In a **second** terminal:

```powershell
cd D:\Codes\PaperTrail\frontend

npm install        # first time only; pulls React, Vite, Tailwind, react-pdf
npm run dev
```

Open **http://localhost:5173**. The dev server proxies `/api` to the backend on `:8000`, so both sides share one origin and PDFs load in the viewer with no CORS fuss.

---

## 5. First run

1. Click **+ Upload PDF** and pick a paper.
2. Watch the status dot: amber = indexing, **green = ready**, red = problem (hover for the reason).
3. Ask a question. Click a `[1]` marker or a citation card to open the PDF at the source passage.
4. Try a question that's *not* in your papers — you should get *"I couldn't find this in the uploaded papers."* That's the anti-hallucination guard working.

---

## 6. Tuning (optional)

All in `backend/.env` — restart the backend after changing:

| Setting | Effect |
|---------|--------|
| `TOP_K` | More passages = more context but slower and noisier. 6 is a good start. |
| `MAX_DISTANCE` | The refusal threshold. **Raise** it if good questions are wrongly refused; **lower** it if junk sneaks into answers. |
| `CHUNK_WORDS` / `CHUNK_OVERLAP` | Bigger chunks = more context per citation but coarser highlights. |
| `LLM_TEMPERATURE` | Keep at `0.0` for a citation tool. Higher = more creative = more risk. |

Changing `CHUNK_*` only affects **newly uploaded** papers; re-upload a paper to re-index it.

---

## 7. Fully-offline mode (optional)

The in-app PDF viewer loads the PDF.js *worker* from a CDN by default. To run with no internet at all:

1. After `npm install`, copy `frontend/node_modules/pdfjs-dist/build/pdf.worker.min.mjs` into `frontend/public/`.
2. In `frontend/src/components/PdfViewer.jsx`, change the worker line to:
   ```js
   pdfjs.GlobalWorkerOptions.workerSrc = "/pdf.worker.min.mjs";
   ```

Everything else — models, embeddings, storage — is already fully local.

---

## 8. Troubleshooting

| Symptom | Likely cause / fix |
|---------|--------------------|
| Chat error: *"Is the backend running and Ollama up?"* | Start `ollama serve` and confirm `python run.py` is running. Check `/api/health`. |
| Upload turns **red** with "no selectable text" | The PDF is scanned images. OCR is roadmap #6; for now use a text-based PDF. |
| Answers are slow | First query loads the model into VRAM (normal). If every query is slow, Ollama may be on CPU — check `ollama ps`. |
| `npm run dev` port in use | Something else holds `:5173`. Stop it, or change the port in `vite.config.js`. |
| Backend port in use | Change the port in `run.py` (and the proxy target in `vite.config.js` to match). |
| PDF viewer blank / worker error | You're offline — follow §7 to self-host the worker. |
| Nothing retrieved for obvious questions | You may have raised `MAX_DISTANCE` too low, or the paper indexed with 0 chunks — re-upload it. |

---

## 9. Daily use, in short

```powershell
# Terminal 1 (if Ollama isn't already a background service)
ollama serve

# Terminal 2
cd D:\Codes\PaperTrail\backend; .venv\Scripts\activate; python run.py

# Terminal 3
cd D:\Codes\PaperTrail\frontend; npm run dev
```

Then open http://localhost:5173.
