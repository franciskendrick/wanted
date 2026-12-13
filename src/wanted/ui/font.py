"""Bitmap font renderer clipped from font.png."""

from __future__ import annotations

import pygame

from wanted.core.config import IMAGES_DIR
from wanted.core.sprites import clip_font_to_dict, color_swap


class Font:
    """Renders scaled pixel-art bitmap text in predefined palette colors."""

    ORDER = [
        "A", "B", "C", "D", "E",
        "F", "G", "H", "I", "J",
        "K", "L", "M", "N", "O",
        "P", "Q", "R", "S", "T",
        "U", "V", "W", "Y", "Z",
        "0", "1", "2", "3", "4",
        "5", "6", "7", "8", "9", ":", ",", "-", "+",
    ]

    COLORS = {
        "red": (165, 48, 48),
        "light_green": (70, 130, 50),
        "dark_green": (37, 86, 46),
        "black": (9, 10, 20),
    }

    def __init__(self) -> None:
        self.characters: dict[str, dict[str, pygame.Surface]] = {}
        font_set = pygame.image.load(str(IMAGES_DIR / "sprites" / "font.png")).convert()

        for name, rgb in self.COLORS.items():
            swapped = color_swap(font_set, (9, 10, 20), rgb)
            swapped.set_colorkey((0, 0, 0))
            self.characters[name] = clip_font_to_dict(swapped, self.ORDER)

        self.character_spacing = 1
        self.space = 3

    def render_font(
        self,
        display: pygame.Surface,
        text: str,
        pos: tuple[int, int] | list[int],
        color: str = "black",
        alpha: int = 255,
        enlarge: int = 2,
    ) -> None:
        """Draw `text` onto `display` at `pos`."""
        x, y = pos
        x_off = 0
        characters = self.characters[color]

        for char in text:
            if char != " ":
                character = characters[char]
                wd, ht = character.get_size()
                scaled = pygame.transform.scale(character, (wd * enlarge, ht * enlarge))
                scaled.set_alpha(alpha)
                display.blit(scaled, (x + x_off, y))
                x_off += scaled.get_width() + self.character_spacing
            else:
                x_off += self.space + self.character_spacing

    def get_font_rect(
        self,
        text: str,
        pos: tuple[int, int] | list[int],
        enlarge: int = 2,
    ) -> pygame.Rect:
        """Compute the bounding rect for `text` at `pos`."""
        wd = 0
        heights: list[int] = []
        characters = self.characters["black"]

        for char in text:
            if char != " ":
                character = characters[char]
                wd += character.get_width() + self.character_spacing
                heights.append(character.get_height())
            else:
                wd += self.space + self.character_spacing

        return pygame.Rect(*pos, wd * enlarge, max(heights) * enlarge)
