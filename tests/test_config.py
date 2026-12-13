"""Tests for static game data loading and SettingsManager persistence."""

from pathlib import Path

from wanted.core.config import DATA_DIR, SettingsManager, load_game_data


def test_load_game_data_has_expected_sections() -> None:
    data = load_game_data(DATA_DIR)
    for key in ("Entities", "Menu", "Options", "Crosshair", "GameOver", "Pause", "Sidebar"):
        assert key in data


def test_settings_manager_seeds_defaults_and_persists(tmp_path: Path) -> None:
    manager = SettingsManager(runtime_dir=tmp_path, data_dir=DATA_DIR)
    assert manager.high_score == 0
    assert manager.crosshair == "cross"
    assert manager.window_enlarge == 2

    manager.high_score = 42
    manager.toggles["dark_mode"] = True
    manager.window_size = "1920x1080"
    manager.save()

    reloaded = SettingsManager(runtime_dir=tmp_path, data_dir=DATA_DIR)
    assert reloaded.high_score == 42
    assert reloaded.toggles["dark_mode"] is True
    assert reloaded.window_size == "1920x1080"
    assert reloaded.window_enlarge == 3
