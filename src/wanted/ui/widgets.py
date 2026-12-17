"""Shared UI widgets: AnimatedTitle and button helpers."""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

import pygame

from wanted.core.sprites import clip_set_to_list, get_shadow, palette_swap


DEFAULT_HOVER_PALETTE: dict[tuple[int, ...], tuple[int, ...]] = {
    (232, 193, 112): (231, 213, 179),
    (222, 158, 65): (232, 193, 112),
    (190, 119, 43): (222, 158, 65),
    (32, 46, 55): (57, 74, 80),
    (21, 29, 40): (32, 46, 55),
    (16, 20, 31): (21, 29, 40),
    (9, 10, 20): (16, 20, 31),
}


@dataclass
class SpriteButton:
    """Interactive sprite button with hover state, drop shadow, and scaled hitbox."""

    name: str
    orig_img: pygame.Surface
    hover_img: pygame.Surface
    rect: pygame.Rect
    shadow_img: pygame.Surface
    shadow_rect: pygame.Rect
    hitbox: pygame.Rect
    is_hovered: bool = False

    def draw(self, display: pygame.Surface) -> None:
        img = self.hover_img if self.is_hovered else self.orig_img
        display.blit(self.shadow_img, self.shadow_rect)
        display.blit(img, self.rect)


class SpriteButtonGroup:
    """Collection of SpriteButtons loaded from a single spritesheet."""

    def __init__(
        self,
        image_path: Path,
        order: Sequence[str],
        positions: Mapping[str, Sequence[int]],
        shadow_offset: Sequence[int],
        hitbox_scale: int,
        hover_palette: dict[tuple[int, ...], tuple[int, ...]] | None = None,
        screen_to_logical: Callable[[tuple[float, float]], tuple[float, float]] | None = None,
    ) -> None:
        spriteset = pygame.image.load(str(image_path))
        images = clip_set_to_list(spriteset)
        palette = hover_palette if hover_palette is not None else DEFAULT_HOVER_PALETTE
        self._to_logical = screen_to_logical or (lambda p: p)

        self.buttons: dict[str, SpriteButton] = {}
        for name, img in zip(order, images):
            hover_img = palette_swap(img.convert(), palette)
            img_rect = pygame.Rect(tuple(positions[name]), img.get_size())
            shadow_img, shadow_rect = get_shadow(img, img_rect, shadow_offset)
            hitbox = pygame.Rect(
                img_rect.x * hitbox_scale,
                img_rect.y * hitbox_scale,
                img_rect.width * hitbox_scale,
                img_rect.height * hitbox_scale,
            )
            self.buttons[name] = SpriteButton(
                name=name,
                orig_img=img,
                hover_img=hover_img,
                rect=img_rect,
                shadow_img=shadow_img,
                shadow_rect=shadow_rect,
                hitbox=hitbox,
            )

    def draw(self, display: pygame.Surface) -> None:
        for button in self.buttons.values():
            button.draw(display)

    def get_pressed(self, event: pygame.event.Event) -> str | None:
        if event.type == pygame.MOUSEBUTTONUP:
            mouse_pos = self._to_logical(pygame.mouse.get_pos())
            for name, button in self.buttons.items():
                if button.hitbox.collidepoint(mouse_pos):
                    return name
        return None

    def handle_mousemotion(self, event: pygame.event.Event) -> None:
        if event.type == pygame.MOUSEMOTION:
            mouse_pos = self._to_logical(pygame.mouse.get_pos())
            for button in self.buttons.values():
                button.is_hovered = button.hitbox.collidepoint(mouse_pos)


class AnimatedTitle:
    """Reusable animated title banner with drop shadow and animation toggle."""

    def __init__(
        self,
        image_path: Path,
        position: Sequence[int],
        shadow_offset: Sequence[int],
        scale: int = 2,
        frame_duration: int = 5,
        shadow_color: tuple[int, int, int] = (87, 114, 119),
    ) -> None:
        animation_set = pygame.image.load(str(image_path))
        self.idx = 0
        self._anim_timer = 0.0
        self.frame_interval = frame_duration / 30.0
        self.frames: list[
            tuple[pygame.Surface, pygame.Rect, pygame.Surface, pygame.Rect]
        ] = []

        for img in clip_set_to_list(animation_set):
            img_rect = pygame.Rect(tuple(position), img.get_size())
            shadow_img, shadow_rect = get_shadow(img, img_rect, shadow_offset, shadow_color)
            wd, ht = img.get_size()
            size = (wd * scale, ht * scale)
            self.frames.append(
                (
                    pygame.transform.scale(img, size),
                    img_rect,
                    pygame.transform.scale(shadow_img, size),
                    shadow_rect,
                )
            )

    def update(self, dt: float, animate: bool) -> None:
        """Advance animation timer using `dt` (seconds)."""
        if not animate:
            self.idx = 0
            self._anim_timer = 0.0
            return
        self._anim_timer += dt
        if self._anim_timer >= self.frame_interval:
            steps = int(self._anim_timer // self.frame_interval)
            self._anim_timer -= steps * self.frame_interval
            self.idx = (self.idx + steps) % len(self.frames)

    def draw(self, display: pygame.Surface, animate: bool) -> None:
        """Draw the current title frame onto `display`."""
        frame_index = self.idx if animate else 0
        img, img_rect, shadow_img, shadow_rect = self.frames[frame_index]
        display.blit(shadow_img, shadow_rect)
        display.blit(img, img_rect)


def get_scaled_mouse_pos(enlarge: int) -> tuple[float, float]:
    """Return mouse position mapped into 640x360 logical coordinates."""
    mx, my = pygame.mouse.get_pos()
    return (mx / enlarge, my / enlarge)


def check_hover_collision(rect: pygame.Rect, enlarge: int) -> bool:
    """Return True if the logical mouse cursor is inside `rect`."""
    return rect.collidepoint(get_scaled_mouse_pos(enlarge))
