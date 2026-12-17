"""Window, logical display surface, scaling, theme colors, and delta time."""

from __future__ import annotations

import time

import pygame

from wanted.core.config import IMAGES_DIR, SettingsManager


class Window:
    """Manages logical resolution (640x360), 16:9 viewport scaling, and frame timing."""

    MIN_SIZE = (640, 360)
    BASELINE_FPS = 30.0
    MAX_DT = 0.05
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

        self.framerate = 60
        self.last_time = time.perf_counter()
        self.dt = 1.0 / self.framerate
        self.raw_dt = self.dt
        self.color = self.COLORS["light"]
        self.update_color()

        saved_w, saved_h = self.settings.window_dimensions
        self.win_size: tuple[int, int] = (
            max(self.MIN_SIZE[0], saved_w),
            max(self.MIN_SIZE[1], saved_h),
        )
        self.viewport_rect = self.compute_viewport(self.win_size)
        self.win: pygame.Surface | None = None
        self.display: pygame.Surface | None = None

    @property
    def enlarge(self) -> int:
        return self.settings.window_enlarge

    @classmethod
    def compute_viewport(cls, win_size: tuple[int, int]) -> pygame.Rect:
        """Compute centered 16:9 viewport rect inside `win_size`."""
        win_w, win_h = max(1, win_size[0]), max(1, win_size[1])
        target_ratio = 640 / 360
        if win_w / win_h > target_ratio:
            vh = win_h
            vw = int(round(vh * target_ratio))
        else:
            vw = win_w
            vh = int(round(vw / target_ratio))
        vx = (win_w - vw) // 2
        vy = (win_h - vh) // 2
        return pygame.Rect(vx, vy, vw, vh)

    def init_window(self) -> tuple[tuple[int, int], pygame.Surface, pygame.Surface]:
        """Create the resizable Pygame display window and logical offscreen surface."""
        self.win = pygame.display.set_mode(self.win_size, pygame.RESIZABLE)
        self.viewport_rect = self.compute_viewport(self.win_size)
        self.display = pygame.Surface(self.rect.size)
        pygame.display.set_caption("Wanted")
        self.last_time = time.perf_counter()
        return self.win_size, self.win, self.display

    def handle_resize(self, width: int, height: int) -> None:
        """Handle OS window resize/maximize events, enforcing minimum 640x360."""
        clamped_w = max(self.MIN_SIZE[0], width)
        clamped_h = max(self.MIN_SIZE[1], height)
        self.win_size = (clamped_w, clamped_h)
        if clamped_w != width or clamped_h != height:
            self.win = pygame.display.set_mode(self.win_size, pygame.RESIZABLE)
        self.viewport_rect = self.compute_viewport(self.win_size)
        self.settings.set_window_dimensions(clamped_w, clamped_h)
        self.last_time = time.perf_counter()

    def set_window_size(self, width: int, height: int) -> None:
        """Explicitly resize the window (e.g., from Options preset buttons)."""
        clamped_w = max(self.MIN_SIZE[0], width)
        clamped_h = max(self.MIN_SIZE[1], height)
        self.win_size = (clamped_w, clamped_h)
        self.win = pygame.display.set_mode(self.win_size, pygame.RESIZABLE)
        self.viewport_rect = self.compute_viewport(self.win_size)
        self.settings.set_window_dimensions(clamped_w, clamped_h)
        self.last_time = time.perf_counter()

    def screen_to_logical(self, pos: tuple[float, float]) -> tuple[float, float]:
        """Convert window pixel coordinates to 640x360 logical coordinates."""
        vx, vy, vw, vh = self.viewport_rect
        lx = (pos[0] - vx) * (self.rect.width / max(1, vw))
        ly = (pos[1] - vy) * (self.rect.height / max(1, vh))
        return (lx, ly)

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
        """Return clamped elapsed frame time in seconds and record raw_dt."""
        now = time.perf_counter()
        self.raw_dt = max(0.0, now - self.last_time)
        self.dt = min(self.raw_dt, self.MAX_DT)
        self.last_time = now
        return self.dt

    def present(self) -> None:
        """Scale the logical surface into the 16:9 viewport with letterbox/pillarbox bars."""
        if self.win is not None and self.display is not None:
            self.win.fill((0, 0, 0))
            scaled = pygame.transform.scale(self.display, self.viewport_rect.size)
            self.win.blit(scaled, self.viewport_rect.topleft)
            pygame.display.update()
