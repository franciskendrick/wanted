"""Tests for Window delta time clamping and AnimatedTitle dt updates."""

from pathlib import Path

import pygame

from wanted.core.config import DATA_DIR, IMAGES_DIR, SettingsManager
from wanted.core.window import Window
from wanted.ui.widgets import AnimatedTitle


def test_window_deltatime_returns_clamped_seconds(tmp_path: Path) -> None:
    pygame.init()
    settings = SettingsManager(runtime_dir=tmp_path, data_dir=DATA_DIR)
    window = Window(settings)

    # Simulate a large stall (2 seconds ago) -> clamped to MAX_DT (0.05s)
    window.last_time -= 2.0
    dt = window.update_deltatime()
    assert dt == window.MAX_DT


def test_animated_title_updates_by_dt() -> None:
    pygame.init()
    title = AnimatedTitle(
        IMAGES_DIR / "menu" / "wanted_animation.png",
        [0, 0],
        [1, 1],
        scale=1,
        frame_duration=5,
    )
    assert title.idx == 0

    # frame_interval is 5/30 s (~0.1667s); stepping 0.17s advances 1 frame
    title.update(0.17, animate=True)
    assert title.idx == 1

    # Disabling animation resets to frame 0
    title.update(0.17, animate=False)
    assert title.idx == 0
