"""Generated PDF fixtures (LLD 12 §2). Deterministic, built at session scope."""

from __future__ import annotations

from pathlib import Path

import pytest

# A5-ish page in PDF points.
PAGE_W, PAGE_H = 500, 700
MARGIN = 30
GAP = 20

# grid_2x2.pdf: known texts keyed by (page, row, col). col 0 = left.
GRID_TEXTS = {
    (0, 0, 1): "P0 top right",
    (0, 0, 0): "P0 top left",
    (0, 1, 1): "P0 bottom right",
    (1, 0, 0): "P1 top left",
}


def _draw_panel(page, rect, text=None):
    import fitz

    page.draw_rect(rect, color=(0, 0, 0), width=3)
    if text:
        page.insert_textbox(
            fitz.Rect(rect.x0 + 10, rect.y0 + 10, rect.x1 - 10, rect.y1 - 10),
            text,
            fontsize=16,
        )


def _grid_rect(row, col):
    import fitz

    w = (PAGE_W - 2 * MARGIN - GAP) / 2
    h = (PAGE_H - 2 * MARGIN - GAP) / 2
    x0 = MARGIN + col * (w + GAP)
    y0 = MARGIN + row * (h + GAP)
    return fitz.Rect(x0, y0, x0 + w, y0 + h)


@pytest.fixture(scope="session")
def fixtures_dir(tmp_path_factory) -> Path:
    return tmp_path_factory.mktemp("fixtures")


@pytest.fixture(scope="session")
def grid_2x2_pdf(fixtures_dir) -> Path:
    """2 pages x 4 panels in a 2x2 grid, some with a real text layer."""
    import fitz

    doc = fitz.open()
    for page_number in range(2):
        page = doc.new_page(width=PAGE_W, height=PAGE_H)
        for row in range(2):
            for col in range(2):
                _draw_panel(
                    page, _grid_rect(row, col), GRID_TEXTS.get((page_number, row, col))
                )
    path = fixtures_dir / "grid_2x2.pdf"
    doc.save(path)
    doc.close()
    return path


@pytest.fixture(scope="session")
def splash_pdf(fixtures_dir) -> Path:
    """1 borderless page -> whole-page fallback panel."""
    import fitz

    doc = fitz.open()
    page = doc.new_page(width=PAGE_W, height=PAGE_H)
    page.insert_text((60, 350), "SPLASH", fontsize=40)
    path = fixtures_dir / "splash.pdf"
    doc.save(path)
    doc.close()
    return path


@pytest.fixture(scope="session")
def mixed_pdf(fixtures_dir) -> Path:
    """Page 0: wide top panel + two bottom panels (staircase). Page 1: blank."""
    import fitz

    doc = fitz.open()
    page = doc.new_page(width=PAGE_W, height=PAGE_H)
    half_h = (PAGE_H - 2 * MARGIN - GAP) / 2
    wide = fitz.Rect(MARGIN, MARGIN, PAGE_W - MARGIN, MARGIN + half_h)
    _draw_panel(page, wide, "Wide top panel")
    for col in range(2):
        w = (PAGE_W - 2 * MARGIN - GAP) / 2
        x0 = MARGIN + col * (w + GAP)
        _draw_panel(page, fitz.Rect(x0, MARGIN + half_h + GAP, x0 + w, PAGE_H - MARGIN))
    doc.new_page(width=PAGE_W, height=PAGE_H)  # blank page
    path = fixtures_dir / "mixed.pdf"
    doc.save(path)
    doc.close()
    return path
