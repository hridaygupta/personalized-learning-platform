"""LLD 13 §5 — ingest integration tests (need PyMuPDF + OpenCV)."""

import pytest

pytest.importorskip("fitz")
pytest.importorskip("cv2")

from app.ingest.pipeline import ingest_pdf, open_panel_buffer  # noqa: E402


def test_grid_ingest_order_and_files(tmp_path, grid_2x2_pdf):
    manifest = ingest_pdf(grid_2x2_pdf, tmp_path, tts_engine=None)

    assert manifest.page_count == 2
    assert manifest.panel_count == 8
    assert [p.index for p in manifest.panels] == list(range(8))
    assert [p.page for p in manifest.panels] == [0] * 4 + [1] * 4
    for panel in manifest.panels:
        assert (tmp_path / manifest.doc_id / panel.image_path).exists()
        assert panel.audio_path is None and panel.audio_duration == 0.0
    assert (tmp_path / manifest.doc_id / "manifest.json").exists()
    assert (tmp_path / manifest.doc_id / "source.pdf").exists()


def test_grid_embedded_text_association(tmp_path, grid_2x2_pdf):
    manifest = ingest_pdf(grid_2x2_pdf, tmp_path, tts_engine=None)
    texts = [p.text for p in manifest.panels]
    # Page 0 rtl order: TR, TL, BR, BL. Page 1: only TL has text.
    assert texts[0] == "P0 top right"
    assert texts[1] == "P0 top left"
    assert "P0 bottom right" in texts[2:4]
    assert "P1 top left" in texts[4:]
    # Wordless panels stay wordless (splash-rule feeders).
    assert texts.count("") >= 3


def test_splash_fallback_whole_page(tmp_path, splash_pdf):
    manifest = ingest_pdf(splash_pdf, tmp_path, tts_engine=None)
    assert manifest.panel_count >= 1
    assert manifest.panels[0].page == 0


def test_mixed_staircase_and_blank_page(tmp_path, mixed_pdf):
    manifest = ingest_pdf(mixed_pdf, tmp_path, tts_engine=None)
    page0 = [p for p in manifest.panels if p.page == 0]
    page1 = [p for p in manifest.panels if p.page == 1]
    assert len(page0) == 3
    assert page0[0].text == "Wide top panel"  # wide panel reads first
    assert len(page1) == 1  # blank page -> whole-page fallback panel
    assert not page1[0].has_text


def test_ingest_determinism(tmp_path, grid_2x2_pdf):
    m1 = ingest_pdf(grid_2x2_pdf, tmp_path, tts_engine=None, doc_id="a")
    m2 = ingest_pdf(grid_2x2_pdf, tmp_path, tts_engine=None, doc_id="b")
    assert [(p.page, p.box, p.text) for p in m1.panels] == [
        (p.page, p.box, p.text) for p in m2.panels
    ]


def test_open_panel_buffer_walks_in_order(tmp_path, grid_2x2_pdf):
    manifest = ingest_pdf(grid_2x2_pdf, tmp_path, tts_engine=None)
    buffer = open_panel_buffer(tmp_path, manifest.doc_id, ahead=2, behind=1)
    visited = [buffer.current().index]
    while not buffer.at_end:
        visited.append(buffer.advance().index)
        assert len(buffer.loaded_indices) <= 4
    assert visited == list(range(8))


def test_ingest_with_stub_tts(tmp_path, grid_2x2_pdf):
    import wave

    from app.narrate.tts import TTSEngine

    class OneSecondEngine(TTSEngine):
        def available(self):
            return True

        def synthesize(self, text, out_path):
            out_path = out_path.with_suffix(".wav")
            with wave.open(str(out_path), "wb") as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(8000)
                w.writeframes(b"\x00\x00" * 8000)
            return out_path, 1.0

    manifest = ingest_pdf(grid_2x2_pdf, tmp_path, tts_engine=OneSecondEngine())
    for panel in manifest.panels:
        if panel.has_text:
            assert panel.audio_duration == 1.0
            assert (tmp_path / manifest.doc_id / panel.audio_path).exists()
        else:
            assert panel.audio_path is None


def test_corrupt_pdf_writes_nothing(tmp_path):
    bad = tmp_path / "bad.pdf"
    bad.write_bytes(b"%PDF-not really")
    with pytest.raises(Exception):
        ingest_pdf(bad, tmp_path / "storage", tts_engine=None)
    assert not (tmp_path / "storage").exists()
