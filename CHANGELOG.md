# Changelog

All notable changes to PaperTrail are recorded here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow
[Semantic Versioning](https://semver.org/) (`MAJOR.MINOR.PATCH`).

**How to maintain this file:** every time you finish a phase from
[`docs/BUILD_GUIDE.md`](docs/BUILD_GUIDE.md), move items from _Unreleased_ into a
new dated version block below it, under the right heading — **Added**, **Changed**,
**Fixed**, **Deprecated**, or **Removed**. Keep entries short and user-facing.

---

## [Unreleased]

_Work in progress toward v0.2.0. Add entries here as you build._

### Planned
- Streaming (token-by-token) answers via Server-Sent Events. _(Build Guide: Phase 2)_
- Export a chat answer to Word / PDF / Markdown with a formatted reference list. _(Phase 2)_

---

## [0.1.0] — 2026-07-14

The first working version: a local, full-stack, grounded RAG assistant over your PDFs.

### Added
- **FastAPI backend** with a clean REST API (`/docs` for interactive OpenAPI — the JARVIS integration point).
- **PDF ingestion** with PyMuPDF: word-level text extraction *with coordinates*, best-effort title detection, and page-bounded chunking with overlap.
- **Local embeddings** via Ollama `nomic-embed-text`, using the correct `search_document:` / `search_query:` task prefixes for better retrieval.
- **ChromaDB vector store** (on-disk, cosine) holding every chunk with its `paper_id`, page, and bounding box.
- **Grounded generation** via Ollama `llama3`: strict system prompt, temperature 0, mandatory `[n]` citations.
- **Three-layer anti-hallucination design**: retrieval distance guard → constrained prompt → post-hoc citation verification with a `grounded` flag. Honest refusal string when the answer isn't in the papers.
- **React + Vite + Tailwind frontend**: sidebar with upload and paper list, chat panel, inline clickable `[n]` markers, citation cards, and a "show all retrieved passages" verifier.
- **In-app PDF viewer** (react-pdf / PDF.js) that jumps to a citation's page and highlights the source passage.
- **Configurable data folder** (`PAPERTRAIL_DATA_DIR`) — all PDFs, the database, and the vector store live in one folder of your choosing (feature #6).
- **Scope control**: ask across the whole library or a single selected paper.
- Documentation set: `README.md`, `docs/ARCHITECTURE.md`, `docs/BUILD_GUIDE.md`, `docs/SETUP.md`, and this changelog. MIT license.

### Fixed
- _n/a — initial release._

### Known issues
- Scanned/image-only PDFs are detected and marked as errors (no OCR yet — roadmap #6).
- Answers are not streamed; large PDFs index synchronously during upload.
- Highlights are chunk-level (can cover a paragraph); sentence-level is roadmap #3.
- The PDF.js worker loads from a CDN unless self-hosted (see `docs/SETUP.md` §7).

---

<!--
Template for the next release — copy this block up above the previous version:

## [0.X.0] — YYYY-MM-DD

### Added
-

### Changed
-

### Fixed
-
-->

[Unreleased]: https://github.com/your-username/papertrail/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/your-username/papertrail/releases/tag/v0.1.0
