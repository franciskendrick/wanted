"""Cursor and Crosshair rendering with area masking."""

from __future__ import annotations

import pygame

from wanted.core.config import IMAGES_DIR, SettingsManager
from wanted.core.window import Window


class Cursor:
    """Custom pixel-art cursor rendered outside gameplay or in the sidebar."""

    def __init__(self, window: Window) -> None:
        self.window = window
        img = pygame.image.load(str(IMAGES_DIR / "cursors" / "cursor" / "cursor.png"))
        wd, ht = img.get_rect().size
        self.img = pygame.transform.scale(img, (wd * 2, ht * 2))
        self.rect = pygame.Rect(pygame.mouse.get_pos(), self.img.get_rect().size)
        self.mask = pygame.Surface(window.sidebar_rect.size, pygame.SRCALPHA)
        self.mixed = pygame.Surface(window.rect.size, pygame.SRCALPHA)

    def draw(self, mode: str, display: pygame.Surface) -> None:
        if pygame.mouse.get_focused():
            if mode == "game":
                x, y = (self.rect.x - self.window.sidebar_rect.x, self.rect.y)
                self.mask.blit(self.img, (x, y))
                self.mixed.blit(
                    self.mask,
                    self.window.sidebar_rect,
                    special_flags=pygame.BLEND_RGBA_MULT,
                )
                display.blit(self.mask, self.window.sidebar_rect)
            else:
                display.blit(self.img, self.rect)

    def update(self) -> None:
        self.mask.fill((0, 0, 0, 0))
        x, y = pygame.mouse.get_pos()
        self.rect.x = int(x / self.window.enlarge)
        self.rect.y = int(y / self.window.enlarge)


class Crosshair:
    """Active crosshair masked to the gameplay area."""

    ENLARGE_BY_SIZE = {"1x": 1, "2x": 2, "3x": 3}

    def __init__(self, window: Window, settings: SettingsManager) -> None:
        self.window = window
        self.settings = settings
        self.img: pygame.Surface
        self.rect: pygame.Rect
        self.mask = pygame.Surface(window.game_rect.size, pygame.SRCALPHA)
        self.mixed = pygame.Surface(window.rect.size, pygame.SRCALPHA)
        self.init()

    def init(self) -> None:
        """Load and scale the currently selected default or custom crosshair."""
        if self.settings.crosshair != "custom":
            self._init_default_crosshair()
        else:
            self._init_custom_crosshair()

        x, y = pygame.mouse.get_pos()
        wd, ht = self.img.get_rect().size
        self.rect = pygame.Rect(x - (wd / 2), y - (ht / 2), wd, ht)

    def _init_default_crosshair(self) -> None:
        img = pygame.image.load(
            str(IMAGES_DIR / "cursors" / "crosshairs" / f"{self.settings.crosshair}.png")
        )
        self.img = img

    def _init_custom_crosshair(self) -> None:
        sizes = self.settings.custom_crosshair["overall_size"]
        size_key = next((name for name, active in sizes.items() if active), "1x")
        enlarge = self.ENLARGE_BY_SIZE[size_key]

        custom_path = self.settings.custom_crosshair_path
        if not custom_path.exists():
            custom_path = IMAGES_DIR / "cursors" / "crosshairs" / "cross.png"

        img = pygame.image.load(str(custom_path))
        wd, ht = img.get_rect().size
        self.img = pygame.transform.scale(img, (wd * enlarge, ht * enlarge))

    def draw(self, mode: str, display: pygame.Surface) -> None:
        if pygame.mouse.get_focused() and mode == "game":
            x, y = (self.rect.x - self.window.game_rect.x, self.rect.y)
            self.mask.blit(self.img, (x, y))
            self.mixed.blit(
                self.mask,
                self.window.game_rect,
                special_flags=pygame.BLEND_RGBA_MULT,
            )
            display.blit(self.mask, self.window.game_rect)

    def update(self) -> None:
        self.mask.fill((0, 0, 0, 0))
        x, y = pygame.mouse.get_pos()
        self.rect.center = (int(x / self.window.enlarge), int(y / self.window.enlarge))
