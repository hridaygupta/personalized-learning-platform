# L3 LLD — Panel Detection & Ordering (`app/ingest/pdf_render.py`, `app/ingest/panel_detector.py`)

Parent: [02-ingest](02-ingest.md). Owns constants: `RENDER_DPI = 150`,
`MIN_PANEL_PAGE_FRACTION = 0.02`, `ROW_OVERLAP_RATIO = 0.4`,
`NESTED_CONTAINMENT = 0.85`, `PAGE_BORDER_FRACTION = 0.95`, default
`reading_direction = "rtl"`.

## 1. `pdf_render.render_pages`

```python
def render_pages(pdf_path: Path) -> Iterator[tuple[int, np.ndarray, float]]:
    """Yield (page_number, BGR uint8 array, render_scale) in PDF order."""
```

- `render_scale = RENDER_DPI / 72.0` (PyMuPDF works in 72-pt units).
- `fitz.open` → per page `get_pixmap(matrix=Matrix(scale, scale), alpha=False)`
  → `np.frombuffer(...).reshape(h, w, n)` → RGB→BGR (`image[:, :, ::-1].copy()`).
- Generator (one page in memory at a time — L2 §5). Also expose
  `page_count(pdf_path) -> int`.
- Errors: corrupt/encrypted PDF raises at `fitz.open`; the API layer maps
  it to HTTP 400. No partial documents are ever written.

## 2. `panel_detector.order_panels` — pure, deterministic

```python
def order_panels(boxes: Sequence[PanelBox], reading_direction: str = "rtl") -> list[PanelBox]
```

Algorithm:
1. Validate direction ∈ {"rtl","ltr"} else `ValueError`.
2. **Canonicalize input order**: sort boxes by `(y, x, width, height)` —
   this is what makes the result independent of detector output order.
3. **Row clustering** (greedy): for each box, join the first existing row
   containing any member whose vertical overlap with the box is
   ≥ `ROW_OVERLAP_RATIO` × min(two heights); else start a new row.
   `overlap = min(a.y2, b.y2) − max(a.y, b.y)` (≤0 ⇒ none).
4. Sort rows by their topmost member's `y`.
5. Within each row: `rtl` → sort by `(−x2, y)`; `ltr` → sort by `(x, y)`.
6. Concatenate rows.

Properties to preserve (tests pin them): permutation-invariant;
total (every input box appears exactly once); stable under exact ties.

## 3. `panel_detector.detect_panels`

```python
def detect_panels(page_image: np.ndarray, reading_direction: str = "rtl") -> list[PanelBox]
```

Pipeline (OpenCV, per L2 §2):
```
gray  = cvtColor(BGR2GRAY)
_, bin = threshold(gray, 235, 255, THRESH_BINARY_INV)
closed = morphologyEx(bin, MORPH_CLOSE, ones((5,5)), iterations=2)
contours, _ = findContours(closed, RETR_EXTERNAL, CHAIN_APPROX_SIMPLE)
boxes = [boundingRect(c) for c in contours if area >= page_area * MIN_PANEL_PAGE_FRACTION]
boxes = drop_nested(boxes)                      # §4
if len(boxes) > 1:
    boxes = [b for b in boxes if b.area < page_area * PAGE_BORDER_FRACTION] or boxes
if not boxes:
    boxes = [PanelBox(0, 0, page_w, page_h)]    # whole-page fallback
return order_panels(boxes, reading_direction)
```

Threshold 235 (not Otsu): pages are near-white; a fixed high threshold
keeps light screentone inside panels from splitting frames. Tunable later
behind these constants without touching callers.

## 4. `_drop_nested(boxes) -> list[PanelBox]`

Sort by area descending; keep a box unless intersection-with-an-already-kept
box ÷ its own area > `NESTED_CONTAINMENT` (0.85). Removes artwork rectangles
detected inside a panel while keeping genuinely overlapping panels
(diagonal manga layouts overlap far less than 85%).

## 5. Edge cases

| Case | Behavior |
|---|---|
| Full-bleed splash page (no frames) | fallback single whole-page panel |
| Page border detected as a contour | removed by the ≥95%-area filter when real panels exist |
| Tall panel spanning two visual rows | joins the row it overlaps ≥40% with; otherwise forms its own row — acceptable, order stays deterministic |
| Rotated/landscape page | boxes are axis-aligned; ordering logic is unchanged |
| Blank page | threshold yields nothing → whole-page fallback, panel with no text → 3 s hold |

## 6. Unit tests (`tests/test_panel_ordering.py`)

Pure-logic, no cv2 needed (construct `PanelBox` values by hand):
- 2×2 grid, rtl: expect TR, TL, BR, BL. Same grid, ltr: TL, TR, BL, BR.
- Row with slight vertical jitter (overlap ≥40%) stays one row; overlap
  <40% splits rows.
- Permutation invariance: shuffle input 20×, identical output each time.
- Single box → itself; empty input → empty output.
- `_drop_nested`: inner 90%-contained box removed; 30%-overlapping
  neighbors both kept.
- Manga staircase layout (wide top panel, two bottom panels): wide, then
  bottom-right, then bottom-left under rtl.
