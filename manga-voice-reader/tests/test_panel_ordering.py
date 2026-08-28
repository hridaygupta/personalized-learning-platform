"""LLD 06 §6 — reading-order tests (pure logic, no cv2)."""

import random

import pytest

from app.ingest.panel_detector import _drop_nested, order_panels
from app.models import PanelBox

# 2x2 grid: TL, TR, BL, BR
TL = PanelBox(0, 0, 100, 100)
TR = PanelBox(120, 0, 100, 100)
BL = PanelBox(0, 120, 100, 100)
BR = PanelBox(120, 120, 100, 100)


def test_grid_rtl():
    assert order_panels([TL, TR, BL, BR], "rtl") == [TR, TL, BR, BL]


def test_grid_ltr():
    assert order_panels([TL, TR, BL, BR], "ltr") == [TL, TR, BL, BR]


def test_vertical_jitter_stays_one_row():
    a = PanelBox(0, 0, 100, 100)
    b = PanelBox(120, 40, 100, 100)  # 60% overlap with a -> same row
    assert order_panels([a, b], "rtl") == [b, a]


def test_small_overlap_splits_rows():
    a = PanelBox(0, 0, 100, 100)
    b = PanelBox(120, 80, 100, 100)  # 20% overlap -> separate rows
    assert order_panels([a, b], "rtl") == [a, b]


def test_permutation_invariance():
    boxes = [TL, TR, BL, BR]
    expected = order_panels(boxes, "rtl")
    rng = random.Random(42)
    for _ in range(20):
        shuffled = boxes[:]
        rng.shuffle(shuffled)
        assert order_panels(shuffled, "rtl") == expected


def test_trivial_inputs():
    assert order_panels([], "rtl") == []
    assert order_panels([TL], "ltr") == [TL]


def test_invalid_direction():
    with pytest.raises(ValueError):
        order_panels([TL], "ttb")


def test_staircase_rtl():
    wide = PanelBox(0, 0, 220, 100)
    bottom_left = PanelBox(0, 120, 100, 100)
    bottom_right = PanelBox(120, 120, 100, 100)
    assert order_panels([bottom_left, wide, bottom_right], "rtl") == [
        wide, bottom_right, bottom_left,
    ]


def test_drop_nested_removes_contained_box():
    outer = PanelBox(0, 0, 200, 200)
    inner = PanelBox(10, 10, 50, 50)  # fully contained
    assert _drop_nested([outer, inner]) == [outer]


def test_drop_nested_keeps_partial_overlap():
    a = PanelBox(0, 0, 100, 100)
    b = PanelBox(70, 0, 100, 100)  # 30% of b inside a
    assert set(_drop_nested([a, b])) == {a, b}
