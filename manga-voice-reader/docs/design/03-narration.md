# L2 — Narration Subsystem (per-panel text + voice)

Derived from [L1 §1](01-architecture.md). Components specified at L3 in
[08 (text extraction)](08-lld-text-extraction.md) and [09 (TTS)](09-lld-tts.md).

**Responsibility:** for every panel produced by ingest, find the text that
belongs to that panel, store it **on the panel record** (text↔panel
association lives in the manifest, nowhere else), synthesize narration
audio for it, and record the audio duration that playback timing depends on.

## 1. Text extraction ladder (local-first, per L0 decision)

Tried in order per panel; the first rung that yields text wins:

| Rung | Method | When it works | Cost |
|---|---|---|---|
| 1 | **Embedded PDF text** — read the PDF's own text layer clipped to the panel's box (PyMuPDF, pixel box ÷ render scale → PDF points) | Digital releases and most scanlations | free, exact |
| 2 | **Tesseract OCR** on the cropped panel image (grayscale, median blur, Otsu threshold preprocessing) | Scanned pages with clean lettering | free, local |
| 3 | **Claude vision** (optional) — send the panel crop to the Claude API asking for the spoken/narrated text in reading order | Stylized manga lettering OCR can't read | needs `ANTHROPIC_API_KEY`, per-panel cost |

Rung 3 runs only when configured **and** rungs 1–2 produced nothing (or,
optionally, a low-confidence OCR result). All rungs feed one cleaning pass:
whitespace normalization and dropping pure-punctuation OCR noise lines.

**An empty result is a normal outcome**, not an error — many panels are
wordless. `panel.text = ""` is what triggers the 3-second hold rule in
playback.

## 2. Text-to-speech ladder

One `TTSEngine` interface, several implementations, selected at ingest time
(overridable with `MANGA_TTS_ENGINE`):

| Priority | Engine | Output | Needs |
|---|---|---|---|
| 1 | gTTS (Google) | mp3 | network + `gTTS` installed |
| 2 | pyttsx3 | wav | nothing (uses OS voices) |
| 3 | espeak-ng CLI | wav | espeak binary |
| — | none available | no audio | — |

`synthesize(text, out_path) → (audio_path, duration_seconds)`. Duration is
measured from the produced file (wav: frame count ÷ rate; mp3: mutagen) —
never estimated from text length — because the playback rule "advance 1 s
after the voice finishes" is anchored to real audio length.

## 3. Failure semantics (degrade, never crash)

| Condition | Result |
|---|---|
| Panel has no text | no audio file, `audio_duration = 0.0` → 3 s hold |
| No TTS engine available | same as no text, plus one startup warning |
| TTS raises for one panel | log warning, that panel becomes silent, ingest continues |
| Tesseract missing | rung 2 skipped silently (one warning) |
| Claude API error | treated as "no text found", ingest continues |

## 4. Outputs

Per panel with text: `audio/panel_<index:05d>.mp3|wav` and, on the `Panel`
record: `text`, `audio_path`, `audio_duration`. Persisted in the manifest;
narration never modifies panel order or boxes.
