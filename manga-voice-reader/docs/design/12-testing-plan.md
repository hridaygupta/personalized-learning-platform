# L3 — Testing Plan

Parent: all L2/L3 docs; per-component test lists live in each LLD. This doc
defines the strategy, fixtures, and the end-to-end acceptance checks per
milestone.

## 1. Test tiers

| Tier | Needs | Runs where | Contents |
|---|---|---|---|
| **Pure logic** | stdlib only | everywhere, every commit | models/invariant (05), ordering (06 §6), buffer (07 §6), scheduler truth table (10 §4), text cleaning (08 §6) |
| **Native-dep integration** | PyMuPDF, OpenCV, (Tesseract) | dev laptop / CI with deps | rendering, detection on fixtures, embedded-text extraction, API via `TestClient` |
| **Slow / environment** | TTS engine, network, API key | opt-in `-m slow` | real TTS smoke, gTTS, Claude vision adapter |

Pytest markers: default run excludes `slow`; `pytest -m slow` opts in.
Anything needing a missing binary **skips** with a reason, never fails.

## 2. Fixtures (`tests/fixtures/`, generated, not committed as binaries)

`conftest.py` builds tiny PDFs with PyMuPDF at session scope:

- **`grid_2x2.pdf`** — 2 pages, each with four black-bordered rectangles in
  a 2×2 grid, and known text (`"P{page}-{panel}"`) inside chosen rects as
  a real text layer. Exercises detection, rtl/ltr ordering, embedded text.
- **`splash.pdf`** — 1 borderless full-bleed page → whole-page fallback.
- **`mixed.pdf`** — page 1: three staircase panels (wide top + two bottom);
  page 2: blank. Exercises row clustering, silent panels, page ordering.

Deterministic generation ⇒ assertions can name exact expected panel counts,
orders, and texts.

## 3. Milestone acceptance (manual, on the laptop)

- **M1:** `uvicorn app.api:app` → upload `grid_2x2.pdf` → click through:
  8 panels, order TR,TL,BR,BL per page (rtl), pages in order; server log
  confirms buffer residency never exceeds 21 during a headless
  `MangaPlayer` walk of a long PDF.
- **M2:** panels show their text; narration audible; silent panels silent.
- **M3:** press play once: each spoken panel advances ~1 s after speech
  ends; blank panel holds ~3 s; playback stops at the last panel.
- **M4:** prev button steps backward correctly mid-playback and pauses
  auto-advance.

Then repeat with a real manga PDF (user-supplied) as the qualitative check
of detection/OCR tuning.

## 4. Regression guardrails

- The **order invariant** (05) and **window residency invariant** (07) are
  asserted in tests after every operation sequence — these two properties
  are the user's core requirements ("order always maintained", "only ~10
  panels loaded") and must never regress.
- The scheduler truth table (10) is pinned exactly; changing 1 s / 3 s is a
  product decision made by editing `scheduler.py` constants and this
  table together.
