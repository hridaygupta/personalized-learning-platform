# L2 — Ingest Subsystem (PDF → ordered panels)

Derived from [L1 §1, §2](01-architecture.md). Components specified at L3 in
[05 (data model)](05-lld-data-model.md) and
[06 (detection & ordering)](06-lld-panel-detection.md).

**Responsibility:** given an uploaded PDF, produce for every page a set of
panel bounding boxes, crop each panel to an image file, and assign every
panel a **global reading-order index** that is persisted in the manifest and
never changes afterwards.

## 1. Page rendering

- PyMuPDF opens the PDF and renders each page at **150 DPI** (L1 §5) to an
  RGB array, converted to BGR for OpenCV.
- Pages are processed strictly in PDF order (page 0, 1, 2, …), which fixes
  the first level of the global order.
- The render scale (pixels per PDF point) is kept per page — the narration
  stage needs it to map panel pixel boxes back to PDF coordinates for
  embedded-text lookup.

## 2. Panel detection strategy

Classical CV, no ML, runs on any laptop (L0 §5):

1. Grayscale → inverse threshold (panels are dark line-art frames on a
   light page) → morphological close to seal gaps in panel borders.
2. External contours → bounding rectangles.
3. Filters, in order:
   - drop regions smaller than **2% of the page area** (speech bubbles,
     marks, noise);
   - drop boxes ≥85%-contained inside a larger kept box (artwork inside a
     panel);
   - if more than one box remains, drop any box covering ≥95% of the page
     (that is the page border, not a panel).
4. **Fallback:** if nothing survives, the whole page becomes one panel.
   Every page therefore yields ≥1 panel and the global order has no gaps —
   full-bleed splash pages and unframed art still work.

Detection quality is a tuning concern, not a correctness one: wrong boxes
produce awkward crops, but the pipeline never crashes and order stays valid.

## 3. Reading order

Ordering is a **pure function over bounding boxes** (no image data), so it
is unit-testable and deterministic — the same boxes always produce the same
order, regardless of detection output order (exact-coordinate tie-breaking).

- Panels are clustered into **rows**: two boxes share a row when their
  vertical overlap is ≥40% of the shorter box's height.
- Rows are read **top to bottom**.
- Within a row: **right to left** for `reading_direction="rtl"` (manga
  default), left to right for `"ltr"` (western comics). The direction is a
  per-document setting chosen at upload and stored in the manifest.

Global index assignment: iterate pages in order; within each page, panels
in the row order above; assign `index = 0, 1, 2, …` monotonically across
the whole document. Both `index` (global) and `order_on_page` are stored on
each panel.

## 4. Outputs and invariant

For each panel: a cropped PNG in `panels/panel_<index:05d>.png` plus a
`Panel` record (LLD 05) in the manifest. The manifest enforces on save/load:
`panels[i].index == i` for all i, and page numbers never decrease along the
list. Any violation raises immediately — order corruption is a hard error,
never silently repaired.

## 5. Memory discipline

Ingest holds **one rendered page at a time** (pages are streamed from a
generator, crops written to disk immediately). At reading time, panel
images are loaded through the sliding-window buffer (L2: [04](04-playback.md)),
never all at once.
