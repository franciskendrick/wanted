"""Pause overlay scene."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pygame

from wanted.core.config import IMAGES_DIR
from wanted.core.scene import Scene
from wanted.core.sprites import get_shadow
from wanted.ui.widgets import AnimatedTitle, SpriteButtonGroup

if TYPE_CHECKING:
    from wanted.app import AppContext


class PauseScene(Scene):
    """Pause menu overlay showing current score/time and navigation buttons."""

    def __init__(self, ctx: AppContext) -> None:
        self.ctx = ctx
        pause_data = ctx.game_data["Pause"]
        self.enlarge = pause_data["enlarge"]
        wd, ht = ctx.window.rect.size
        self.surface = pygame.Surface((wd // self.enlarge, ht // self.enlarge)).convert_alpha()
        self.rect = pygame.Rect((0, 0), self.surface.get_size())

        win_img = pygame.image.load(str(IMAGES_DIR / "pause" / "window.png"))
        win_rect = pygame.Rect(tuple(pause_data["Window_position"]), win_img.get_rect().size)
        win_shadow, win_shadow_rect = get_shadow(
            win_img, win_rect, pause_data["OutsideShadow_offset"]
        )
        self.panel = (win_img, win_rect, win_shadow, win_shadow_rect)

        box_img = pygame.image.load(str(IMAGES_DIR / "pause" / "status_box.png"))
        box_rect = pygame.Rect(tuple(pause_data["StatBox_position"]), box_img.get_rect().size)
        box_shadow, box_shadow_rect = get_shadow(
            box_img, box_rect, pause_data["InsideShadow_offset"]
        )
        self.stat_box = (box_img, box_rect, box_shadow, box_shadow_rect)

        self.title = AnimatedTitle(
            IMAGES_DIR / "pause" / "paused_animation.png",
            pause_data["PausedTitle_position"],
            pause_data["InsideShadow_offset"],
            scale=2,
        )
        self.buttons = SpriteButtonGroup(
            image_path=IMAGES_DIR / "pause" / "buttons.png",
            order=["play", "restart", "options", "menu"],
            positions=pause_data["Buttons_position"],
            shadow_offset=pause_data["InsideShadow_offset"],
            hitbox_scale=self.enlarge,
            screen_to_logical=ctx.window.screen_to_logical,
        )

        self.score_text = "0"
        self.score_pos = pause_data["StatsFont_position"]["score"]
        self.time_parts: list[tuple[str, pygame.Rect]] = []

    def on_enter(self, **kwargs: Any) -> None:
        self._refresh_stats()
        for btn in self.buttons.buttons.values():
            btn.is_hovered = False

    def _refresh_stats(self) -> None:
        game_scene = self.ctx.scenes._registry["game"]
        self.score_text = f"{game_scene.level:,}"
        mins, secs = divmod(game_scene.time_left, 60)
        hours, mins = divmod(mins, 60)
        segments = [[str(hours), "H,"], [str(mins), "M,"], [str(secs), "S"]]

        parts: list[tuple[str, pygame.Rect]] = []
        base_pos = self.ctx.game_data["Pause"]["StatsFont_position"]["time"]
        for value, unit in segments:
            if value != "0":
                for token in (value, unit):
                    pos = base_pos if not parts else [parts[-1][1].right, parts[-1][1].y]
                    rect = self.ctx.font.get_font_rect(token, pos, enlarge=1)
                    parts.append((token, rect))
        self.time_parts = parts

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.ctx.scenes.pop()
            return

        pressed = self.buttons.get_pressed(event)
        if pressed == "play":
            self.ctx.audio.play_button_click()
            self.ctx.scenes.pop()
        elif pressed == "restart":
            self.ctx.audio.play_button_click()
            self.ctx.scenes.switch("game", reset=True)
        elif pressed == "options":
            self.ctx.audio.play_button_click()
            self.ctx.scenes.push("options")
        elif pressed == "menu":
            self.ctx.audio.play_button_click()
            self.ctx.scenes.switch("menu")

        self.buttons.handle_mousemotion(event)

    def update(self, dt: float) -> None:
        self.ctx.cursor.update()
        self.title.update(dt, self.ctx.settings.toggles["animation"])

    def draw(self, display: pygame.Surface) -> None:
        game_scene = self.ctx.scenes._registry["game"]
        game_scene.draw_world_only(display, draw_entities=False)

        self.surface.fill((0, 0, 0, 100))
        img, rect, shadow, srect = self.panel
        self.surface.blit(shadow, srect)
        self.surface.blit(img, rect)

        self.title.draw(self.surface, self.ctx.settings.toggles["animation"])

        b_img, b_rect, b_shadow, b_srect = self.stat_box
        self.surface.blit(b_shadow, b_srect)
        self.surface.blit(b_img, b_rect)
        self.ctx.font.render_font(
            self.surface, self.score_text, self.score_pos, color="dark_green", enlarge=1
        )
        for i, (token, trect) in enumerate(self.time_parts):
            color = "dark_green" if i % 2 == 0 else "black"
            self.ctx.font.render_font(
                self.surface, token, (trect.x, trect.y), color=color, enlarge=1
            )

        self.buttons.draw(self.surface)
        scaled = pygame.transform.scale(self.surface, display.get_size())
        display.blit(scaled, self.rect)
        self.ctx.cursor.draw("not_game", display)
