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
    assert walk_civ.head_hitbox.width == 11 * window.enlarge
    assert walk_civ.body_hitbox.width == 8 * window.enlarge
