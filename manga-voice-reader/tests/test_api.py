"""LLD 11 §6 — API tests via FastAPI TestClient."""

import pytest

pytest.importorskip("fitz")
pytest.importorskip("cv2")
pytest.importorskip("fastapi")

from fastapi.testclient import TestClient  # noqa: E402

import app.api as api_module  # noqa: E402
from app.api import app  # noqa: E402
from app.config import settings  # noqa: E402


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "storage_dir", tmp_path)
    monkeypatch.setattr(settings, "tts_engine", "none")
    monkeypatch.setattr(settings, "anthropic_api_key", None)
    monkeypatch.setattr(api_module, "_manifests", {})
    return TestClient(app)


def upload(client, pdf_path, direction="rtl"):
    with open(pdf_path, "rb") as f:
        return client.post(
            "/api/documents",
            files={"file": ("test.pdf", f, "application/pdf")},
            data={"reading_direction": direction},
        )


def test_upload_and_manifest(client, grid_2x2_pdf):
    res = upload(client, grid_2x2_pdf)
    assert res.status_code == 201, res.text
    body = res.json()
    assert body["panel_count"] == 8 and body["page_count"] == 2

    doc = client.get(f"/api/documents/{body['doc_id']}").json()
    assert [p["index"] for p in doc["panels"]] == list(range(8))
    for p in doc["panels"]:
        # No TTS in tests -> every panel uses the 3s hold duration.
        assert p["duration"] == 3.0
        assert p["has_audio"] is False


def test_panel_image_and_missing_audio(client, grid_2x2_pdf):
    doc_id = upload(client, grid_2x2_pdf).json()["doc_id"]
    img = client.get(f"/api/documents/{doc_id}/panels/0/image")
    assert img.status_code == 200
    assert img.headers["content-type"] == "image/png"
    assert client.get(f"/api/documents/{doc_id}/panels/0/audio").status_code == 404


def test_not_found_cases(client, grid_2x2_pdf):
    assert client.get("/api/documents/nope").status_code == 404
    doc_id = upload(client, grid_2x2_pdf).json()["doc_id"]
    assert client.get(f"/api/documents/{doc_id}/panels/999").status_code == 404


def test_non_pdf_rejected(client, tmp_path):
    junk = tmp_path / "x.pdf"
    junk.write_bytes(b"not a pdf")
    assert upload(client, junk).status_code == 400


def test_bad_direction_rejected(client, grid_2x2_pdf):
    assert upload(client, grid_2x2_pdf, direction="ttb").status_code == 400


def test_reader_page_served(client):
    res = client.get("/")
    assert res.status_code == 200
    assert "Manga Voice Reader" in res.text
