# Wanted

A single-player arcade target-spotting game built with Pygame, inspired by [PolyMars' GMTK Game Jam 2019 entry, *The Only Outlaw*](https://www.youtube.com/watch?v=iCGnL2bgA7c&t).

## Features

- **Arcade Target-Spotting Gameplay**: Spot and shoot the wanted target hidden among civilians before the timer runs out—headshots and body shots award bonus time, while misses or civilian hits deduct time.
- **Progressive Difficulty**: Crowd size grows across early levels, characters begin walking at level 10+, and a sniper-scope darkness vignette narrows your field of view in later levels.
- **Resizable 16:9 Window & Frame-Rate Independence**: Drag-resizable (`640x360` minimum) and maximizable window with 16:9 letterboxing/pillarboxing, live resolution presets in Options, and 60 FPS seconds-based delta time (`dt`).
- **Custom Crosshair Builder**: Choose from 8 preset crosshairs or design and export your own custom crosshair (color, outer/inner circles, center type, size, and graticules).
- **Anti-Cheat Auto-Pause**: Automatically pauses and hides all characters if the game window is minimized, loses focus, or has its title bar clicked on Windows.

## Project Structure

```text
wanted/
├── assets/                 # Pixel-art sprites, UI sheets, music, and sound effects
├── data/                   # Static game config (game_data.json) and default settings
├── src/
│   └── wanted/
│       ├── __main__.py     # `python -m wanted` entry point
│       ├── app.py          # AppContext, main loop, and auto-pause handling
│       ├── audio/          # Background music and sound effects manager
│       ├── core/           # Config, SceneManager, sprite helpers, Window, Win32 hook
│       ├── entities/       # Civilian and Target characters with sub-pixel movement
│       ├── scenes/         # Menu, Game, Pause, GameOver, Options, and Crosshair scenes
│       └── ui/             # Bitmap Font, AnimatedTitle, SpriteButtonGroup, Cursor/Crosshair
├── tests/                  # Unit tests (config, delta time, entities, scenes, sprites, window)
├── CONTRIBUTING.md
├── LICENSE
└── pyproject.toml
```

## Setup & Running

```bash
pip install -e .
python -m wanted
# or:
wanted
```

If running without installing the package:

```bash
# Command Prompt (Windows)
set PYTHONPATH=src
python -m wanted

# PowerShell
$env:PYTHONPATH="src"
python -m wanted
```

## Running Tests

```bash
python -m pytest -v
```

## Recommendations

Based on the development experience of building **Wanted**, the following improvements are recommended for future iterations:

### 1. Interactive Tutorial Scene
* **Issue:** The `Tutorial` button on the main menu currently has no target scene wired up.
* **Recommendation:** Implement a dedicated `TutorialScene` explaining the scoring rules (headshot vs. body shot bonuses, civilian/miss penalties) and controls before players jump into a run.

### 2. Display & Audio Controls
* **Issue:** Players can toggle music and sound effects on or off and resize the window, but cannot enter fullscreen or fine-tune audio levels.
* **Recommendation:** Add a fullscreen toggle and separate music/SFX volume sliders in the `OptionsScene` so players can customize their audio and display experience.

### 3. Low-Timer Countdown & Tension Feedback
* **Issue:** When the round timer gets close to zero, there is no escalating audio or visual cue to alert the player.
* **Recommendation:** Add a spoken countdown voiceover (`5, 4, 3, 2, 1`) and a pulsing red vignette overlay when the timer nears zero to heighten urgency.

### 4. Center-Screen Target Preview Underlay
* **Issue:** Players have to look away from the crowd to the top-left wanted poster at the start of each round to identify the target.
* **Recommendation:** Briefly flash the wanted target in an underlay at the center of the gameplay screen at the start of each round so players can immediately recognize who to spot.

## License

This project is licensed under the MIT License — see [LICENSE](LICENSE) for details.
