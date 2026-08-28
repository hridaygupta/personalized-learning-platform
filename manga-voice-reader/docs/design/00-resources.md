# L0 — Resources

Everything required to build and run the Manga Voice Reader. This document
is a pure inventory: no code structure, no algorithms. Higher-numbered docs
derive from it.

## 1. Languages

| Language | Version | Used for |
|---|---|---|
| Python | 3.11+ | Entire pipeline and API server |
| HTML / CSS / JavaScript | vanilla (no framework, no build step) | The browser reader page |
| Markdown | — | This documentation |

No TypeScript, no bundler, no frontend framework: the reader is a single
static page served by the Python server.

## 2. Repository

- **Name:** `manga-voice-reader` (GitHub, private, owner `hridaygupta`)
- Currently staged as a folder inside `personalized-learning-platform`;
  the folder becomes the repo root when the standalone repo exists.
- Single default branch `main`; feature work on short-lived branches.

## 3. Python runtime dependencies

Local-first: everything in the **core** set runs offline on a laptop CPU.
**Optional** packages unlock cloud-quality text reading and voices and are
only imported when configured.

### Core (`requirements.txt`)

| Package | Purpose |
|---|---|
| `fastapi` | HTTP API server |
| `uvicorn[standard]` | ASGI server running FastAPI |
| `python-multipart` | PDF upload parsing (FastAPI file uploads) |
| `PyMuPDF` (`fitz`) | Open PDFs, render pages to images, read embedded text layer |
| `opencv-python-headless` | Panel detection (thresholding, contours) and image cropping |
| `numpy` | Image arrays (shared by PyMuPDF ↔ OpenCV) |
| `pytesseract` | OCR bridge to the Tesseract binary |
| `pyttsx3` | Offline text-to-speech (wraps espeak/NSSpeech/SAPI per OS) |
| `mutagen` | Measure duration of generated mp3 audio |

### Optional (`requirements-optional.txt`)

| Package | Purpose | Activated by |
|---|---|---|
| `gTTS` | Better (Google) TTS voices, mp3 output; needs network | installed + network available |
| `anthropic` | Claude vision for reading stylized manga lettering that OCR misses | `ANTHROPIC_API_KEY` set |

### Development (`requirements-dev.txt`)

| Package | Purpose |
|---|---|
| `pytest` | Unit and integration tests |
| `black` | Formatting |
| `ruff` | Linting |

## 4. System (non-Python) tools

| Tool | Purpose | Install |
|---|---|---|
| Tesseract OCR | Local OCR engine behind `pytesseract` | macOS: `brew install tesseract` · Debian/Ubuntu: `apt install tesseract-ocr` · Windows: UB-Mannheim installer |
| espeak-ng | Offline TTS voice backend (fallback engine; also used by pyttsx3 on Linux) | macOS: not needed (uses system voices) · Debian/Ubuntu: `apt install espeak-ng` |
| Git | Version control | preinstalled / os package |

Missing system tools must degrade, never crash: no Tesseract → panels with
no embedded text are treated as textless; no TTS backend → all panels are
silent and follow the 3-second hold rule.

## 5. Hardware / OS requirements

- Any laptop CPU; **no GPU required** (all local models are classical CV /
  OCR, not neural).
- ~500 MB free disk per ingested volume (rendered panel images + audio).
- macOS, Linux, or Windows (Tesseract/TTS install paths differ, see §4).

## 6. Environment variables

All optional; absence selects the local fallback.

| Variable | Effect |
|---|---|
| `ANTHROPIC_API_KEY` | Enables the Claude-vision text reader |
| `MANGA_TTS_ENGINE` | Force an engine: `gtts` \| `pyttsx3` \| `espeak` \| `none` |
| `MANGA_TTS_LANG` | Narration language (default `en`) |
| `MANGA_OCR_LANG` | Tesseract language pack (default `eng`) |
| `MANGA_STORAGE_DIR` | Where ingested documents are stored (default `./storage`) |

## 7. External services

| Service | Role | Required? |
|---|---|---|
| Anthropic API (Claude vision) | High-accuracy panel text reading | No — optional upgrade |
| Google TTS (via gTTS) | Natural narration voices | No — optional upgrade |
| GitHub | Source hosting | Yes (dev only) |

No database, no message queue, no Docker required: state is plain files on
disk (see L1 §3), and the server is a single `uvicorn` process.

## 8. Development workflow (Claude Cowork on laptop)

- The user prompts from the Claude app; Claude Cowork executes on the
  laptop with local git/GitHub credentials (it can run `gh repo create`,
  push, install packages, and launch the server).
- Sessions implement milestone by milestone (L1 §6), using the L3 LLDs as
  the specification and `12-testing-plan.md` as the acceptance gate.
- Run locally: `uvicorn app.api:app --reload` then open
  `http://localhost:8000/` for the reader page.
