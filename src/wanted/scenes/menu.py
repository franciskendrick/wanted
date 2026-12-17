"""Main menu scene."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pygame

from wanted.core.config import IMAGES_DIR
from wanted.core.scene import Scene
from wanted.core.sprites import clip, clip_set_to_list, get_shadow
from wanted.ui.widgets import AnimatedTitle, SpriteButtonGroup

if TYPE_CHECKING:
    from wanted.app import AppContext


MENU_HOVER_PALETTE: dict[tuple[int, ...], tuple[int, ...]] = {
    (232, 193, 112): (231, 213, 179),
    (222, 158, 65): (232, 193, 112),
    (190, 119, 43): (222, 158, 65),
    (9, 10, 20): (16, 20, 31),
}


def _slice_menu_suspects(
    spriteset: pygame.Surface,
    positions: list[list[int]],
    shadow_offset: list[int],
    shadow_color: tuple[int, int, int] = (87, 114, 119),
) -> list[list[tuple[pygame.Surface, pygame.Rect, pygame.Surface, pygame.Rect]]]:
    sets: list[pygame.Surface] = []
    last_sep = 0
    for y in range(spriteset.get_height()):
        if spriteset.get_at((0, y)) == (255, 0, 0, 255):
            sets.append(clip(spriteset, (0, last_sep), (spriteset.get_width(), y - last_sep)))
            last_sep = y + 1

    action_lists: list[list[pygame.Surface]] = []
    for strip in sets:
        current_wd = 0
        for x in range(strip.get_width()):
            if strip.get_at((x, 0)) == (0, 255, 0, 255):
                action_set = clip(strip, (x - current_wd, 0), (current_wd, strip.get_height()))
                action_lists.append(clip_set_to_list(action_set))
                break
            current_wd += 1

    suspects: list[list[tuple[pygame.Surface, pygame.Rect, pygame.Surface, pygame.Rect]]] = []
    for idx, imgs in enumerate(action_lists):
        frames = []
        for img in imgs:
            img_rect = pygame.Rect(tuple(positions[idx]), img.get_size())
            shadow_img, shadow_rect = get_shadow(img, img_rect, shadow_offset)
            shadow_img, shadow_rect = get_shadow(img, img_rect, shadow_offset, shadow_color)
            shadow_rect.height -= 1
            shadow_img = shadow_img.subsurface(
                pygame.Rect(0, 0, shadow_rect.width, shadow_rect.height)
            )
            frames.append((img, img_rect, shadow_img, shadow_rect))
        suspects.append(frames)
    return suspects


class MenuScene(Scene):
    """Main title menu with animated suspects and Play/Options buttons."""

    def __init__(self, ctx: AppContext) -> None:
        self.ctx = ctx
        menu_data = ctx.game_data["Menu"]
        enlarge = menu_data["enlarge"]
        wd, ht = ctx.window.rect.size
        self.surface = pygame.Surface((wd // enlarge, ht // enlarge))
        self.rect = pygame.Rect((0, 0), self.surface.get_size())

        self.title = AnimatedTitle(
            IMAGES_DIR / "menu" / "wanted_animation.png",
            menu_data["WantedTitle_position"],
            menu_data["Shadow_offset"],
            scale=3,
            shadow_color=(87, 114, 119),
        )
        self.buttons = SpriteButtonGroup(
            image_path=IMAGES_DIR / "menu" / "buttons.png",
            order=["play", "options", "tutorial"],
            positions=menu_data["Buttons_position"],
            shadow_offset=menu_data["Shadow_offset"],
            hitbox_scale=enlarge,
            hover_palette=MENU_HOVER_PALETTE,
            screen_to_logical=ctx.window.screen_to_logical,
        )
        spriteset = pygame.image.load(str(IMAGES_DIR / "sprites" / "sprites.png"))
        self.suspects = _slice_menu_suspects(
            spriteset,
            menu_data["Suspects_position"],
            menu_data["Shadow_offset"],
        )
        self.suspect_idx = 0
        self.suspect_timer = 0.0

    def on_enter(self, **kwargs: Any) -> None:
        for btn in self.buttons.buttons.values():
            btn.is_hovered = False

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            self.ctx.audio.play_button_click()
            self.ctx.scenes.switch("game", reset=True)
            return

        pressed = self.buttons.get_pressed(event)
        if pressed == "play":
            self.ctx.audio.play_button_click()
            self.ctx.scenes.switch("game", reset=True)
        elif pressed == "options":
            self.ctx.audio.play_button_click()
            self.ctx.scenes.push("options")

        self.buttons.handle_mousemotion(event)

    def update(self, dt: float) -> None:
        self.ctx.cursor.update()
        animate = self.ctx.settings.toggles["animation"]
        self.title.update(dt, animate)
        if not animate:
            self.suspect_idx = 0
            self.suspect_timer = 0.0
            return
        frame_interval = 5 / self.ctx.window.BASELINE_FPS
        self.suspect_timer += dt
        if self.suspect_timer >= frame_interval:
            steps = int(self.suspect_timer // frame_interval)
            self.suspect_timer -= steps * frame_interval
            self.suspect_idx = (self.suspect_idx + steps) % len(self.suspects[0])

    def draw(self, display: pygame.Surface) -> None:
        self.surface.fill(self.ctx.window.color)
        animate = self.ctx.settings.toggles["animation"]

        self.title.draw(self.surface, animate)
        self.buttons.draw(self.surface)
        self._draw_suspects(animate)

        scaled = pygame.transform.scale(self.surface, display.get_size())
        display.blit(scaled, self.rect)
        self.ctx.cursor.draw("not_game", display)

    def _draw_suspects(self, animate: bool) -> None:
        frame_i = self.suspect_idx if animate else 0
        for suspect in self.suspects:
            img, img_rect, shadow_img, shadow_rect = suspect[frame_i]
            self.surface.blit(shadow_img, shadow_rect)
            self.surface.blit(img, img_rect)
