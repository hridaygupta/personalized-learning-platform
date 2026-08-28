"""Ingest orchestrator (LLD 13): PDF → ordered panels → text → narration.

Writes everything to <storage>/<doc_id>/ (source.pdf, manifest.json,
panels/, audio/) and returns the validated manifest.
"""

from __future__ import annotations

import logging
import uuid
from pathlib import Path
from typing import Optional

from ..models import MangaManifest, Panel
from ..narrate.text_extract import VisionReader, extract_panel_text
from ..narrate.tts import TTSEngine, default_engine, synthesize_panel_audio
from ..playback.panel_buffer import PanelWindowBuffer
from .panel_detector import detect_panels
from .pdf_render import render_pages

logger = logging.getLogger(__name__)

_UNSET = object()  # lets callers pass tts_engine=None explicitly (silent ingest)


def ingest_pdf(
    pdf_path: Path,
    storage_dir: Path,
    reading_direction: str = "rtl",
    doc_id: Optional[str] = None,
    tts_engine: "TTSEngine | None | object" = _UNSET,
    tts_engine_name: Optional[str] = None,
    tts_lang: str = "en",
    ocr_lang: str = "eng",
    vision_reader: Optional[VisionReader] = None,
) -> MangaManifest:
    import cv2
    import fitz

    # Open before writing anything so a corrupt PDF leaves no partial doc dir.
    fitz.open(pdf_path).close()

    doc_id = doc_id or uuid.uuid4().hex[:12]
    doc_dir = storage_dir / doc_id
    (doc_dir / "panels").mkdir(parents=True, exist_ok=True)
    (doc_dir / "audio").mkdir(parents=True, exist_ok=True)

    stored_pdf = doc_dir / "source.pdf"
    if pdf_path.resolve() != stored_pdf.resolve():
        stored_pdf.write_bytes(pdf_path.read_bytes())

    engine = (
        default_engine(lang=tts_lang, forced=tts_engine_name)
        if tts_engine is _UNSET
        else tts_engine
    )

    panels: list[Panel] = []
    global_index = 0
    page_total = 0

    for page_number, page_image, scale in render_pages(stored_pdf):
        page_total = page_number + 1
        boxes = detect_panels(page_image, reading_direction=reading_direction)
        logger.info("Page %d: %d panels", page_number, len(boxes))

        for order_on_page, box in enumerate(boxes):
            crop = page_image[box.y : box.y2, box.x : box.x2]
            image_rel = f"panels/panel_{global_index:05d}.png"
            cv2.imwrite(str(doc_dir / image_rel), crop)

            text = extract_panel_text(
                stored_pdf,
                page_number,
                box,
                scale,
                panel_image=crop,
                ocr_lang=ocr_lang,
                vision_reader=vision_reader,
            )
            audio_abs, duration = synthesize_panel_audio(
                text, doc_dir / f"audio/panel_{global_index:05d}", engine
            )

            panels.append(
                Panel(
                    index=global_index,
                    page=page_number,
                    order_on_page=order_on_page,
                    box=box,
                    image_path=image_rel,
                    text=text,
                    audio_path=str(audio_abs.relative_to(doc_dir)) if audio_abs else None,
                    audio_duration=duration,
                )
            )
            global_index += 1

    manifest = MangaManifest(
        doc_id=doc_id,
        source_pdf="source.pdf",
        page_count=page_total,
        reading_direction=reading_direction,
        panels=panels,
    )
    manifest.save(doc_dir / "manifest.json")
    logger.info("Ingested %s: %d pages, %d panels", doc_id, page_total, len(panels))
    return manifest


def open_panel_buffer(
    storage_dir: Path, doc_id: str, ahead: int = 10, behind: int = 10
) -> PanelWindowBuffer[Panel]:
    """Sliding-window buffer over an ingested document (LLD 13 §3)."""
    manifest = MangaManifest.load(storage_dir / doc_id / "manifest.json")
    if not manifest.panels:
        raise ValueError(f"Document {doc_id} has no panels")
    return PanelWindowBuffer(
        total_panels=manifest.panel_count,
        loader=lambda i: manifest.panels[i],
        ahead=ahead,
        behind=behind,
    )
