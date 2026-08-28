"""HTTP API + static reader (LLD 11).

Run with:  uvicorn app.api:app --reload
"""

from __future__ import annotations

import asyncio
import logging
import tempfile
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .config import settings
from .ingest.pipeline import ingest_pdf
from .models import MangaManifest, Panel
from .narrate.text_extract import ClaudeVisionReader
from .playback.scheduler import PanelScheduler

logger = logging.getLogger(__name__)

app = FastAPI(title="Manga Voice Reader", version="0.1.0")

_scheduler = PanelScheduler()
_manifests: dict[str, MangaManifest] = {}

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"


def _load_manifest(doc_id: str) -> MangaManifest:
    if doc_id not in _manifests:
        path = settings.storage_dir / doc_id / "manifest.json"
        if not path.exists():
            raise HTTPException(status_code=404, detail=f"Unknown document {doc_id}")
        _manifests[doc_id] = MangaManifest.load(path)
    return _manifests[doc_id]


def _panel(manifest: MangaManifest, index: int) -> Panel:
    if not 0 <= index < manifest.panel_count:
        raise HTTPException(status_code=404, detail=f"Panel {index} out of range")
    return manifest.panels[index]


def _panel_summary(doc_id: str, panel: Panel) -> dict:
    return {
        "index": panel.index,
        "page": panel.page,
        "text": panel.text,
        "has_audio": panel.audio_path is not None,
        "audio_duration": panel.audio_duration,
        "duration": _scheduler.display_duration(panel),
        "image_url": f"/api/documents/{doc_id}/panels/{panel.index}/image",
        "audio_url": f"/api/documents/{doc_id}/panels/{panel.index}/audio",
    }


@app.post("/api/documents", status_code=201)
async def upload_document(
    file: UploadFile = File(...), reading_direction: str = Form("rtl")
):
    if reading_direction not in ("rtl", "ltr"):
        raise HTTPException(status_code=400, detail="reading_direction must be rtl or ltr")
    data = await file.read()
    if not data.startswith(b"%PDF"):
        raise HTTPException(status_code=400, detail="File is not a PDF")

    vision = None
    if settings.anthropic_api_key:
        try:
            vision = ClaudeVisionReader(api_key=settings.anthropic_api_key)
        except Exception as exc:
            logger.warning("Claude vision unavailable: %s", exc)

    def run_ingest() -> MangaManifest:
        with tempfile.NamedTemporaryFile(suffix=".pdf") as tmp:
            tmp.write(data)
            tmp.flush()
            return ingest_pdf(
                Path(tmp.name),
                settings.storage_dir,
                reading_direction=reading_direction,
                tts_engine_name=settings.tts_engine,
                tts_lang=settings.tts_lang,
                ocr_lang=settings.ocr_lang,
                vision_reader=vision,
            )

    try:
        manifest = await asyncio.get_running_loop().run_in_executor(None, run_ingest)
    except Exception as exc:
        logger.exception("Ingest failed")
        raise HTTPException(status_code=400, detail=f"Could not process PDF: {exc}")

    _manifests[manifest.doc_id] = manifest
    return {
        "doc_id": manifest.doc_id,
        "panel_count": manifest.panel_count,
        "page_count": manifest.page_count,
    }


@app.get("/api/documents/{doc_id}")
async def get_document(doc_id: str):
    manifest = _load_manifest(doc_id)
    return {
        "doc_id": manifest.doc_id,
        "page_count": manifest.page_count,
        "panel_count": manifest.panel_count,
        "reading_direction": manifest.reading_direction,
        "panels": [_panel_summary(doc_id, p) for p in manifest.panels],
    }


@app.get("/api/documents/{doc_id}/panels/{index}")
async def get_panel(doc_id: str, index: int):
    manifest = _load_manifest(doc_id)
    return _panel_summary(doc_id, _panel(manifest, index))


@app.get("/api/documents/{doc_id}/panels/{index}/image")
async def get_panel_image(doc_id: str, index: int):
    panel = _panel(_load_manifest(doc_id), index)
    path = settings.storage_dir / doc_id / (panel.image_path or "")
    if not panel.image_path or not path.exists():
        raise HTTPException(status_code=404, detail="Panel image missing")
    return FileResponse(path, media_type="image/png")


@app.get("/api/documents/{doc_id}/panels/{index}/audio")
async def get_panel_audio(doc_id: str, index: int):
    panel = _panel(_load_manifest(doc_id), index)
    if not panel.audio_path:
        raise HTTPException(status_code=404, detail="Panel has no narration")
    path = settings.storage_dir / doc_id / panel.audio_path
    if not path.exists():
        raise HTTPException(status_code=404, detail="Audio file missing")
    media_type = "audio/mpeg" if path.suffix == ".mp3" else "audio/wav"
    return FileResponse(path, media_type=media_type)


@app.get("/")
async def reader_page():
    return FileResponse(STATIC_DIR / "reader.html", media_type="text/html")


app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
