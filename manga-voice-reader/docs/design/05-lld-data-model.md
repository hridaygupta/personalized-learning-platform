# L3 LLD — Data Model (`app/models.py`)

Parent: [02-ingest §4](02-ingest.md) · Imports: stdlib only (`dataclasses`,
`json`, `pathlib`). This module is the bottom of the dependency graph.

## 1. `PanelBox` — frozen dataclass

Bounding box in **rendered-page pixel coordinates** (150 DPI image space).

```python
@dataclass(frozen=True)
class PanelBox:
    x: int; y: int; width: int; height: int

    @property x2(self) -> int:        # x + width
    @property y2(self) -> int:        # y + height
    @property area(self) -> int:      # width * height
```

Frozen ⇒ hashable ⇒ safe as a value in ordering functions. `width`,
`height` are always ≥1 (detector guarantees; constructor does not validate).

## 2. `Panel` — mutable dataclass

```python
@dataclass
class Panel:
    index: int            # GLOBAL reading-order index, 0-based, immutable in practice
    page: int             # 0-based source page
    order_on_page: int    # 0-based position within the page's reading order
    box: PanelBox
    image_path: str | None = None    # relative to the document dir, e.g. "panels/panel_00042.png"
    text: str = ""                   # narration text; "" == wordless panel
    audio_path: str | None = None    # relative path; None when panel is silent
    audio_duration: float = 0.0      # seconds; 0.0 == no audio

    @property
    def has_text(self) -> bool:      # bool(self.text.strip())
```

`image_path`/`audio_path` are **relative** to the document directory so the
storage folder can be moved or the manifest served to clients without
leaking absolute paths.

## 3. `MangaManifest` — dataclass

```python
@dataclass
class MangaManifest:
    doc_id: str                      # 12 hex chars (uuid4().hex[:12])
    source_pdf: str                  # "source.pdf" (relative)
    page_count: int
    reading_direction: str = "rtl"   # "rtl" | "ltr"
    panels: list[Panel] = field(default_factory=list)

    @property panel_count(self) -> int
    def validate_order(self) -> None
    def save(self, path: Path) -> None          # validate_order() then write JSON
    @classmethod
    def load(cls, path: Path) -> "MangaManifest" # parse then validate_order()
```

### `validate_order()` — the order invariant

Raises `ValueError` (never repairs) when either fails:
1. `panels[i].index != i` for any `i` — list position must equal global index;
2. `panels[i].page < panels[i-1].page` — pages never go backwards.

Called on every save **and** load, so a corrupted manifest is caught at the
boundary, before any playback uses it.

## 4. `manifest.json` schema

```json
{
  "doc_id": "a1b2c3d4e5f6",
  "source_pdf": "source.pdf",
  "page_count": 32,
  "reading_direction": "rtl",
  "panels": [
    {
      "index": 0, "page": 0, "order_on_page": 0,
      "box": {"x": 610, "y": 40, "width": 520, "height": 400},
      "image_path": "panels/panel_00000.png",
      "text": "It was raining that day.",
      "audio_path": "audio/panel_00000.mp3",
      "audio_duration": 2.87
    }
  ]
}
```

Serialization: `dataclasses.asdict` → `json.dumps(indent=2)`. Loading
tolerates missing optional fields (`text` → `""`, `audio_path` → `None`,
`audio_duration` → `0.0`, `reading_direction` → `"rtl"`) for forward
compatibility.

## 5. Unit tests (`tests/test_models.py`)

- Round-trip: build manifest → save → load → equal field-by-field.
- `validate_order` rejects: swapped indices; a gap (`0,2,3`); a panel list
  whose pages go `0,1,0`.
- `Panel.has_text` false for `""` and `"   "`, true for real text.
- Loading a manifest missing optional fields fills the defaults above.
