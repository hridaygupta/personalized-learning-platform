"""LLD 05 §5 — data model tests."""

import json

import pytest

from app.models import MangaManifest, Panel, PanelBox


def make_panel(index, page=0, text=""):
    return Panel(
        index=index,
        page=page,
        order_on_page=index,
        box=PanelBox(0, 0, 10, 10),
        text=text,
    )


def test_manifest_round_trip(tmp_path):
    manifest = MangaManifest(
        doc_id="abc123",
        source_pdf="source.pdf",
        page_count=1,
        panels=[make_panel(0, text="hello"), make_panel(1)],
    )
    path = tmp_path / "manifest.json"
    manifest.save(path)
    loaded = MangaManifest.load(path)
    assert loaded == manifest


def test_validate_order_rejects_swapped_indices(tmp_path):
    manifest = MangaManifest(
        doc_id="x", source_pdf="s", page_count=1,
        panels=[make_panel(1), make_panel(0)],
    )
    with pytest.raises(ValueError, match="order corrupted"):
        manifest.save(tmp_path / "m.json")


def test_validate_order_rejects_gap():
    manifest = MangaManifest(
        doc_id="x", source_pdf="s", page_count=1,
        panels=[make_panel(0), make_panel(2)],
    )
    with pytest.raises(ValueError):
        manifest.validate_order()


def test_validate_order_rejects_backwards_pages():
    panels = [make_panel(0, page=0), make_panel(1, page=1), make_panel(2, page=0)]
    manifest = MangaManifest(doc_id="x", source_pdf="s", page_count=2, panels=panels)
    with pytest.raises(ValueError):
        manifest.validate_order()


def test_has_text():
    assert not make_panel(0, text="").has_text
    assert not make_panel(0, text="   ").has_text
    assert make_panel(0, text="hi").has_text


def test_load_fills_missing_optional_fields(tmp_path):
    raw = {
        "doc_id": "d", "source_pdf": "s", "page_count": 1,
        "panels": [{
            "index": 0, "page": 0, "order_on_page": 0,
            "box": {"x": 0, "y": 0, "width": 5, "height": 5},
        }],
    }
    path = tmp_path / "m.json"
    path.write_text(json.dumps(raw))
    loaded = MangaManifest.load(path)
    panel = loaded.panels[0]
    assert panel.text == "" and panel.audio_path is None
    assert panel.audio_duration == 0.0 and loaded.reading_direction == "rtl"
