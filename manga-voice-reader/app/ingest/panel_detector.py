"""Panel detection and reading-order assignment (LLD 06).

``order_panels`` is a pure, deterministic function over bounding boxes;
``detect_panels`` is the OpenCV detection pipeline that feeds it.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, List, Sequence

from ..models import PanelBox

if TYPE_CHECKING:
    import numpy as np

MIN_PANEL_PAGE_FRACTION = 0.02  # smaller regions are noise, not panels
ROW_OVERLAP_RATIO = 0.4  # vertical overlap to share a reading row
NESTED_CONTAINMENT = 0.85  # containment above this = inner artwork
PAGE_BORDER_FRACTION = 0.95  # a box this large next to others = page frame
THRESHOLD_LEVEL = 235  # near-white page background cutoff


def order_panels(
    boxes: Sequence[PanelBox], reading_direction: str = "rtl"
) -> List[PanelBox]:
    """Sort boxes into reading order: rows top-to-bottom, panels
    right-to-left ("rtl", manga) or left-to-right ("ltr") within a row.

    Deterministic and permutation-invariant: input is canonicalized and
    ties break on exact coordinates.
    """
    if reading_direction not in ("rtl", "ltr"):
        raise ValueError(
            f"reading_direction must be 'rtl' or 'ltr', got {reading_direction!r}"
        )

    canonical = sorted(boxes, key=lambda b: (b.y, b.x, b.width, b.height))
    rows: List[List[PanelBox]] = []
    for box in canonical:
        for row in rows:
            if _same_row(box, row):
                row.append(box)
                break
        else:
            rows.append([box])

    rows.sort(key=lambda row: min(b.y for b in row))
    ordered: List[PanelBox] = []
    for row in rows:
        if reading_direction == "rtl":
            row.sort(key=lambda b: (-b.x2, b.y))
        else:
            row.sort(key=lambda b: (b.x, b.y))
        ordered.extend(row)
    return ordered


def _same_row(box: PanelBox, row: List[PanelBox]) -> bool:
    for other in row:
        overlap = min(box.y2, other.y2) - max(box.y, other.y)
        if overlap > 0 and overlap / min(box.height, other.height) >= ROW_OVERLAP_RATIO:
            return True
    return False


def detect_panels(
    page_image: "np.ndarray", reading_direction: str = "rtl"
) -> List[PanelBox]:
    """Detect panel boxes on a rendered page and return them in reading
    order. Every page yields at least one panel (whole-page fallback), so
    the global order never has gaps."""
    import cv2
    import numpy as np

    height, width = page_image.shape[:2]
    page_area = width * height

    gray = cv2.cvtColor(page_image, cv2.COLOR_BGR2GRAY)
    _, binary = cv2.threshold(gray, THRESHOLD_LEVEL, 255, cv2.THRESH_BINARY_INV)
    closed = cv2.morphologyEx(
        binary, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8), iterations=2
    )
    contours, _ = cv2.findContours(closed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    boxes: List[PanelBox] = []
    for contour in contours:
        x, y, w, h = cv2.boundingRect(contour)
        if w * h >= page_area * MIN_PANEL_PAGE_FRACTION:
            boxes.append(PanelBox(x=int(x), y=int(y), width=int(w), height=int(h)))

    boxes = _drop_nested(boxes)
    if len(boxes) > 1:
        boxes = [b for b in boxes if b.area < page_area * PAGE_BORDER_FRACTION] or boxes
    if not boxes:
        boxes = [PanelBox(x=0, y=0, width=width, height=height)]

    return order_panels(boxes, reading_direction)


def _drop_nested(boxes: List[PanelBox]) -> List[PanelBox]:
    """Remove boxes almost fully contained in a larger kept box."""
    kept: List[PanelBox] = []
    for box in sorted(boxes, key=lambda b: -b.area):
        for outer in kept:
            ix = max(0, min(box.x2, outer.x2) - max(box.x, outer.x))
            iy = max(0, min(box.y2, outer.y2) - max(box.y, outer.y))
            if box.area > 0 and (ix * iy) / box.area > NESTED_CONTAINMENT:
                break
        else:
            kept.append(box)
    return kept
