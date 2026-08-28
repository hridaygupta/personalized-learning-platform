"""Text-to-speech narration (LLD 09).

Engine ladder: gTTS (network, mp3) → pyttsx3 (offline OS voices, wav) →
espeak-ng CLI (offline, wav). Durations are measured from the produced
file, never estimated — playback timing is anchored to real audio length.
No engine or no text ⇒ (None, 0.0), which triggers the 3-second hold.
"""

from __future__ import annotations

import logging
import shutil
import subprocess
import wave
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Optional, Tuple

logger = logging.getLogger(__name__)


class TTSEngine(ABC):
    @abstractmethod
    def synthesize(self, text: str, out_path: Path) -> Tuple[Path, float]:
        """Write audio for ``text``; return (actual_path, duration_seconds).
        ``out_path`` arrives suffix-less; the engine appends its format."""

    @abstractmethod
    def available(self) -> bool: ...


class GoogleTTSEngine(TTSEngine):
    def __init__(self, lang: str = "en") -> None:
        self.lang = lang

    def available(self) -> bool:
        try:
            import gtts  # noqa: F401

            return True
        except ImportError:
            return False

    def synthesize(self, text: str, out_path: Path) -> Tuple[Path, float]:
        from gtts import gTTS

        out_path = out_path.with_suffix(".mp3")
        gTTS(text=text, lang=self.lang).save(str(out_path))
        return out_path, _mp3_duration(out_path)


class Pyttsx3Engine(TTSEngine):
    def __init__(self, lang: str = "en") -> None:
        self.lang = lang
        self._engine = None

    def available(self) -> bool:
        try:
            import pyttsx3

            if self._engine is None:
                self._engine = pyttsx3.init()
            return True
        except Exception:
            return False

    def synthesize(self, text: str, out_path: Path) -> Tuple[Path, float]:
        out_path = out_path.with_suffix(".wav")
        self._engine.save_to_file(text, str(out_path))
        self._engine.runAndWait()
        return out_path, _wav_duration(out_path)


class EspeakEngine(TTSEngine):
    def __init__(self, voice: str = "en") -> None:
        self.voice = voice
        self._binary = shutil.which("espeak-ng") or shutil.which("espeak")

    def available(self) -> bool:
        return self._binary is not None

    def synthesize(self, text: str, out_path: Path) -> Tuple[Path, float]:
        out_path = out_path.with_suffix(".wav")
        subprocess.run(
            [self._binary, "-v", self.voice, "-w", str(out_path), text],
            check=True,
            capture_output=True,
        )
        return out_path, _wav_duration(out_path)


_ENGINES = {
    "gtts": GoogleTTSEngine,
    "pyttsx3": Pyttsx3Engine,
    "espeak": EspeakEngine,
}


def default_engine(lang: str = "en", forced: Optional[str] = None) -> Optional[TTSEngine]:
    """Pick a TTS engine (LLD 09 §3). ``forced`` mirrors MANGA_TTS_ENGINE."""
    if forced:
        if forced == "none":
            return None
        if forced not in _ENGINES:
            raise ValueError(f"Unknown TTS engine {forced!r}; use one of {sorted(_ENGINES)} or 'none'")
        engine = _ENGINES[forced](lang)
        return engine if engine.available() else None
    for cls in (GoogleTTSEngine, Pyttsx3Engine, EspeakEngine):
        engine = cls(lang)
        if engine.available():
            return engine
    logger.warning("No TTS engine available; panels will use the 3-second hold rule")
    return None


def synthesize_panel_audio(
    text: str, out_path: Path, engine: Optional[TTSEngine]
) -> Tuple[Optional[Path], float]:
    """Narrate one panel; (None, 0.0) when there is nothing to say or the
    engine fails — the panel simply plays silent."""
    if not text.strip() or engine is None:
        return None, 0.0
    try:
        return engine.synthesize(text, out_path)
    except Exception as exc:
        logger.warning("TTS failed for %s: %s", out_path.name, exc)
        return None, 0.0


def _wav_duration(path: Path) -> float:
    with wave.open(str(path), "rb") as w:
        return w.getnframes() / float(w.getframerate())


def _mp3_duration(path: Path) -> float:
    from mutagen.mp3 import MP3

    return float(MP3(str(path)).info.length)
