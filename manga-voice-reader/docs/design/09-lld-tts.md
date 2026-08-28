# L3 LLD — Text-to-Speech (`app/narrate/tts.py`)

Parent: [03-narration §2](03-narration.md).

## 1. Interface

```python
class TTSEngine(ABC):
    @abstractmethod
    def synthesize(self, text: str, out_path: Path) -> tuple[Path, float]:
        """Write audio for text; return (actual_path, duration_seconds).
        actual_path = out_path with the engine's own suffix (.mp3/.wav)."""
    @abstractmethod
    def available(self) -> bool: ...
```

`out_path` arrives suffix-less (`audio/panel_00042`); the engine appends
its format. The returned path is what goes into `Panel.audio_path`.

## 2. Engines (selection priority order)

### `GoogleTTSEngine(lang="en")` — priority 1
- `available()`: `import gtts` succeeds. (Network failure surfaces at
  synthesize time and is handled per-panel, §4.)
- `synthesize`: `gTTS(text, lang).save(out.mp3)`; duration via mutagen:
  `MP3(path).info.length`.

### `Pyttsx3Engine(lang="en")` — priority 2
- `available()`: `pyttsx3.init()` succeeds (cache the engine instance).
- `synthesize`: `engine.save_to_file(text, out.wav); engine.runAndWait()`;
  duration via `wave`: `nframes / framerate`.

### `EspeakEngine(voice="en")` — priority 3
- `available()`: `shutil.which("espeak-ng") or shutil.which("espeak")`.
- `synthesize`: `subprocess.run([bin, "-v", voice, "-w", out.wav, text],
  check=True, capture_output=True)`; duration via `wave`.

## 3. Selection

```python
def default_engine(lang: str = "en") -> TTSEngine | None:
    # honor MANGA_TTS_ENGINE if set ("none" -> None; unknown -> ValueError)
    # else first .available() of [GoogleTTSEngine, Pyttsx3Engine, EspeakEngine]
    # none available -> log one warning, return None
```

Called once per ingest job (not per panel).

## 4. Per-panel wrapper (what the pipeline calls)

```python
def synthesize_panel_audio(text: str, out_path: Path,
                           engine: TTSEngine | None) -> tuple[Path | None, float]:
    # "" text or engine None      -> (None, 0.0)
    # engine.synthesize raises    -> log warning, (None, 0.0)   # panel goes silent
    # success                     -> (path, duration)
```

`(None, 0.0)` is the contract that triggers the 3-second hold downstream
(LLD 10). A gTTS network failure mid-ingest therefore silences panels, it
does not abort the job. (Improvement hook: fall back to the next engine on
first failure — noted, not in v1.)

## 5. Duration helpers

```python
def _wav_duration(path) -> float   # wave.open: nframes / framerate
def _mp3_duration(path) -> float   # mutagen.mp3.MP3(path).info.length
```

Measured from the real file, never estimated from text (L2 03 §2).

## 6. Unit tests (`tests` — inside narrate tests)

- `synthesize_panel_audio("", p, engine)` → `(None, 0.0)` and engine not called.
- `synthesize_panel_audio("hi", p, None)` → `(None, 0.0)`.
- Raising stub engine → `(None, 0.0)` + warning logged, no exception.
- Stub engine returning a generated 1.5 s wav → duration within ±0.01 s
  (`_wav_duration` tested against a wave file synthesized in the test).
- `default_engine` respects `MANGA_TTS_ENGINE=none` and rejects unknown
  values; selection order verified with availability-stubbed classes.
- Real-engine smoke test marked `@pytest.mark.slow`, skipped when no
  engine is available on the machine.
