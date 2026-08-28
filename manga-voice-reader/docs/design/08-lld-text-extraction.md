# L3 LLD — Text Extraction (`app/narrate/text_extract.py`)

Parent: [03-narration §1](03-narration.md). Heavy imports (`fitz`, `cv2`,
`pytesseract`, `anthropic`) are function-local so the module imports clean.

## 1. Entry point

```python
def extract_panel_text(
    pdf_path: Path, page_number: int, box: PanelBox, render_scale: float,
    panel_image: np.ndarray | None = None,     # BGR crop; enables OCR/vision rungs
    ocr_lang: str = "eng",
    vision_reader: VisionReader | None = None, # rung 3 adapter, None = disabled
) -> str
```

Ladder: `embedded → (if empty) ocr → (if empty and vision_reader) vision`.
Every rung's raw output passes through `_clean()` (§5). Returns `""` for a
wordless panel — never `None`, never raises for "no text".

## 2. Rung 1 — `extract_embedded_text(pdf_path, page_number, box, render_scale) -> str`

- Coordinate conversion: the box is in 150-DPI pixels; PDF text lives in
  72-pt space ⇒ `rect = fitz.Rect(box.x/s, box.y/s, box.x2/s, box.y2/s)`
  with `s = render_scale`.
- `page.get_text("text", clip=rect)` — PyMuPDF clips words whose bbox
  intersects the rect; slight over-capture at panel borders is accepted
  (panels rarely share a speech bubble).

## 3. Rung 2 — `ocr_panel_text(panel_image, lang="eng") -> str`

Preprocess (helps Tesseract on screentone): grayscale → `medianBlur(3)` →
Otsu binary threshold → `pytesseract.image_to_string(thresh, lang=lang)`.

Failure handling: `ImportError` (pytesseract absent) or any Tesseract
runtime error (binary missing, bad language pack) → log one warning,
return `""`.

## 4. Rung 3 — `VisionReader` protocol (optional Claude adapter)

```python
class VisionReader(Protocol):
    def read_text(self, panel_png: bytes) -> str: ...

class ClaudeVisionReader:
    def __init__(self, model: str = "claude-haiku-4-5", api_key: str | None = None)
```

- Constructed by the pipeline only when `ANTHROPIC_API_KEY` is set.
- Sends the panel crop (PNG, base64) with a fixed instruction: *return only
  the dialogue/narration text visible in this comic panel, in reading
  order; return an empty response if there is none* — output used verbatim
  as rung output (then cleaned).
- Any API error → warning + `""` (L2 03 §3). One retry max, then give up.
- A cheap/fast model is the default; model id is a constructor arg, not
  hardcoded elsewhere.

## 5. `_clean(text) -> str`

- Split lines; strip each; drop empty lines and lines matching
  `^[\W_]+$` (pure punctuation/symbols — classic OCR noise).
- Join surviving lines with single spaces (TTS reads one flowing utterance).

## 6. Unit tests (`tests/test_text_clean.py` + fixture-based)

- `_clean`: `" Hi!\n\n--- \n|| \nBye. "` → `"Hi! Bye."`; empty/whitespace →
  `""`; unicode (Japanese) preserved.
- Coordinate conversion: box (150, 300, 150, 150) at scale 2.083 → rect
  (72, 144, 144, 216) within float tolerance.
- Embedded extraction against a generated fixture PDF (LLD 12) with known
  text at known coordinates: correct panel gets its string, others `""`.
- Ladder short-circuit: stub rungs; when embedded returns text, OCR/vision
  stubs must not be called.
- `ClaudeVisionReader` with a mocked client: API exception → `""`.
