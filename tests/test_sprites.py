"""Tests for sprite clipping and color swapping utilities."""

import pygame

from wanted.core.sprites import clip_set_to_dict, clip_set_to_list, color_swap, separate_by_color


def _make_marked_spriteset() -> pygame.Surface:
    surf = pygame.Surface((10, 5), pygame.SRCALPHA)
    surf.fill((0, 0, 0, 0))
    # Sprite 1 at (1, 1) size 2x2: magenta at (0, 0), cyan at (3, 0) and (0, 3)
    surf.set_at((0, 0), (255, 0, 255, 255))
    surf.set_at((3, 0), (0, 255, 255, 255))
    surf.set_at((0, 3), (0, 255, 255, 255))
    surf.fill((255, 255, 255, 255), pygame.Rect(1, 1, 2, 2))
    return surf


def test_clip_set_to_list_and_dict() -> None:
    pygame.init()
    surf = _make_marked_spriteset()
    imgs = clip_set_to_list(surf)
    assert len(imgs) == 1
    assert imgs[0].get_size() == (2, 2)

    mapped = clip_set_to_dict(surf, ["first"])
    assert list(mapped.keys()) == ["first"]
    assert mapped["first"].get_size() == (2, 2)


def test_color_swap_replaces_target_color() -> None:
    pygame.init()
    surf = pygame.Surface((2, 2))
    surf.fill((10, 20, 30))
    swapped = color_swap(surf, (10, 20, 30), (100, 150, 200))
    assert swapped.get_at((0, 0))[:3] == (100, 150, 200)


def test_separate_by_color_splits_horizontal_strips() -> None:
    pygame.init()
    surf = pygame.Surface((4, 6), pygame.SRCALPHA)
    surf.set_at((0, 2), (255, 0, 0, 255))
    surf.set_at((0, 5), (255, 0, 0, 255))
    strips = separate_by_color(surf, ["top", "bottom"], (255, 0, 0, 255))
    assert strips["top"].get_size() == (4, 2)
    assert strips["bottom"].get_size() == (4, 2)
