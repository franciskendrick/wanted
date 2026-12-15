"""Path resolution, static game data loading, and persistent user settings."""

from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Any

# src/wanted/core/config.py -> parents[3] is the repository root
PROJECT_ROOT = Path(__file__).resolve().parents[3]
ASSETS_DIR = PROJECT_ROOT / "assets"
IMAGES_DIR = ASSETS_DIR / "images"
MUSIC_DIR = ASSETS_DIR / "music"
SOUND_DIR = ASSETS_DIR / "sound"
DATA_DIR = PROJECT_ROOT / "data"
DEFAULT_RUNTIME_DIR = PROJECT_ROOT / ".wanted_data"


def load_game_data(data_dir: Path = DATA_DIR) -> dict[str, Any]:
    """Load static sprite, layout, and gameplay configuration."""
    with (data_dir / "game_data.json").open("r", encoding="utf-8") as f:
        return json.load(f)


class SettingsManager:
    """Manage mutable user settings, high score, and custom crosshair persistence."""

    ENLARGE_BY_SIZE = {
        "640x360": 1,
        "1280x720": 2,
        "1920x1080": 3,
    }

    def __init__(
        self,
        runtime_dir: Path = DEFAULT_RUNTIME_DIR,
        data_dir: Path = DATA_DIR,
    ) -> None:
        self.runtime_dir = runtime_dir
        self.data_dir = data_dir
        self.settings_path = self.runtime_dir / "settings.json"
        self.custom_crosshair_path = self.runtime_dir / "custom_crosshair.png"
        self.data = self._load()

    def _load_default(self) -> dict[str, Any]:
        with (self.data_dir / "default_settings.json").open("r", encoding="utf-8") as f:
            return json.load(f)

    def _load(self) -> dict[str, Any]:
        if self.settings_path.exists():
            with self.settings_path.open("r", encoding="utf-8") as f:
                return json.load(f)
        return self._load_default()

    @property
    def game(self) -> dict[str, Any]:
        return self.data["Game"]

    @property
    def options(self) -> dict[str, Any]:
        return self.data["Options"]

    @property
    def toggles(self) -> dict[str, bool]:
        return self.options["ToggleStatus_toggleable"]

    @property
    def high_score(self) -> int:
        return int(self.game["high_score"])

    @high_score.setter
    def high_score(self, value: int) -> None:
        self.game["high_score"] = int(value)

    @property
    def crosshair(self) -> str:
        return str(self.game["crosshair"])

    @crosshair.setter
    def crosshair(self, value: str) -> None:
        self.game["crosshair"] = value

    @property
    def custom_crosshair(self) -> dict[str, Any]:
        return self.game["CustomCrosshair"]

    @custom_crosshair.setter
    def custom_crosshair(self, value: dict[str, Any]) -> None:
        self.game["CustomCrosshair"] = copy.deepcopy(value)

    @property
    def window_enlarge(self) -> int:
        return int(self.options["Window_enlarge"])

    @window_enlarge.setter
    def window_enlarge(self, value: int) -> None:
        self.options["Window_enlarge"] = int(value)

    @property
    def window_size(self) -> str:
        return str(self.options["windowsize"])

    @window_size.setter
    def window_size(self, value: str) -> None:
        self.options["windowsize"] = value
        if value in self.ENLARGE_BY_SIZE:
            enlarge = self.ENLARGE_BY_SIZE[value]
            self.options["Window_enlarge"] = enlarge
            self.options["window_width"] = 640 * enlarge
            self.options["window_height"] = 360 * enlarge

    @property
    def window_dimensions(self) -> tuple[int, int]:
        """Return saved (width, height), falling back to Window_enlarge * 640x360."""
        if "window_width" in self.options and "window_height" in self.options:
            return (int(self.options["window_width"]), int(self.options["window_height"]))
        enlarge = self.window_enlarge
        return (640 * enlarge, 360 * enlarge)

    def set_window_dimensions(self, width: int, height: int) -> None:
        """Persist exact window dimensions and sync preset name if it matches."""
        self.options["window_width"] = int(width)
        self.options["window_height"] = int(height)
        preset = f"{int(width)}x{int(height)}"
        if preset in self.ENLARGE_BY_SIZE:
            self.options["windowsize"] = preset
            self.options["Window_enlarge"] = self.ENLARGE_BY_SIZE[preset]
        else:
            self.options["windowsize"] = "custom"

    def save(self) -> None:
        """Persist current settings to the runtime settings JSON file."""
        self.runtime_dir.mkdir(parents=True, exist_ok=True)
        with self.settings_path.open("w", encoding="utf-8") as f:
            json.dump(self.data, f, indent=2)
