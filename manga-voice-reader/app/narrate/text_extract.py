"""Per-panel text extraction (LLD 08).

Ladder, first non-empty rung wins:
1. embedded PDF text layer clipped to the panel box (exact, free)
2. Tesseract OCR on the panel crop (scans)
3. Claude vision (optional, stylized lettering OCR can't read)

An empty result is a normal outcome — wordless panels drive the 3-second
hold rule downstream.
"""

from __future__ import annotations

import base64
import logging
import re
from pathlib import Path
from typing import TYPE_CHECKING, Optional, Protocol

from ..models import PanelBox

if TYPE_CHECKING:
    import numpy as np

logger = logging.getLogger(__name__)


class VisionReader(Protocol):
    def read_text(self, panel_png: bytes) -> str: ...


def extract_panel_text(
    pdf_path: Path,
    page_number: int,
    box: PanelBox,
    render_scale: float,
    panel_image: "np.ndarray | None" = None,
    ocr_lang: str = "eng",
    vision_reader: Optional[VisionReader] = None,
) -> str:
    text = extract_embedded_text(pdf_path, page_number, box, render_scale)
    if not text and panel_image is not None:
        text = ocr_panel_text(panel_image, lang=ocr_lang)
    if not text and panel_image is not None and vision_reader is not None:
        text = _clean(_vision_text(panel_image, vision_reader))
    return text


def extract_embedded_text(
    pdf_path: Path, page_number: int, box: PanelBox, render_scale: float
) -> str:
    """Read the PDF's own text layer within the panel box. The box is in
    rendered pixels; divide by render_scale to get PDF points."""
    import fitz

    rect = fitz.Rect(
        box.x / render_scale,
        box.y / render_scale,
        box.x2 / render_scale,
        box.y2 / render_scale,
    )
    with fitz.open(pdf_path) as doc:
        text = doc.load_page(page_number).get_text("text", clip=rect)
    return _clean(text)


def ocr_panel_text(panel_image: "np.ndarray", lang: str = "eng") -> str:
    """OCR the cropped panel. Returns "" when Tesseract is missing or finds
    nothing — a textless panel is a normal outcome, not an error."""
    try:
        import pytesseract
    except ImportError:
        logger.warning("pytesseract not installed; skipping OCR")
        return ""
    try:
        import cv2

        gray = cv2.cvtColor(panel_image, cv2.COLOR_BGR2GRAY)
        gray = cv2.medianBlur(gray, 3)
        _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        text = pytesseract.image_to_string(thresh, lang=lang)
    except Exception as exc:  # Tesseract binary missing, bad language pack…
        logger.warning("OCR failed: %s", exc)
        return ""
    return _clean(text)


def _vision_text(panel_image: "np.ndarray", reader: VisionReader) -> str:
    import cv2

    ok, png = cv2.imencode(".png", panel_image)
    if not ok:
        return ""
    try:
        return reader.read_text(png.tobytes())
    except Exception as exc:
        logger.warning("Vision text reading failed: %s", exc)
        return ""


class ClaudeVisionReader:
    """Reads panel text with the Claude API (LLD 08 §4).

    Constructed only when an API key is configured. Any failure degrades to
    "no text found" — the pipeline never depends on the network.
    """

    _PROMPT = (
        "Read this comic/manga panel. Return ONLY the dialogue and narration "
        "text visible in the panel, in natural reading order, as plain text. "
        "If the panel contains no readable text, return nothing at all."
    )

    def __init__(self, model: str = "claude-haiku-4-5", api_key: str | None = None):
        import anthropic

        self.model = model
        self._client = anthropic.Anthropic(api_key=api_key) if api_key else anthropic.Anthropic()

    def read_text(self, panel_png: bytes) -> str:
        response = self._client.messages.create(
            model=self.model,
            max_tokens=1024,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": "image/png",
                                "data": base64.standard_b64encode(panel_png).decode(),
                            },
                        },
                        {"type": "text", "text": self._PROMPT},
                    ],
                }
            ],
        )
        if response.stop_reason == "refusal":
            return ""
        return "".join(
            block.text for block in response.content if block.type == "text"
        )


_NOISE_LINE = re.compile(r"^[\W_]+$")


def _clean(text: str | None) -> str:
    """Normalize whitespace and drop pure-punctuation OCR noise lines."""
    if not text:
        return ""
    lines = []
    for line in text.splitlines():
        line = line.strip()
        if line and not _NOISE_LINE.match(line):
            lines.append(line)
    return " ".join(lines)
