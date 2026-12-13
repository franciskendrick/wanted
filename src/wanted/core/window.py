"""Window, logical display surface, scaling, theme colors, and delta time."""

from __future__ import annotations

import time

import pygame

from wanted.core.config import IMAGES_DIR, SettingsManager


class Window:
    """Manages logical resolution (640x360), scaled display, and frame timing."""

    COLORS = {
        "light": (235, 237, 233),
        "dark": (32, 46, 55),
    }

    def __init__(self, settings: SettingsManager) -> None:
        self.settings = settings
        self.rect = pygame.Rect(0, 0, 640, 360)
        self.sidebar_wd = 100
        self.game_rect = pygame.Rect(
            self.sidebar_wd,
            0,
            self.rect.width - self.sidebar_wd,
            self.rect.height,
        )
        self.sidebar_rect = pygame.Rect(0, 0, self.sidebar_wd, self.rect.height)

        self.framerate = 30
        self.last_time = time.time()
        self.dt = 1.0
        self.color = self.COLORS["light"]
        self.update_color()

        self.win_size: tuple[int, int] = (
            self.rect.width * self.enlarge,
            self.rect.height * self.enlarge,
        )
        self.win: pygame.Surface | None = None
        self.display: pygame.Surface | None = None

    @property
    def enlarge(self) -> int:
        return self.settings.window_enlarge

    def init_window(self) -> tuple[tuple[int, int], pygame.Surface, pygame.Surface]:
        """Create the Pygame display window and logical offscreen surface."""
        self.win_size = (
            self.rect.width * self.enlarge,
            self.rect.height * self.enlarge,
        )
        self.win = pygame.display.set_mode(self.win_size)
        self.display = pygame.Surface(self.rect.size)
        pygame.display.set_caption("Wanted")
        return self.win_size, self.win, self.display

    def set_icon(self) -> None:
        """Set the window icon from assets."""
        icon = pygame.image.load(str(IMAGES_DIR / "icon" / "icon.png"))
        pygame.display.set_icon(icon)

    def draw_game_divider(self, display: pygame.Surface) -> None:
        """Draw the 1px vertical divider between sidebar and gameplay area."""
        pygame.draw.line(
            display,
            (9, 10, 20),
            (self.game_rect.x, 0),
            (self.game_rect.x, self.rect.height),
        )

    def update_color(self) -> None:
        """Sync background color with dark_mode toggle."""
        theme = "dark" if self.settings.toggles["dark_mode"] else "light"
        self.color = self.COLORS[theme]

    def update_deltatime(self) -> float:
        """Update normalized delta time (scaled to 30 FPS baseline)."""
        now = time.time()
        self.dt = (now - self.last_time) * self.framerate
        self.last_time = now
        return self.dt

    def present(self) -> None:
        """Scale the logical surface onto the window and update display."""
        if self.win is not None and self.display is not None:
            self.win.blit(pygame.transform.scale(self.display, self.win_size), (0, 0))
            pygame.display.update()
