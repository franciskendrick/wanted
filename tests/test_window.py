"""Tests for Window 16:9 viewport scaling, clamping, and coordinate mapping."""

from pathlib import Path

import pygame

from wanted.core.config import DATA_DIR, SettingsManager
from wanted.core.window import Window


def test_compute_viewport_16_9_and_letterbox_pillarbox() -> None:
    assert Window.compute_viewport((1280, 720)) == pygame.Rect(0, 0, 1280, 720)
    # Ultrawide -> pillarboxed horizontally
    assert Window.compute_viewport((1600, 720)) == pygame.Rect(160, 0, 1280, 720)
    # Tall -> letterboxed vertically
    assert Window.compute_viewport((640, 500)) == pygame.Rect(0, 70, 640, 360)


def test_screen_to_logical_and_resize_clamping(tmp_path: Path) -> None:
    pygame.init()
    settings = SettingsManager(runtime_dir=tmp_path, data_dir=DATA_DIR)
    window = Window(settings)

    # Pillarboxed 1600x720 (viewport at x=160, w=1280, h=720)
    window.viewport_rect = Window.compute_viewport((1600, 720))
    assert window.screen_to_logical((160, 0)) == (0.0, 0.0)
    assert window.screen_to_logical((800, 360)) == (320.0, 180.0)
    assert window.screen_to_logical((1440, 720)) == (640.0, 360.0)

    # Clamps below 640x360 and persists custom dimensions
    window.handle_resize(300, 200)
    assert window.win_size == (640, 360)
    assert settings.window_dimensions == (640, 360)
    assert settings.window_size == "640x360"

    window.handle_resize(1000, 700)
    assert window.win_size == (1000, 700)
    assert settings.window_dimensions == (1000, 700)
    assert settings.window_size == "custom"
