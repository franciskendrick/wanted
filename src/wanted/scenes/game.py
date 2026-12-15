"""Active gameplay scene and sidebar HUD."""

from __future__ import annotations

import random
import time
from typing import TYPE_CHECKING, Any

import pygame

from wanted.core.config import IMAGES_DIR
from wanted.core.scene import Scene
from wanted.core.sprites import clip_set_to_list, get_shadow, palette_swap
from wanted.entities.characters import Civilian, Target
from wanted.ui.widgets import DEFAULT_HOVER_PALETTE, SpriteButton

if TYPE_CHECKING:
    from wanted.app import AppContext


class Sidebar:
    """Left-hand HUD showing wanted poster, stats, and pause button."""

    def __init__(self, ctx: AppContext) -> None:
        self.ctx = ctx
        sidebar_data = ctx.game_data["Sidebar"]
        self.enlarge = sidebar_data["enlarge"]
        self.display = pygame.Surface(
            (
                ctx.window.sidebar_rect.width // self.enlarge,
                ctx.window.sidebar_rect.height // self.enlarge,
            )
        )
        self.posters: list[tuple[pygame.Surface, pygame.Rect]] = []
        spriteset = pygame.image.load(str(IMAGES_DIR / "sidebar" / "posters.png"))
        for i, poster in enumerate(clip_set_to_list(spriteset)):
            rect = pygame.Rect(tuple(sidebar_data["Posters_position"][i]), poster.get_size())
            self.posters.append((poster, rect))

        self.target: Target | None = None
        self.target_img: pygame.Surface | None = None
        self.target_rect: pygame.Rect | None = None

        img = pygame.image.load(str(IMAGES_DIR / "sidebar" / "button.png"))
        wd, ht = img.get_rect().size
        resized = pygame.transform.scale(img, (wd * 2, ht * 2))
        hover_img = palette_swap(resized.convert(), DEFAULT_HOVER_PALETTE)
        img_rect = pygame.Rect(tuple(sidebar_data["PauseButton_position"]), resized.get_rect().size)
        shadow_img, shadow_rect = get_shadow(resized, img_rect, sidebar_data["Shadow_offset"])
        hitbox_scale = self.enlarge
        hitbox = pygame.Rect(
            img_rect.x * hitbox_scale,
            img_rect.y * hitbox_scale,
            img_rect.width * hitbox_scale,
            img_rect.height * hitbox_scale,
        )
        self.pause_button = SpriteButton(
            name="pause",
            orig_img=resized,
            hover_img=hover_img,
            rect=img_rect,
            shadow_img=shadow_img,
            shadow_rect=shadow_rect,
            hitbox=hitbox,
        )

    def target_update(self, target: Target) -> None:
        self.target = target
        pos = self.ctx.game_data["Sidebar"]["WantedPosterToSprite_position"][target.type]
        self.target_img = target.images["idle"][0]
        self.target_rect = pygame.Rect(tuple(pos), self.target_img.get_rect().size)

    def draw(self, display: pygame.Surface, level: int, remaining_time: int) -> None:
        self.display.fill(self.ctx.window.color)
        for poster, rect in self.posters:
            self.display.blit(poster, rect)
        if self.target_img is not None and self.target_rect is not None:
            self.display.blit(self.target_img, self.target_rect)

        font_pos = self.ctx.game_data["Sidebar"]["StatPosterFont_position"]
        self.ctx.font.render_font(self.display, f"{level:,}", font_pos["kills"], enlarge=1)

        mins, secs = divmod(remaining_time, 60)
        self.ctx.font.render_font(
            self.display,
            f"{str(mins).zfill(2)}:{str(secs).zfill(2)}",
            font_pos["time"],
            enlarge=1,
        )
        self.ctx.font.render_font(
            self.display,
            f"{self.ctx.settings.high_score}",
            font_pos["high_score"],
            enlarge=1,
        )

        self.pause_button.draw(self.display)
        wd, ht = self.display.get_size()
        resized = pygame.transform.scale(self.display, (wd * self.enlarge, ht * self.enlarge))
        display.blit(resized, self.ctx.window.sidebar_rect)


class GameScene(Scene):
    """Main gameplay loop: spawning, aiming, shooting, timer, and difficulty scaling."""

    def __init__(self, ctx: AppContext) -> None:
        self.ctx = ctx
        self.sidebar = Sidebar(ctx)
        self.display = pygame.Surface(ctx.window.game_rect.size)
        self.civilians: list[Civilian] = []
        self.target: Target | None = None
        self.level = 0
        self.end_time = 0
        self.time_left = 10
        self.time_of_start = time.time()
        self.lost = False
        self.civilian_population = 1
        self.types = list(range(8))
        self.time_modifications: list[list[Any]] = []
        self.alpha = 0
        self.sniper_light_radius = 75.0
        self.shaking = False
        self.shake_loop = 0
        self.mask = pygame.Surface(ctx.window.game_rect.size, pygame.SRCALPHA)
        self.mixed = pygame.Surface(ctx.window.game_rect.size, pygame.SRCALPHA)

    @property
    def rect_resized(self) -> pygame.Rect:
        gr = self.ctx.window.game_rect
        e = self.ctx.window.enlarge
        return pygame.Rect(gr.x * e, gr.y * e, gr.width * e, gr.height * e)

    def reset_game(self) -> None:
        self.level = 0
        self.end_time = 0
        self.time_left = 10
        self.time_of_start = time.time()
        self.lost = False
        self.civilian_population = 1
        self.time_modifications = []
        self.alpha = 0
        self.sniper_light_radius = 75.0
        self.shaking = False
        self.shake_loop = 0
        self.spawn_entities()

    def on_enter(self, **kwargs: Any) -> None:
        if kwargs.get("reset", False) or self.target is None:
            self.reset_game()
        else:
            self.time_of_start = time.time()

    def on_resume(self) -> None:
        self.time_of_start = time.time()
        self.sidebar.pause_button.is_hovered = False

    def spawn_entities(self) -> None:
        target_type = random.choice(self.types)
        civilian_types = [t for t in self.types if t != target_type]

        if 0 < self.level < 10:
            self.civilian_population += 20
        elif 15 < self.level <= 25:
            self.alpha += 25
        elif 25 < self.level <= 33:
            self.sniper_light_radius -= 2.5

        entity_data = self.ctx.game_data["Entities"]
        self.civilians = []
        for _ in range(self.civilian_population):
            self.civilians.append(
                Civilian(self.civilians, civilian_types, self.level, self.ctx.window, entity_data)
            )
        self.target = Target(
            self.civilians, target_type, self.level, self.ctx.window, entity_data
        )
        self.sidebar.target_update(self.target)

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.ctx.audio.play_pause()
            self.ctx.scenes.push("pause")
            return

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            logical_pos = self.ctx.window.screen_to_logical(pygame.mouse.get_pos())
            if self.ctx.window.game_rect.collidepoint(logical_pos):
                if self._shoot():
                    self.spawn_entities()

        if event.type == pygame.MOUSEBUTTONUP:
            logical_pos = self.ctx.window.screen_to_logical(pygame.mouse.get_pos())
            if self.sidebar.pause_button.hitbox.collidepoint(logical_pos):
                self.ctx.audio.play_pause()
                self.sidebar.pause_button.is_hovered = False
                self.ctx.scenes.push("pause")
                return

        if event.type == pygame.MOUSEMOTION:
            logical_pos = self.ctx.window.screen_to_logical(pygame.mouse.get_pos())
            self.sidebar.pause_button.is_hovered = (
                self.sidebar.pause_button.hitbox.collidepoint(logical_pos)
            )

    def _shoot(self) -> bool:
        if self.target is None:
            return False

        self.ctx.audio.play_gunshot()
        self.shaking = True
        self.shake_loop += 1

        mouse_center = (
            self.ctx.crosshair.rect.centerx - self.ctx.window.game_rect.x,
            self.ctx.crosshair.rect.centery,
        )

        if self.target.head_hitbox.collidepoint(mouse_center):
            time_mod = "+5"
            is_hit = True
        elif self.target.body_hitbox.collidepoint(mouse_center):
            time_mod = "+3"
            is_hit = True
        else:
            hit_civilian = any(
                c.head_hitbox.collidepoint(mouse_center)
                or c.body_hitbox.collidepoint(mouse_center)
                for c in self.civilians
            )
            time_mod = "-5" if hit_civilian else "-3"
            is_hit = False

        if is_hit:
            self.level += 1
        if self.level > self.ctx.settings.high_score:
            self.ctx.settings.high_score = self.level

        time_pos = [mouse_center[0] - 9, mouse_center[1] - 6]
        color = "light_green" if int(time_mod) > 0 else "red"
        self.time_modifications.append([time_mod, time_pos, color, 255, 0])

        self.time_left = max(0, self.time_left + int(time_mod))
        self.time_of_start = time.time()
        return is_hit

    def update(self, dt: float) -> None:
        for civilian in self.civilians:
            civilian.update()
        if self.target is not None:
            self.target.update()
        self.ctx.cursor.update()
        self.ctx.crosshair.update()

        self.mask.fill((0, 0, 0, self.alpha))
        if self.shaking:
            if 0 < self.shake_loop < 2:
                self.shake_loop += 1
            else:
                self.shaking = False
                self.shake_loop = 0

        if self.time_left > 0:
            if (time.time() - self.time_of_start) * 1000 > 1000:
                self.time_left -= 1
                self.end_time += 1
                self.time_of_start = time.time()
        else:
            self.lost = True
            self.ctx.audio.play_gameover()
            self.ctx.scenes.switch("game_over")
            return

        self.time_modifications = [tm for tm in self.time_modifications if tm[3] > 0]

    def draw(self, display: pygame.Surface) -> None:
        self.draw_world_only(display)
        self.ctx.crosshair.draw("game", display)
        self.ctx.cursor.draw("game", display)

    def draw_world_only(self, display: pygame.Surface, draw_entities: bool = True) -> None:
        """Render gameplay area and sidebar (entities can be hidden on pause)."""
        self.display.fill(self.ctx.window.color)
        if draw_entities:
            for civilian in self.civilians:
                civilian.draw(self.display)
            if self.target is not None:
                self.target.draw(self.display)

        if self.shaking:
            self.ctx.window.game_rect.y -= 2

        center = (
            self.ctx.crosshair.rect.centerx - self.ctx.window.game_rect.x,
            self.ctx.crosshair.rect.centery,
        )
        pygame.draw.circle(self.mask, (9, 10, 20, 0), center, self.sniper_light_radius)
        self.mixed.blit(
            self.mask,
            self.ctx.window.game_rect,
            special_flags=pygame.BLEND_RGBA_MULT,
        )
        self.display.blit(self.mask, (0, 0))

        for mod in self.time_modifications:
            text, pos, color, alpha, loop_count = mod
            self.ctx.font.render_font(self.display, text, pos, color, alpha)
            if loop_count >= 15:
                mod[3] -= 13
            else:
                mod[4] += 1

        display.blit(self.display, self.ctx.window.game_rect)
        self.sidebar.draw(display, self.level, self.time_left)
        self.ctx.window.draw_game_divider(display)
        self.ctx.window.game_rect.x = self.ctx.window.sidebar_wd
        self.ctx.window.game_rect.y = 0
