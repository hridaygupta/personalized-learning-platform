# L3 LLD — API & Reader Frontend (`app/api.py`, `app/config.py`, `static/reader.html`)

Parent: [04-playback §3–§4](04-playback.md).

## 1. `app/config.py`

Pydantic-settings (or plain `os.environ` reads) for the L0 §6 variables:
`storage_dir` (default `./storage`), `tts_engine`, `tts_lang`, `ocr_lang`,
`anthropic_api_key`. One `Settings` instance imported by `api.py` and the
ingest pipeline; no other module reads the environment.

## 2. Endpoints (FastAPI, all JSON unless noted)

### `POST /api/documents` — upload & ingest
- Multipart: `file` (PDF, required), `reading_direction` (`rtl` default).
- Validates content type / `%PDF` magic → else 400.
- Runs `ingest_pdf()` (ingest + narration) synchronously in a worker
  thread (`run_in_executor`) — a volume takes O(minutes) with TTS; the
  request returns when done. v1 keeps this simple; a job-status endpoint is
  the designated upgrade if uploads get large.
- 201 → `{"doc_id": "...", "panel_count": N, "page_count": M}`.

### `GET /api/documents/{doc_id}`
Manifest summary:
```json
{ "doc_id": "...", "page_count": 32, "panel_count": 210,
  "reading_direction": "rtl",
  "panels": [ { "index": 0, "page": 0, "text": "...",
                "has_audio": true, "duration": 3.87,
                "image_url": "/api/documents/{id}/panels/0/image",
                "audio_url": "/api/documents/{id}/panels/0/audio" }, ... ] }
```
`duration` is `PanelScheduler.display_duration(panel)` — computed
server-side so every client times identically. Unknown `doc_id` → 404.

### `GET /api/documents/{doc_id}/panels/{index}` → one panel's entry (as above).
### `GET /api/documents/{doc_id}/panels/{index}/image` → `FileResponse` PNG.
### `GET /api/documents/{doc_id}/panels/{index}/audio` → `FileResponse` mp3/wav; **404 if silent** (client treats 404 as "apply 3 s hold").
### `GET /` → `static/reader.html`; `GET /static/*` mounted.

Index out of range → 404. Manifests are cached in-process
(`dict[doc_id, MangaManifest]`, loaded on first touch); image/audio bytes
are **not** cached server-side — `FileResponse` streams from disk and the
client's prefetch (§4) provides the read-ahead, mirroring the buffer's
window discipline.

## 3. Reader page — structure

Single file, vanilla JS, no build step. Layout: centered panel image,
text caption below, control bar (⏯ play/pause, ⏭ next, ⏮ prev [M4],
`panel i / N`, upload control), hidden `<audio>` element.

## 4. Reader page — state machine & loop

States: `idle → uploading → processing → playing ⇄ paused → finished`.

```
onUpload():   POST /api/documents  → fetch manifest → i = 0 → playing
show(i):      set img.src = panels[i].image_url; caption = panels[i].text
              prefetch(i)                      // §5
step(i):      show(i)
              if panels[i].has_audio:
                  audio.src = audio_url; audio.play()
                  audio.onended = () => after(1000, advance)
                  audio.onerror = () => after(panels[i].duration*1000, advance)
              else:
                  after(3000, advance)
advance():    if i == N-1 → finished (show restart)
              else i += 1; if playing → step(i)
```

- Timing constants (1000 ms, 3000 ms) mirror LLD 10; on any audio problem
  the served `duration` field is the fallback so behavior never diverges
  from the server's rule.
- `after` = tracked `setTimeout`; pause cancels the pending timer and
  pauses audio; play resumes with a fresh `step(i)`.
- **next** (and **prev**, M4) work in any state, set `paused`, cancel
  timers/audio, `show(i±1)` — manual reading never fights auto-advance.

## 5. Client-side prefetch (mirrors the 10-ahead window)

```
prefetch(i): for k in i+1 .. min(i+10, N-1): new Image().src = image_url(k)
             if panels[i+1]?.has_audio: new Audio(preload='auto', src=audio_url(i+1))
```

The browser cache is the client's panel buffer; repeated `Image()` for an
already-cached URL is a no-op, so the window slides forward cheaply.

## 6. Tests (`tests/test_api.py`, FastAPI `TestClient`)

- Upload fixture PDF (LLD 12) → 201, `panel_count ≥ page count`; storage
  dir contains manifest + one PNG per panel.
- Manifest endpoint: panels sorted by index 0..n−1; every `duration ≥ 3.0`
  or `audio_duration + 1.0`.
- Image endpoint returns `image/png` bytes; audio 404 for a known-silent
  panel; index `n` and bad doc_id → 404.
- Non-PDF upload → 400.
- Reader page smoke: `GET /` returns 200 HTML containing `reader`.
