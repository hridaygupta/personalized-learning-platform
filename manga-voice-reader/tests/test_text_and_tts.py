"""LLD 08 §6 and LLD 09 §6 — text cleaning, extraction ladder, TTS wrapper."""

import wave
from pathlib import Path

import pytest

from app.narrate.text_extract import _clean
from app.narrate.tts import (
    EspeakEngine,
    TTSEngine,
    _wav_duration,
    default_engine,
    synthesize_panel_audio,
)


class StubEngine(TTSEngine):
    def __init__(self, fail=False):
        self.fail = fail
        self.calls = 0

    def available(self):
        return True

    def synthesize(self, text, out_path):
        self.calls += 1
        if self.fail:
            raise RuntimeError("boom")
        out_path = out_path.with_suffix(".wav")
        _write_silence_wav(out_path, seconds=1.5)
        return out_path, _wav_duration(out_path)


def _write_silence_wav(path: Path, seconds: float, rate: int = 8000):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(b"\x00\x00" * int(rate * seconds))


# -- text cleaning ------------------------------------------------------

def test_clean_normalizes_and_drops_noise():
    assert _clean(" Hi!\n\n--- \n|| \nBye. ") == "Hi! Bye."


def test_clean_empty_inputs():
    assert _clean(None) == ""
    assert _clean("   \n  ") == ""


def test_clean_preserves_unicode():
    assert _clean("こんにちは\n世界") == "こんにちは 世界"


# -- TTS ----------------------------------------------------------------

def test_no_text_skips_engine(tmp_path):
    engine = StubEngine()
    assert synthesize_panel_audio("  ", tmp_path / "p", engine) == (None, 0.0)
    assert engine.calls == 0


def test_no_engine(tmp_path):
    assert synthesize_panel_audio("hello", tmp_path / "p", None) == (None, 0.0)


def test_engine_failure_degrades(tmp_path):
    assert synthesize_panel_audio("hello", tmp_path / "p", StubEngine(fail=True)) == (None, 0.0)


def test_duration_measured_from_file(tmp_path):
    path, duration = synthesize_panel_audio("hello", tmp_path / "p", StubEngine())
    assert path is not None and path.exists()
    assert duration == pytest.approx(1.5, abs=0.01)


def test_default_engine_forced_none():
    assert default_engine(forced="none") is None


def test_default_engine_rejects_unknown():
    with pytest.raises(ValueError):
        default_engine(forced="siri")


@pytest.mark.skipif(not EspeakEngine().available(), reason="espeak-ng not installed")
def test_espeak_real_synthesis(tmp_path):
    path, duration = EspeakEngine().synthesize("Hello world", tmp_path / "p")
    assert path.exists() and path.suffix == ".wav"
    assert duration > 0.3
