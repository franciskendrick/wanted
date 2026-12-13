"""CLI and `python -m wanted` entry point."""

from wanted.app import App


def main() -> None:
    """Launch the Wanted game."""
    App().run()


if __name__ == "__main__":
    main()
