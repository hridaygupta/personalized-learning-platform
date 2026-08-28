"""Environment configuration (LLD 11 §1; variables defined in L0 §6).

The only module that reads the environment.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Settings:
    storage_dir: Path = field(
        default_factory=lambda: Path(os.environ.get("MANGA_STORAGE_DIR", "./storage"))
    )
    tts_engine: str | None = field(
        default_factory=lambda: os.environ.get("MANGA_TTS_ENGINE") or None
    )
    tts_lang: str = field(default_factory=lambda: os.environ.get("MANGA_TTS_LANG", "en"))
    ocr_lang: str = field(default_factory=lambda: os.environ.get("MANGA_OCR_LANG", "eng"))
    anthropic_api_key: str | None = field(
        default_factory=lambda: os.environ.get("ANTHROPIC_API_KEY") or None
    )


settings = Settings()
