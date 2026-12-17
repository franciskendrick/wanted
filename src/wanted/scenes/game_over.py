"""Game Over scene with drop animation and final stats."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pygame

from wanted.core.config import IMAGES_DIR
from wanted.core.scene import Scene
from wanted.core.sprites import clip_set_to_list, get_shadow
from wanted.ui.widgets import AnimatedTitle, SpriteButtonGroup

if TYPE_CHECKING:
    from wanted.app import AppContext


class GameOverScene(Scene):
    """Displays drop animation, final score/high-score/time, and replay buttons."""

    def __init__(self, ctx: AppContext) -> None:
        self.ctx = ctx
        go_data = ctx.game_data["GameOver"]
        self.enlarge = go_data["enlarge"]
        wd, ht = ctx.window.rect.size
        self.surface = pygame.Surface((wd // self.enlarge, ht // self.enlarge)).convert_alpha()
        self.rect = pygame.Rect((0, 0), self.surface.get_size())

        win_img = pygame.image.load(str(IMAGES_DIR / "game_over" / "window.png"))
        win_rect = pygame.Rect(tuple(go_data["Window_position"]), win_img.get_rect().size)
        win_shadow, win_shadow_rect = get_shadow(
            win_img, win_rect, go_data["OutsideShadow_offset"]
        )
        self.panel = (win_img, win_rect, win_shadow, win_shadow_rect)

        box_img = pygame.image.load(str(IMAGES_DIR / "game_over" / "status_box.png"))
        box_rect = pygame.Rect(tuple(go_data["StatBox_position"]), box_img.get_rect().size)
        box_shadow, box_shadow_rect = get_shadow(
            box_img, box_rect, go_data["InsideShadow_offset"]
        )
        self.stat_box = (box_img, box_rect, box_shadow, box_shadow_rect)

        self.title = AnimatedTitle(
            IMAGES_DIR / "game_over" / "gameover_animation.png",
            go_data["GameOverTitle_position"],
            go_data["InsideShadow_offset"],
            scale=2,
        )
        self.buttons = SpriteButtonGroup(
            image_path=IMAGES_DIR / "game_over" / "buttons.png",
            order=["play", "options", "menu"],
            positions=go_data["Buttons_position"],
            shadow_offset=go_data["InsideShadow_offset"],
            hitbox_scale=self.enlarge,
            screen_to_logical=ctx.window.screen_to_logical,
        )

        drop_set = pygame.image.load(str(IMAGES_DIR / "game_over" / "drop_animation.png"))
        self.drop_frames = clip_set_to_list(drop_set)
        self.drop_pos = [ctx.window.game_rect.x // self.enlarge, 0]
        self.drop_idx = 0
        self.drop_timer = 0.0
        self.animating = False

        self.score_text = "0"
        self.high_score_text = "0"
        self.end_time_parts: list[tuple[str, pygame.Rect]] = []

    def on_enter(self, **kwargs: Any) -> None:
        game_scene = self.ctx.scenes._registry["game"]
        for entity in [*game_scene.civilians, game_scene.target]:
            if entity is not None:
                entity.status = "idle"
                entity.animation_speed = 5

        self.score_text = f"{game_scene.level:,}"
        self.high_score_text = f"{self.ctx.settings.high_score}"

        mins, secs = divmod(game_scene.end_time, 60)
        hours, mins = divmod(mins, 60)
        segments = [[str(hours), "H,"], [str(mins), "M,"], [str(secs), "S,"]]
        filtered = [
            seg
            for idx, seg in enumerate(segments)
            if seg[0] != "0" or (idx == 2 and not any(s[0] != "0" for s in segments[:2]))
        ]
        filtered[-1][1] = filtered[-1][1][0]

        parts: list[tuple[str, pygame.Rect]] = []
        base_pos = self.ctx.game_data["GameOver"]["StatsFont_position"]["end_time"]
        for value, unit in filtered:
            for token in (value, unit):
                pos = base_pos if not parts else [parts[-1][1].right, parts[-1][1].y]
                rect = self.ctx.font.get_font_rect(token, pos, enlarge=1)
                parts.append((token, rect))
        self.end_time_parts = parts

        self.drop_idx = 0
        self.drop_timer = 0.0
        self.animating = bool(self.ctx.settings.toggles["animation"])
        for btn in self.buttons.buttons.values():
            btn.is_hovered = False

    def handle_event(self, event: pygame.event.Event) -> None:
        if not self.animating:
            pressed = self.buttons.get_pressed(event)
            if pressed == "play":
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
        animate = self.ctx.settings.toggles["animation"]
        self.title.update(dt, animate)
        if self.animating and animate:
            frame_interval = 3 / self.ctx.window.BASELINE_FPS
            self.drop_timer += dt
            while self.drop_timer >= frame_interval and self.animating:
                self.drop_timer -= frame_interval
                if self.drop_idx + 1 >= len(self.drop_frames):
                    self.drop_idx = len(self.drop_frames) - 1
                    self.animating = False
                else:
                    self.drop_idx += 1

    def draw(self, display: pygame.Surface) -> None:
        game_scene = self.ctx.scenes._registry["game"]
        game_scene.draw_world_only(display)

        self.surface.fill((0, 0, 0, 100))
        if self.animating:
            self._draw_drop_animation()
        else:
            img, rect, shadow, srect = self.panel
            self.surface.blit(shadow, srect)
            self.surface.blit(img, rect)
            self.title.draw(self.surface, self.ctx.settings.toggles["animation"])

            b_img, b_rect, b_shadow, b_srect = self.stat_box
            self.surface.blit(b_shadow, b_srect)
            self.surface.blit(b_img, b_rect)

            pos_cfg = self.ctx.game_data["GameOver"]["StatsFont_position"]
            self.ctx.font.render_font(
                self.surface, self.score_text, pos_cfg["score"], color="dark_green", enlarge=1
            )
            self.ctx.font.render_font(
                self.surface,
                self.high_score_text,
                pos_cfg["high_score"],
                color="dark_green",
                enlarge=1,
            )
            for i, (token, trect) in enumerate(self.end_time_parts):
                color = "dark_green" if i % 2 == 0 else "black"
                self.ctx.font.render_font(
                    self.surface, token, (trect.x, trect.y), color=color, enlarge=1
                )
            self.buttons.draw(self.surface)

        scaled = pygame.transform.scale(self.surface, display.get_size())
        display.blit(scaled, self.rect)
        self.ctx.cursor.draw("not_game", display)

    def _draw_drop_animation(self) -> None:
        frame_i = self.drop_idx
        self.surface.blit(self.drop_frames[frame_i], self.drop_pos)

        motion_cfg = self.ctx.game_data["GameOver"]["StatsFont_position_OnMotion"][frame_i]
        if motion_cfg is not None:
            for name, pos in motion_cfg.items():
                if name == "score":
                    self.ctx.font.render_font(
                        self.surface, self.score_text, pos, color="dark_green", enlarge=1
                    )
                elif name == "high_score":
                    self.ctx.font.render_font(
                        self.surface, self.high_score_text, pos, color="dark_green", enlarge=1
                    )
                elif name == "end_time":
                    y = pos[1]
                    for i, (token, trect) in enumerate(self.end_time_parts):
                        color = "dark_green" if i % 2 == 0 else "black"
                        self.ctx.font.render_font(
                            self.surface, token, (trect.x, y), color=color, enlarge=1
                        )
