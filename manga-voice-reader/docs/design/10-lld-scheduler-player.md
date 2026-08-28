# L3 LLD — Scheduler & Player (`app/playback/scheduler.py`)

Parent: [04-playback §2](04-playback.md). **Owns** the timing constants:

```python
POST_AUDIO_PAUSE_SECONDS = 1.0   # beat after narration ends
NO_TEXT_HOLD_SECONDS     = 3.0   # fixed hold for silent panels
```

Anywhere else these values appear (docs, frontend), this file is the source.

## 1. `PanelScheduler`

```python
class PanelScheduler:
    def __init__(self, post_audio_pause=POST_AUDIO_PAUSE_SECONDS,
                 no_text_hold=NO_TEXT_HOLD_SECONDS): ...
    def display_duration(self, panel: Panel) -> float
```

Truth table for `display_duration` (the complete product rule):

| `panel.has_text` | `audio_duration > 0` | Duration |
|---|---|---|
| ✓ | ✓ | `audio_duration + post_audio_pause` |
| ✓ | ✗ (TTS unavailable/failed) | `no_text_hold` (3.0) |
| ✗ | — | `no_text_hold` (3.0) |

Text with no audio deliberately falls back to the hold rule: nothing will
be spoken, so audio-anchored timing is meaningless.

## 2. `PlaybackStep`

```python
@dataclass
class PlaybackStep:
    panel: Panel
    duration: float      # scheduler output for this panel
    is_last: bool
```

## 3. `MangaPlayer` — server-side forward loop

```python
class MangaPlayer:
    def __init__(self, buffer: PanelWindowBuffer[Panel],
                 scheduler: PanelScheduler | None = None)

    async def play(self) -> AsyncIterator[PlaybackStep]:
        while True:
            panel   = buffer.current()
            step    = PlaybackStep(panel, scheduler.display_duration(panel),
                                   buffer.at_end)
            yield step
            if step.is_last: return
            await asyncio.sleep(step.duration)
            buffer.advance()
```

- Yields **before** sleeping so a consumer renders the panel for its full
  duration; the sleep models "panel changes only after the text has been
  read (+1 s)".
- Strictly forward (M1–M3). The browser reader implements this same loop
  client-side (LLD 11); `MangaPlayer` is used by headless playback and the
  integration tests, keeping the timing logic testable without a browser.
- End of document: yields the last step with `is_last=True`, then returns
  (L2 04 §5).

## 4. Unit tests (`tests/test_scheduler.py`)

- Truth table verbatim: (text, 2.5 s audio) → 3.5; (text, 0.0) → 3.0;
  (no text) → 3.0; custom `PanelScheduler(0.5, 5.0)` → 3.0 and 5.0.
- `MangaPlayer` over 3 stub panels with monkeypatched `asyncio.sleep`
  (recording, non-sleeping): yields panels in manifest order; recorded
  sleeps equal the scheduler durations of panels 0 and 1 (no sleep after
  the last); final step has `is_last=True`; iterator then stops.
- Single-panel document: one step, `is_last=True`, zero sleeps.
