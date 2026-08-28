"""Data model (LLD 05).

The manifest is the single source of truth for panel order: computed once
at ingest, persisted as JSON, validated on every save and load, and never
re-sorted downstream.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class PanelBox:
    """Panel bounding box in rendered-page pixel coordinates."""

    x: int
    y: int
    width: int
    height: int

    @property
    def x2(self) -> int:
        return self.x + self.width

    @property
    def y2(self) -> int:
        return self.y + self.height

    @property
    def area(self) -> int:
        return self.width * self.height


@dataclass
class Panel:
    """One panel, addressed by its global reading-order index."""

    index: int
    page: int
    order_on_page: int
    box: PanelBox
    image_path: str | None = None  # relative to the document dir
    text: str = ""
    audio_path: str | None = None  # relative; None == silent panel
    audio_duration: float = 0.0  # seconds; 0.0 == no audio

    @property
    def has_text(self) -> bool:
        return bool(self.text.strip())


@dataclass
class MangaManifest:
    doc_id: str
    source_pdf: str
    page_count: int
    reading_direction: str = "rtl"
    panels: list[Panel] = field(default_factory=list)

    @property
    def panel_count(self) -> int:
        return len(self.panels)

    def validate_order(self) -> None:
        """Enforce the order invariant; raise ValueError, never repair."""
        for i, panel in enumerate(self.panels):
            if panel.index != i:
                raise ValueError(
                    f"Panel order corrupted: position {i} holds index {panel.index}"
                )
            if i > 0 and panel.page < self.panels[i - 1].page:
                raise ValueError(
                    f"Panel {i} on page {panel.page} appears after page "
                    f"{self.panels[i - 1].page}"
                )

    def save(self, path: Path) -> None:
        self.validate_order()
        path.write_text(json.dumps(asdict(self), indent=2, ensure_ascii=False))

    @classmethod
    def load(cls, path: Path) -> "MangaManifest":
        raw = json.loads(path.read_text())
        panels = [
            Panel(
                index=p["index"],
                page=p["page"],
                order_on_page=p["order_on_page"],
                box=PanelBox(**p["box"]),
                image_path=p.get("image_path"),
                text=p.get("text", ""),
                audio_path=p.get("audio_path"),
                audio_duration=p.get("audio_duration", 0.0),
            )
            for p in raw["panels"]
        ]
        manifest = cls(
            doc_id=raw["doc_id"],
            source_pdf=raw["source_pdf"],
            page_count=raw["page_count"],
            reading_direction=raw.get("reading_direction", "rtl"),
            panels=panels,
        )
        manifest.validate_order()
        return manifest
