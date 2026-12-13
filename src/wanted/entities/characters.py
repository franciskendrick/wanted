"""Entity, Civilian, and Target classes for gameplay spawning and hitboxes."""

from __future__ import annotations

import random
from collections.abc import Sequence
from typing import Any

import pygame

from wanted.core.config import IMAGES_DIR
from wanted.core.sprites import clip, clip_set_to_list
from wanted.core.window import Window


def get_character_spriteset(
    full_spriteset: pygame.Surface,
    entity_type: int,
    entity_data: dict[str, Any],
) -> pygame.Surface:
    """Slice the horizontal spriteset strip for a given character `entity_type`."""
    y, ht = entity_data["Spriteset_redSeparator"][entity_type]
    return clip(full_spriteset, (0, y), (full_spriteset.get_width(), ht))


def get_character_images(
    spriteset: pygame.Surface,
    actions: Sequence[str],
    entity_type: int,
    entity_data: dict[str, Any],
) -> dict[str, list[pygame.Surface]]:
    """Slice idle/walk animation frames for a character spriteset."""
    images: dict[str, list[pygame.Surface]] = {}
    separators = entity_data["Spriteset_greenSeparator"][entity_type]
    for idx, (left_sep, right_sep) in enumerate(separators):
        action_set = clip(spriteset, (left_sep, 0), (right_sep, spriteset.get_height()))
        images[actions[idx]] = clip_set_to_list(action_set)
    return images


class Entity:
    """Base animated character with non-overlapping spawn placement and hitboxes."""

    def __init__(
        self,
        entity_type: int,
        entities: Sequence[Entity],
        level: int,
        window: Window,
        entity_data: dict[str, Any],
    ) -> None:
        self.type = entity_type
        self.window = window
        self.entity_data = entity_data
        self.idx = 0
        self.status = "idle" if 0 <= level < 10 else "walk"
        self.vels: Sequence[float] = (0, 0)
        self.direction = "right"
        self.head_offset = 0
        self.body_offset = 0
        self.rect = pygame.Rect(0, 0, 1, 1)

        self._init_images()
        self._init_rect(entities)
        self._init_offset()
        self._init_direction_velocity(level)
        self._init_hitbox()

    def _init_images(self) -> None:
        full_spriteset = pygame.image.load(str(IMAGES_DIR / "sprites" / "sprites.png"))
        spriteset = get_character_spriteset(full_spriteset, self.type, self.entity_data)
        self.images = get_character_images(
            spriteset, ["idle", "walk"], self.type, self.entity_data
        )

    def _init_rect(self, entities: Sequence[Entity], max_attempts: int = 200) -> None:
        wd, ht = self.images[self.status][self.idx].get_rect().size
        max_x = max(1, self.window.game_rect.width - wd)
        max_y = max(0, self.window.game_rect.height - ht)

        for _ in range(max_attempts):
            x = random.randint(1, max_x)
            y = random.randint(0, max_y)
            candidate = pygame.Rect(x, y, wd, ht)
            if not any(candidate.colliderect(entity.rect) for entity in entities):
                self.rect = candidate
                return

        self.rect = pygame.Rect(random.randint(1, max_x), random.randint(0, max_y), wd, ht)

    def _init_offset(self) -> None:
        self.offsets = {
            "hitbox": self.entity_data["RectToHitbox_offset"][self.type],
            "left_turn": self.entity_data["LeftTurn_offset"][self.type],
        }

    def _init_direction_velocity(self, level: int) -> None:
        if self.status == "idle":
            self.idle_facing()
            self.animation_speed = 5
        else:
            walk_level = level - 10
            vel_idx = walk_level if walk_level <= 4 else 4
            choices = self.entity_data["Movement_velocities"][vel_idx]
            self.vels = list(random.choice(choices))
            self.walk_facing()
            self.animation_speed = self.entity_data["Animation_speed"][str(vel_idx)]

    def _init_hitbox(self) -> None:
        x_offset, y_offset = self.offsets["hitbox"]
        self.headbox_data = {
            "x": self.rect.x + x_offset,
            "y": self.rect.y + y_offset,
            "size": [11, 9],
        }
        self.bodybox_data = {
            "x": self.headbox_data["x"] + 1,
            "y": self.headbox_data["y"] + self.headbox_data["size"][1],
            "size": [8, 7],
        }
        self.update_hitbox()

    def draw(self, display: pygame.Surface) -> None:
        """Draw animated or static frame onto `display`."""
        imgs = self.images[self.status]
        if self.window.settings.toggles["animation"]:
            if self.idx >= len(imgs) * self.animation_speed:
                self.idx = 0
            img = imgs[self.idx // self.animation_speed]
            self.idx += 1
        else:
            self.idx = 0
            img = imgs[0]

        if self.direction == "left":
            img = pygame.transform.flip(img, True, False)

        display.blit(img, self.rect)

    def update(self) -> None:
        """Advance movement and sync hitboxes."""
        if self.status == "walk":
            self._movement()
            self.walk_facing()
        self._init_hitbox()

    def _movement(self) -> None:
        x_vel, y_vel = self.vels
        self.rect.x += int(x_vel * self.window.dt)
        self.rect.y += int(y_vel * self.window.dt)

        max_right = self.window.game_rect.right - self.window.game_rect.x
        if self.rect.left <= 0:
            self.rect.left = 0
            x_vel = -x_vel
        elif self.rect.right >= max_right:
            self.rect.right = max_right
            x_vel = -x_vel

        if self.rect.top <= self.window.game_rect.top:
            self.rect.top = self.window.game_rect.top
            y_vel = -y_vel
        elif self.rect.bottom >= self.window.game_rect.bottom:
            self.rect.bottom = self.window.game_rect.bottom
            y_vel = -y_vel

        self.vels = (x_vel, y_vel)

    def idle_facing(self) -> None:
        self.direction = random.choice(["left", "right"])
        self._apply_facing_offsets()

    def walk_facing(self) -> None:
        self.direction = "right" if self.vels[0] > 0 else "left"
        self._apply_facing_offsets()

    def _apply_facing_offsets(self) -> None:
        if self.direction == "right":
            self.head_offset = 0
            self.body_offset = 0
        else:
            self.head_offset = self.offsets["left_turn"][0] * self.window.enlarge
            self.body_offset = self.offsets["left_turn"][1] * self.window.enlarge

    def update_hitbox(self) -> None:
        enlarge = self.window.enlarge
        self.head_hitbox = pygame.Rect(
            self.headbox_data["x"] * enlarge + self.head_offset,
            self.headbox_data["y"] * enlarge,
            self.headbox_data["size"][0] * enlarge,
            self.headbox_data["size"][0] * enlarge,
        )
        self.body_hitbox = pygame.Rect(
            self.bodybox_data["x"] * enlarge + self.body_offset,
            self.bodybox_data["y"] * enlarge,
            self.bodybox_data["size"][0] * enlarge,
            self.bodybox_data["size"][0] * enlarge,
        )


class Civilian(Entity):
    """Non-target bystander entity."""

    def __init__(
        self,
        entities: Sequence[Entity],
        types: Sequence[int],
        level: int,
        window: Window,
        entity_data: dict[str, Any],
    ) -> None:
        super().__init__(random.choice(types), entities, level, window, entity_data)


class Target(Entity):
    """Wanted target entity."""

    def __init__(
        self,
        entities: Sequence[Entity],
        entity_type: int,
        level: int,
        window: Window,
        entity_data: dict[str, Any],
    ) -> None:
        super().__init__(entity_type, entities, level, window, entity_data)
