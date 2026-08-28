# Manga Voice Reader

A pipeline that turns a manga (or comic) PDF into a narrated, self-advancing
reading experience:

1. **Ingest** — every page is split into panels, and a single global reading
   order is fixed and persisted. During reading, only a sliding window of
   ~10 panels ahead / 10 behind is held in memory.
2. **Narrate** — each panel's text is extracted (embedded PDF text, OCR, or
   Claude vision) and converted to speech. Text and audio stay associated
   with their panel.
3. **Playback** — panels are shown in order; a panel advances **1 second
   after its narration finishes**, or holds for **3 seconds** if it has no
   text. Forward navigation first; backwards is designed-in for later.

> **Status:** design phase. This repository currently contains the layered
> design documentation that Claude Cowork sessions will implement from.
>
> **Note:** this folder is staged inside `personalized-learning-platform`
> temporarily. It is self-contained and intended to become the root of the
> standalone `manga-voice-reader` repository.

## Design documentation

The docs form a strict top-down hierarchy: each level is derived only from
the level above it. Read them in order.

| Level | Doc | Contents |
|---|---|---|
| L0 | [`docs/design/00-resources.md`](docs/design/00-resources.md) | Every resource needed: languages, dependencies, system tools, environment, workflow |
| L1 | [`docs/design/01-architecture.md`](docs/design/01-architecture.md) | System structure: pipeline stages, storage layout, source tree, milestones |
| L2 | [`docs/design/02-ingest.md`](docs/design/02-ingest.md) | Subsystem: PDF → ordered panels |
| L2 | [`docs/design/03-narration.md`](docs/design/03-narration.md) | Subsystem: per-panel text + voice |
| L2 | [`docs/design/04-playback.md`](docs/design/04-playback.md) | Subsystem: buffer, timing, API, reader UI |
| L3 | [`docs/design/05-lld-data-model.md`](docs/design/05-lld-data-model.md) | LLD: `PanelBox`, `Panel`, `MangaManifest` |
| L3 | [`docs/design/06-lld-panel-detection.md`](docs/design/06-lld-panel-detection.md) | LLD: `detect_panels()`, `order_panels()` |
| L3 | [`docs/design/07-lld-panel-buffer.md`](docs/design/07-lld-panel-buffer.md) | LLD: `PanelWindowBuffer` |
| L3 | [`docs/design/08-lld-text-extraction.md`](docs/design/08-lld-text-extraction.md) | LLD: text extraction ladder |
| L3 | [`docs/design/09-lld-tts.md`](docs/design/09-lld-tts.md) | LLD: TTS engines |
| L3 | [`docs/design/10-lld-scheduler-player.md`](docs/design/10-lld-scheduler-player.md) | LLD: timing scheduler + player loop |
| L3 | [`docs/design/11-lld-api-frontend.md`](docs/design/11-lld-api-frontend.md) | LLD: REST API + browser reader |
| L3 | [`docs/design/12-testing-plan.md`](docs/design/12-testing-plan.md) | Test strategy and fixtures |
| L3 | [`docs/design/13-lld-ingest-pipeline.md`](docs/design/13-lld-ingest-pipeline.md) | LLD: ingest orchestrator (`ingest_pdf`) |

## How to implement from these docs (Cowork workflow)

Work milestone by milestone (defined in `01-architecture.md` §6):

1. Open the milestone's L2 doc to understand the subsystem, then implement
   each component from its L3 LLD — the LLDs specify signatures, algorithms,
   edge cases, and the unit tests that must pass.
2. After each component, run its tests from `12-testing-plan.md`.
3. Do not change a constant or an invariant in code without updating the doc
   that owns it (each constant has exactly one owning doc; others reference it).
