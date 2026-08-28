"""Playback timing (LLD 10). Owns the timing constants.

A narrated panel is shown for its audio duration plus a 1-second beat;
a silent panel (no text, or no audio produced) holds for 3 seconds.
"""

from __future__ import annotations

import asyncio
from dataclasses import dataclass
from typing import AsyncIterator, Optional

from ..models import Panel
from .panel_buffer import PanelWindowBuffer

POST_AUDIO_PAUSE_SECONDS = 1.0
NO_TEXT_HOLD_SECONDS = 3.0


class PanelScheduler:
    def __init__(
        self,
        post_audio_pause: float = POST_AUDIO_PAUSE_SECONDS,
        no_text_hold: float = NO_TEXT_HOLD_SECONDS,
    ) -> None:
        self.post_audio_pause = post_audio_pause
        self.no_text_hold = no_text_hold

    def display_duration(self, panel: Panel) -> float:
        if panel.has_text and panel.audio_duration > 0:
            return panel.audio_duration + self.post_audio_pause
        return self.no_text_hold


@dataclass
class PlaybackStep:
    panel: Panel
    duration: float
    is_last: bool


class MangaPlayer:
    """Walks the buffer forward, yielding each panel with its display
    duration, sleeping that duration between panels."""

    def __init__(
        self,
        buffer: PanelWindowBuffer[Panel],
        scheduler: Optional[PanelScheduler] = None,
    ) -> None:
        self.buffer = buffer
        self.scheduler = scheduler or PanelScheduler()

    async def play(self) -> AsyncIterator[PlaybackStep]:
        while True:
            panel = self.buffer.current()
            step = PlaybackStep(
                panel=panel,
                duration=self.scheduler.display_duration(panel),
                is_last=self.buffer.at_end,
            )
            yield step
            if step.is_last:
                return
            await asyncio.sleep(step.duration)
            self.buffer.advance()
