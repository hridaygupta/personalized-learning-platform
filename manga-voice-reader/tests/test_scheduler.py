"""LLD 10 §4 — timing truth table and player loop."""

import asyncio

import pytest

from app.models import Panel, PanelBox
from app.playback.panel_buffer import PanelWindowBuffer
from app.playback.scheduler import MangaPlayer, PanelScheduler


def make_panel(index, text="", audio_duration=0.0):
    return Panel(
        index=index, page=0, order_on_page=index,
        box=PanelBox(0, 0, 10, 10), text=text, audio_duration=audio_duration,
    )


def test_truth_table():
    s = PanelScheduler()
    assert s.display_duration(make_panel(0, text="hi", audio_duration=2.5)) == 3.5
    assert s.display_duration(make_panel(0, text="hi", audio_duration=0.0)) == 3.0
    assert s.display_duration(make_panel(0)) == 3.0


def test_custom_constants():
    s = PanelScheduler(post_audio_pause=0.5, no_text_hold=5.0)
    assert s.display_duration(make_panel(0, text="hi", audio_duration=2.5)) == 3.0
    assert s.display_duration(make_panel(0)) == 5.0


def run_player(panels, monkeypatch):
    sleeps = []

    async def fake_sleep(seconds):
        sleeps.append(seconds)

    monkeypatch.setattr(asyncio, "sleep", fake_sleep)
    buffer = PanelWindowBuffer(len(panels), lambda i: panels[i])
    player = MangaPlayer(buffer)

    async def collect():
        return [step async for step in player.play()]

    steps = asyncio.get_event_loop_policy().new_event_loop().run_until_complete(collect())
    return steps, sleeps


def test_player_walks_in_order_with_correct_sleeps(monkeypatch):
    panels = [
        make_panel(0, text="a", audio_duration=2.0),  # 3.0
        make_panel(1),                                 # 3.0 hold
        make_panel(2, text="c", audio_duration=1.5),   # 2.5, last: no sleep
    ]
    steps, sleeps = run_player(panels, monkeypatch)
    assert [s.panel.index for s in steps] == [0, 1, 2]
    assert [s.duration for s in steps] == [3.0, 3.0, 2.5]
    assert [s.is_last for s in steps] == [False, False, True]
    assert sleeps == [3.0, 3.0]  # no sleep after the last panel


def test_player_single_panel(monkeypatch):
    steps, sleeps = run_player([make_panel(0)], monkeypatch)
    assert len(steps) == 1 and steps[0].is_last
    assert sleeps == []
