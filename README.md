# Wanted

A single-player arcade target-spotting game inspired by PolyMars' GMTK Game Jam 2019 entry, *The Only Outlaw*. Built with Python, Pygame, Pillow, and Tkinter.

## Requirements

- Python 3.9+
- `pygame`
- `Pillow`
- `tkinter` (bundled with standard Python on Windows/macOS)

## Installation & Running

```bash
pip install -e .
python -m wanted
# or:
wanted
```

## Development

```bash
pip install -e ".[dev]"
ruff check src tests
pytest
```

## Project Structure

- `src/wanted/` — Application package (`core/`, `audio/`, `ui/`, `entities/`, `scenes/`)
- `assets/` — Sprites, UI images, music, and sound effects
- `data/` — Static game configuration (`game_data.json`) and default settings template (`default_settings.json`)
- `tests/` — Unit tests
