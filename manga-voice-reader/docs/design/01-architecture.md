# L1 — System Architecture

Derived from [L0 — Resources](00-resources.md). Defines the shape of the
system and the code; subsystem behavior is specified in L2 (02–04),
component internals in L3 (05–11).

## 1. The three-stage pipeline

```
            ┌─────────────────────  offline preparation (per upload) ─────────────────────┐
            │                                                                             │
 PDF upload │  ┌─────────┐    page images     ┌──────────┐   panels + text   ┌─────────┐  │
 ──────────►│  │ INGEST  │ ─────────────────► │ NARRATE  │ ────────────────► │ persist │  │
            │  └─────────┘  ordered panel     └──────────┘  + audio files    │manifest │  │
            │               boxes + crops                                    └─────────┘  │
            └─────────────────────────────────────────────────────────┬───────────────────┘
                                                                      │ manifest.json
            ┌────────────────────── reading time (per session) ───────▼───────────────────┐
            │  ┌──────────────────┐   current panel    ┌───────────┐   image+audio+timing │
            │  │ PLAYBACK         │ ─────────────────► │ HTTP API  │ ────────────────────►│ browser reader
            │  │ (window buffer + │                    └───────────┘                      │
            │  │  scheduler)      │                                                       │
            └──┴──────────────────┴───────────────────────────────────────────────────────┘
```

- **Ingest** (L2: [02](02-ingest.md)) — render each PDF page, detect panel
  bounding boxes, assign the **global reading order**, crop panel images.
- **Narrate** (L2: [03](03-narration.md)) — per panel: extract text
  (embedded → OCR → optional Claude vision) and synthesize narration audio,
  recording the audio duration.
- **Playback** (L2: [04](04-playback.md)) — serve panels through a
  sliding-window buffer in strict order; the scheduler times panel changes
  (audio + 1 s, or 3 s hold); a browser page renders and auto-advances.

Ingest and Narrate run once per uploaded PDF, ahead of reading, as one job.
Playback is cheap and repeatable: it only reads what ingest persisted.

## 2. The manifest is the source of truth for order

Panel order is computed **once** during ingest and persisted in
`manifest.json` as a list where list position == global panel index
(0..n−1, pages in PDF order, panels in reading order within each page).
Nothing downstream ever re-sorts panels. Forward and (later) backward
navigation are index arithmetic over this list, which is what guarantees
"the order is always maintained".

## 3. On-disk storage layout

Per ingested document, under `MANGA_STORAGE_DIR` (default `./storage`):

```
storage/
  <doc_id>/                  # 12-hex-char id assigned at upload
    source.pdf               # the uploaded file, kept verbatim
    manifest.json            # ordered panel list + text + audio metadata (L3: 05)
    panels/
      panel_00000.png        # cropped panel images, named by global index
      panel_00001.png
      ...
    audio/
      panel_00000.mp3        # narration; exists only for panels with text
      ...
```

Plain files, no database. A document can be re-opened, re-read, or deleted
by path. `manifest.json` alone is enough to drive playback; images and
audio are streamed lazily from disk.

## 4. Source tree

```
manga-voice-reader/
  README.md
  requirements.txt / requirements-optional.txt / requirements-dev.txt
  docs/design/                 # this documentation
  app/
    __init__.py
    config.py                  # env-var settings (L0 §6) in one place
    models.py                  # PanelBox, Panel, MangaManifest      (LLD 05)
    ingest/
      __init__.py
      pdf_render.py            # PDF → page images (PyMuPDF)         (LLD 06 §2)
      panel_detector.py        # detect_panels(), order_panels()     (LLD 06)
      pipeline.py              # orchestrates ingest+narrate, writes manifest
    narrate/
      __init__.py
      text_extract.py          # embedded-text / OCR / Claude ladder (LLD 08)
      tts.py                   # TTSEngine interface + engines       (LLD 09)
    playback/
      __init__.py
      panel_buffer.py          # PanelWindowBuffer                   (LLD 07)
      scheduler.py             # PanelScheduler, MangaPlayer         (LLD 10)
    api.py                     # FastAPI app: upload, manifest,
                               # panel image/audio, static reader    (LLD 11)
  static/
    reader.html                # the browser reader page             (LLD 11)
  tests/
    test_models.py
    test_panel_ordering.py
    test_panel_buffer.py
    test_scheduler.py
    test_text_clean.py
    test_api.py
    fixtures/                  # tiny generated PDFs (LLD 12)
```

Dependency direction is strictly downward: `api.py` → `playback`/`ingest` →
`narrate` → `models.py`. `models.py` imports nothing from the project.
Heavy imports (`cv2`, `fitz`, `pytesseract`, TTS libs) happen inside
functions, so pure-logic modules (`models`, `panel_buffer`, `scheduler`,
ordering) import with zero native dependencies — this keeps most tests
runnable anywhere.

## 5. Key global constants (single owner, referenced elsewhere)

| Constant | Value | Owning doc |
|---|---|---|
| Window ahead / behind | 10 / 10 panels | [07](07-lld-panel-buffer.md) |
| Post-audio pause | 1.0 s | [10](10-lld-scheduler-player.md) |
| No-text hold | 3.0 s | [10](10-lld-scheduler-player.md) |
| Reading direction default | `rtl` (manga) | [06](06-lld-panel-detection.md) |
| Render DPI | 150 | [06](06-lld-panel-detection.md) |
| Min panel area fraction | 2% of page | [06](06-lld-panel-detection.md) |

## 6. Milestones (implementation order on Cowork)

| Milestone | Scope | Docs | Done when |
|---|---|---|---|
| **M1 — Ordered panels, forward** | models, pdf_render, panel_detector, pipeline (no text/audio), panel_buffer, minimal API + reader showing panels with a "next" button | 02, 05, 06, 07, 11 (partial) | Upload a PDF, step forward through every panel in correct order; window stays ≤ 21 panels in memory |
| **M2 — Text + voice per panel** | text_extract, tts, pipeline extended, manifest carries text/audio | 03, 08, 09 | Each panel shows its text and plays its narration |
| **M3 — Timed auto-playback** | scheduler, player, reader auto-advance | 04, 10, 11 | Hands-free playback: audio + 1 s, or 3 s hold on silent panels |
| **M4 — Backwards navigation** | expose `retreat()`/prev in API + reader (buffer already supports it) | 04, 07, 11 | "Previous" works during playback and pauses auto-advance |
