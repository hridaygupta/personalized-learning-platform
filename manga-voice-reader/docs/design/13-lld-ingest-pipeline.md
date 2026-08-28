# L3 LLD — Ingest Pipeline Orchestrator (`app/ingest/pipeline.py`)

Parent: [02-ingest](02-ingest.md), [03-narration](03-narration.md). This is
the one component that touches every subsystem: it runs stages 1 and 2 for
an uploaded PDF and persists the manifest that playback consumes.

## 1. Entry point

```python
def ingest_pdf(
    pdf_path: Path,                      # the uploaded file (temp location)
    storage_dir: Path,                   # MANGA_STORAGE_DIR
    reading_direction: str = "rtl",
    doc_id: str | None = None,           # default: uuid4().hex[:12]
    tts_engine: TTSEngine | None | object = _UNSET,  # _UNSET -> default_engine()
    tts_lang: str = "en",
    ocr_lang: str = "eng",
    vision_reader: VisionReader | None = None,
) -> MangaManifest
```

`tts_engine` uses a sentinel so tests can pass `None` explicitly (silent
ingest) while the default path auto-selects an engine (LLD 09 §3).

## 2. Pseudocode

```
doc_dir = storage_dir/doc_id ; mkdir doc_dir/panels, doc_dir/audio
copy pdf_path -> doc_dir/source.pdf          # keep the original verbatim
engine = default_engine(tts_lang) if tts_engine is _UNSET else tts_engine

panels = [] ; global_index = 0 ; page_total = 0
for (page_number, page_image, scale) in render_pages(doc_dir/source.pdf):   # LLD 06 §1
    page_total = page_number + 1
    boxes = detect_panels(page_image, reading_direction)                    # LLD 06 §3
    for order_on_page, box in enumerate(boxes):
        crop = page_image[box.y : box.y2, box.x : box.x2]
        image_rel = f"panels/panel_{global_index:05d}.png"
        cv2.imwrite(doc_dir/image_rel, crop)

        text = extract_panel_text(doc_dir/source.pdf, page_number, box,     # LLD 08 §1
                                  scale, panel_image=crop,
                                  ocr_lang=ocr_lang, vision_reader=vision_reader)
        audio_abs, duration = synthesize_panel_audio(                        # LLD 09 §4
                                  text, doc_dir/f"audio/panel_{global_index:05d}", engine)
        audio_rel = relpath(audio_abs, doc_dir) if audio_abs else None

        panels.append(Panel(index=global_index, page=page_number,
                            order_on_page=order_on_page, box=box,
                            image_path=image_rel, text=text,
                            audio_path=audio_rel, audio_duration=duration))
        global_index += 1

manifest = MangaManifest(doc_id, "source.pdf", page_total, reading_direction, panels)
manifest.save(doc_dir/"manifest.json")       # validates the order invariant (LLD 05 §3)
return manifest
```

Order guarantee: `global_index` increments monotonically inside the
page-by-page, ordered-boxes double loop — the manifest order is exactly
render order × reading order, and `save()` re-verifies it.

## 3. `open_panel_buffer(storage_dir, doc_id, ahead=10, behind=10) -> PanelWindowBuffer[Panel]`

```
manifest = MangaManifest.load(storage_dir/doc_id/"manifest.json")
loader   = lambda i: manifest.panels[i]
return PanelWindowBuffer(manifest.panel_count, loader, ahead, behind)
```

Used by headless playback (`MangaPlayer`) and tests. The HTTP API reads
the manifest directly (client holds the cursor, LLD 11 §2).

## 4. Failure semantics

| Failure | Effect |
|---|---|
| Corrupt/unopenable PDF | raises before any file is written (render_pages opens first — write doc_dir only after a successful open) |
| One panel's OCR/TTS fails | that panel degrades (no text / no audio); ingest continues (L2 03 §3) |
| Disk full / write error | propagates; partially-written doc_dir may remain and is safe to delete by id |
| Zero pages | manifest with `page_count=0`, empty panel list; API reports it; playback refuses to open (buffer requires ≥1 panel) |

## 5. Tests (integration tier, LLD 12)

- Ingest `grid_2x2.pdf` with `tts_engine=None`: 8 panels; indices 0..7;
  pages `[0]*4 + [1]*4`; every `image_path` exists on disk; texts match the
  fixture's known strings; `audio_path is None` everywhere.
- Ingest with a stub engine returning 1-second wavs: panels with text get
  `audio_duration == 1.0` and an existing file; wordless panels stay silent.
- `open_panel_buffer` walks all 8 panels in order; window residency bounds
  hold (LLD 07 invariants).
- Re-ingesting the same PDF under a new doc_id yields an identical panel
  order (determinism end to end).
