"""Pure Pygame surface clipping, palette swapping, and shadow helpers."""

from __future__ import annotations

from collections.abc import Sequence

import pygame


def clip(
    surface: pygame.Surface,
    pos: tuple[int, int],
    size: tuple[int, int],
) -> pygame.Surface:
    """Return a subsurface clipped to (pos, size)."""
    clip_rect = pygame.Rect(pos, size)
    surface.set_clip(clip_rect)
    return surface.subsurface(surface.get_clip())


def clip_set_to_list(spriteset: pygame.Surface) -> list[pygame.Surface]:
    """Extract sprites bounded by magenta (top-left) and cyan (edges) markers."""
    images: list[pygame.Surface] = []
    width, height = spriteset.get_size()

    for y in range(height):
        for x in range(width):
            if spriteset.get_at((x, y)) == (255, 0, 255, 255):
                wd = 0
                while x + wd + 1 < width:
                    wd += 1
                    if spriteset.get_at((x + wd, y)) == (0, 255, 255, 255):
                        break

                ht = 0
                while y + ht + 1 < height:
                    ht += 1
                    if spriteset.get_at((x, y + ht)) == (0, 255, 255, 255):
                        break

                images.append(clip(spriteset, (x + 1, y + 1), (wd - 1, ht - 1)))

    return images


def clip_set_to_dict(
    spriteset: pygame.Surface,
    order: Sequence[str],
) -> dict[str, pygame.Surface]:
    """Clip a spriteset into a mapping keyed by `order`."""
    return dict(zip(order, clip_set_to_list(spriteset)))


def clip_font_to_dict(
    font_set: pygame.Surface,
    order: Sequence[str],
) -> dict[str, pygame.Surface]:
    """Clip a bitmap font strip separated by top-row red pixels."""
    characters: dict[str, pygame.Surface] = {}
    char_wd = 0
    count = 0

    for x in range(font_set.get_width()):
        if font_set.get_at((x, 0)) == (255, 0, 0, 255):
            img = clip(font_set, (x - char_wd, 0), (char_wd, font_set.get_height()))
            characters[order[count]] = img
            char_wd = 0
            count += 1
        else:
            char_wd += 1

    return characters


def separate_by_color(
    surface: pygame.Surface,
    order: Sequence[str],
    marker_color: tuple[int, int, int, int],
) -> dict[str, pygame.Surface]:
    """Slice horizontal strips separated by `marker_color` pixels along column 0."""
    strips: dict[str, pygame.Surface] = {}
    current_ht = 0
    idx = 0
    width = surface.get_width()

    for y in range(surface.get_height()):
        if surface.get_at((0, y)) == marker_color:
            strips[order[idx]] = clip(surface, (0, y - current_ht), (width, current_ht))
            current_ht = 0
            idx += 1
        else:
            current_ht += 1

    return strips


def separate_cols_by_color(
    surface: pygame.Surface,
    order: Sequence[str],
    marker_color: tuple[int, int, int, int],
) -> dict[str, pygame.Surface]:
    """Slice vertical strips separated by `marker_color` pixels along row 0."""
    strips: dict[str, pygame.Surface] = {}
    current_wd = 0
    idx = 0
    height = surface.get_height()

    for x in range(surface.get_width()):
        if surface.get_at((x, 0)) == marker_color:
            strips[order[idx]] = clip(surface, (x - current_wd, 0), (current_wd, height))
            current_wd = 0
            idx += 1
        else:
            current_wd += 1

    return strips


def separate_rows(
    spriteset: pygame.Surface,
    order: Sequence[str],
    row_offsets: Sequence[Sequence[int]],
) -> dict[str, pygame.Surface]:
    """Slice horizontal strips from a spriteset using [y, height] pairs."""
    width = spriteset.get_width()
    return {
        name: clip(spriteset, (0, y), (width, ht))
        for name, (y, ht) in zip(order, row_offsets)
    }


def separate_cols(
    strip: pygame.Surface,
    order: Sequence[str],
    col_offsets: Sequence[Sequence[int]],
) -> dict[str, pygame.Surface]:
    """Slice vertical segments from a horizontal strip using [x, width] pairs."""
    height = strip.get_height()
    return {
        name: clip(strip, (x, 0), (wd, height))
        for name, (x, wd) in zip(order, col_offsets)
    }


def color_swap(
    img: pygame.Surface,
    old_color: tuple[int, ...],
    new_color: tuple[int, ...],
) -> pygame.Surface:
    """Replace `old_color` with `new_color` on a surface using colorkey blitting."""
    result = pygame.Surface(img.get_size())
    result.fill(new_color)
    img.set_colorkey(old_color)
    result.blit(img, (0, 0))
    return result


def palette_swap(
    img: pygame.Surface,
    palette: dict[tuple[int, ...], tuple[int, ...]],
) -> pygame.Surface:
    """Apply a dictionary of color replacements and set black as transparent colorkey."""
    result = img
    for old_color, new_color in palette.items():
        result = color_swap(result, old_color, new_color)
    result.set_colorkey((0, 0, 0))
    return result


def get_shadow(
    img: pygame.Surface,
    rect: pygame.Rect,
    shadow_offset: Sequence[int],
    shadow_color: tuple[int, int, int] = (87, 114, 119),
) -> tuple[pygame.Surface, pygame.Rect]:
    """Generate a solid-color drop shadow surface and offset rect for `img`."""
    handle_img = img.copy()
    palette: dict[tuple[int, ...], tuple[int, ...]] = {}
    for x in range(handle_img.get_width()):
        for y in range(handle_img.get_height()):
            color = handle_img.get_at((x, y))
            if color[3] != 0 and tuple(color) not in palette:
                palette[tuple(color)] = shadow_color

    x_offset, y_offset = shadow_offset
    shadow_rect = pygame.Rect(rect.x + x_offset, rect.y + y_offset, *rect.size)
    converted = handle_img.convert() if pygame.display.get_surface() else handle_img
    shadow = palette_swap(converted, palette)
    return shadow, shadow_rect
