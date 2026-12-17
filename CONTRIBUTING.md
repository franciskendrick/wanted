# Contributing to Wanted

Thank you for contributing! Here is a quick guide to the development workflow.

## Development Setup

```bash
pip install -e ".[dev]"
```

## Code Style & Linting

This project follows `ruff` formatting and lint rules configured in `pyproject.toml`:

```bash
ruff check src tests
```

## Testing

All pure logic, sprite helpers, window scaling, delta time, and scene transitions are tested with `pytest`:

```bash
python -m pytest -v
```

When running in a headless environment (such as CI), set:

```bash
SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy python -m pytest -v
```

## Architecture Notes

- All application code lives under `src/wanted/` (`core/`, `audio/`, `ui/`, `entities/`, `scenes/`).
- Avoid import-time Pygame side effects (`pygame.init()`, `set_mode()`, or file I/O at module scope).
- Keep all coordinates in `640x360` logical space; `Window` handles scaling and `screen_to_logical()` mapping.
