# L2 — Playback Subsystem (buffer, timing, API, reader)

Derived from [L1 §1, §5](01-architecture.md). Components specified at L3 in
[07 (buffer)](07-lld-panel-buffer.md), [10 (scheduler/player)](10-lld-scheduler-player.md)
and [11 (API + frontend)](11-lld-api-frontend.md).

**Responsibility:** stream the ingested document to the reader in strict
manifest order, holding only a sliding window in memory, and time panel
changes by the narration rules.

## 1. Sliding-window panel buffer

- Window: the current panel, up to **10 ahead**, up to **10 behind**
  (L1 §5; both configurable at construction).
- On `advance()`: cursor moves +1; panels that entered the window are
  loaded via an injected loader callback; panels that left it are evicted.
  Memory is bounded at ≤21 panels regardless of document length.
- `retreat()` and `seek(i)` use the same window arithmetic — backwards
  navigation (milestone M4) requires **no buffer changes**, only exposing
  it in the API/UI.
- The buffer never reorders anything: it is a moving view over the
  manifest's index sequence, so order is maintained by construction.

## 2. Timing rules (the product behavior)

| Panel state | Display duration |
|---|---|
| has text **and** audio (`audio_duration > 0`) | `audio_duration + 1.0 s` |
| no text, or no audio produced | `3.0 s` fixed hold |

Owned by the scheduler (LLD 10); the API exposes each panel's computed
duration so the browser and any future client agree on identical timing.

## 3. REST API surface (server = FastAPI, LLD 11 has full specs)

| Endpoint | Purpose |
|---|---|
| `POST /api/documents` | Upload PDF (+ reading direction); runs ingest+narration; returns `doc_id` |
| `GET /api/documents/{doc_id}` | Manifest summary: panel count, per-panel text/duration/URLs |
| `GET /api/documents/{doc_id}/panels/{index}` | Panel metadata incl. computed display duration |
| `GET /api/documents/{doc_id}/panels/{index}/image` | Panel PNG (streamed from disk) |
| `GET /api/documents/{doc_id}/panels/{index}/audio` | Narration audio (404 for silent panels) |
| `GET /` | The reader page (`static/reader.html`) |

The server is stateless between requests (manifest read per document,
cached); the reading cursor lives in the client. The server-side
buffer/player also back a headless playback mode and the test suite.

## 4. Browser reader behavior

State machine: `idle → uploading → processing → playing ⇄ paused → finished`.

While `playing`, for the current index `i`:
1. Render panel `i`'s image; show its text under the image.
2. If panel `i` has audio: play it; on the audio `ended` event, wait 1 s,
   then advance to `i+1`. If not: wait 3 s, then advance.
   (The client applies the same rules the server computes; the served
   `duration` field is the fallback when audio playback fails.)
3. **Prefetch** the next 10 panel images (`<link rel=prefetch>`/Image
   objects) and next audio file, mirroring the server-side window so
   advancing never waits on the network.

Controls: play/pause, next (manual advance, allowed any time), previous
(M4), progress `i / total`. Manual navigation pauses auto-advance until
play is pressed again.

## 5. End of document

The last panel completes its display duration, then playback stops in
`finished` state (no wrap-around); the reader offers "restart".
