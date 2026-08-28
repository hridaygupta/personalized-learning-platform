"""PDF page rendering (LLD 06 §1)."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING, Iterator

if TYPE_CHECKING:
    import numpy as np

RENDER_DPI = 150


def render_pages(pdf_path: Path) -> Iterator[tuple[int, "np.ndarray", float]]:
    """Yield (page_number, BGR uint8 image, render_scale) in PDF order.

    Generator: one rendered page in memory at a time.
    """
    import fitz  # PyMuPDF
    import numpy as np

    scale = RENDER_DPI / 72.0
    with fitz.open(pdf_path) as doc:
        for page_number in range(doc.page_count):
            page = doc.load_page(page_number)
            pix = page.get_pixmap(matrix=fitz.Matrix(scale, scale), alpha=False)
            image = np.frombuffer(pix.samples, dtype=np.uint8).reshape(
                pix.height, pix.width, pix.n
            )
            # PyMuPDF renders RGB; OpenCV expects BGR.
            yield page_number, image[:, :, ::-1].copy(), scale


def page_count(pdf_path: Path) -> int:
    import fitz

    with fitz.open(pdf_path) as doc:
        return doc.page_count
