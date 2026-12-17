"""Tests for Entity spawning, status/velocity selection, and hitboxes."""

from pathlib import Path

import pygame

from wanted.core.config import DATA_DIR, SettingsManager, load_game_data
from wanted.core.window import Window
from wanted.entities.characters import Civilian, Target


def test_entity_spawn_bounds_and_level_behavior(tmp_path: Path) -> None:
    pygame.init()
    settings = SettingsManager(runtime_dir=tmp_path, data_dir=DATA_DIR)
    window = Window(settings)
    entity_data = load_game_data(DATA_DIR)["Entities"]

    idle_target = Target([], entity_type=0, level=0, window=window, entity_data=entity_data)
    assert idle_target.status == "idle"
    assert 0 <= idle_target.rect.x <= window.game_rect.width
    assert 0 <= idle_target.rect.y <= window.game_rect.height

    walk_civ = Civilian([idle_target], types=[1, 2], level=12, window=window, entity_data=entity_data)
    assert walk_civ.status == "walk"
    assert walk_civ.head_hitbox.width == 11
    assert walk_civ.body_hitbox.width == 8


def test_entity_movement_is_framerate_independent(tmp_path: Path) -> None:
    pygame.init()
    settings = SettingsManager(runtime_dir=tmp_path, data_dir=DATA_DIR)
    window = Window(settings)
    entity_data = load_game_data(DATA_DIR)["Entities"]

    # Place away from boundaries with a fixed sub-pixel velocity (0.5 px per 30fps tick)
    civ_30 = Civilian([], types=[0], level=12, window=window, entity_data=entity_data)
    civ_30.pos_x, civ_30.pos_y = 100.0, 100.0
    civ_30.vels = (0.5, 0.0)
    for _ in range(15):  # 0.5 seconds at 30 FPS
        civ_30.update(1 / 30)

    civ_60 = Civilian([], types=[0], level=12, window=window, entity_data=entity_data)
    civ_60.pos_x, civ_60.pos_y = 100.0, 100.0
    civ_60.vels = (0.5, 0.0)
    for _ in range(30):  # 0.5 seconds at 60 FPS
        civ_60.update(1 / 60)

    assert abs(civ_30.pos_x - 107.5) < 1e-6
    assert abs(civ_60.pos_x - 107.5) < 1e-6
    assert civ_30.rect.x == civ_60.rect.x == 108
