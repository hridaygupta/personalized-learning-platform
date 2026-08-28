"""LLD 07 §6 — sliding-window buffer tests."""

import pytest

from app.playback.panel_buffer import PanelWindowBuffer


class RecordingLoader:
    def __init__(self):
        self.calls = []

    def __call__(self, index):
        self.calls.append(index)
        return index


def make_buffer(total=100, ahead=10, behind=10):
    loader = RecordingLoader()
    return PanelWindowBuffer(total, loader, ahead=ahead, behind=behind), loader


def test_initial_window():
    buf, loader = make_buffer()
    assert buf.cursor == 0
    assert buf.loaded_indices == list(range(0, 11))
    assert loader.calls == list(range(0, 11))


def test_advance_loads_one_evicts_out_of_window():
    buf, loader = make_buffer()
    buf.advance()
    assert buf.cursor == 1
    assert buf.loaded_indices == list(range(0, 12))
    assert loader.calls == list(range(0, 12))  # exactly one new load

    for _ in range(29):
        buf.advance()
    assert buf.cursor == 30
    assert buf.loaded_indices == list(range(20, 41))


def test_window_residency_bound_during_full_walk():
    buf, loader = make_buffer()
    visited = [buf.current()]
    while not buf.at_end:
        visited.append(buf.advance())
        assert len(buf.loaded_indices) <= 21
    assert visited == list(range(100))
    # Every index loaded exactly once on a pure forward walk.
    assert sorted(loader.calls) == list(range(100))


def test_retreat():
    buf, _ = make_buffer()
    for _ in range(5):
        buf.advance()
    assert buf.retreat() == 4
    assert buf.cursor == 4


def test_retreat_at_start_raises():
    buf, _ = make_buffer()
    with pytest.raises(IndexError):
        buf.retreat()


def test_advance_at_end_raises():
    buf, _ = make_buffer(total=2)
    buf.advance()
    with pytest.raises(IndexError):
        buf.advance()


def test_seek_rebuilds_window():
    buf, _ = make_buffer()
    buf.seek(50)
    assert buf.loaded_indices == list(range(40, 61))
    with pytest.raises(IndexError):
        buf.seek(100)


def test_peek_never_loads():
    buf, loader = make_buffer()
    calls_before = len(loader.calls)
    assert buf.peek(1) == 1
    assert buf.peek(-1) is None  # outside document
    assert buf.peek(15) is None  # outside window
    assert len(loader.calls) == calls_before


def test_document_shorter_than_window():
    buf, _ = make_buffer(total=5)
    assert buf.loaded_indices == list(range(5))
    assert buf.at_start and not buf.at_end


def test_constructor_validation():
    for kwargs in ({"total": 0}, {"ahead": 0}, {"behind": -1}):
        with pytest.raises(ValueError):
            make_buffer(**kwargs)
