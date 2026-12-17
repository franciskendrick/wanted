"""Default crosshair selection scene."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pygame

from wanted.core.config import IMAGES_DIR
from wanted.core.scene import Scene
from wanted.core.sprites import clip_set_to_list, get_shadow
from wanted.scenes.options import TOGGLE_PALETTES, _build_toggle_states
from wanted.ui.widgets import AnimatedTitle, SpriteButtonGroup

if TYPE_CHECKING:
    from wanted.app import AppContext


CROSSHAIR_ORDER = [
    "fine",
    "german",
    "star",
    "dot",
    "target_dot",
    "circle",
    "bullseye",
    "cross",
]


class DefaultCrosshairScene(Scene):
    """Preset crosshair selection screen."""

    def __init__(self, ctx: AppContext) -> None:
        self.ctx = ctx
        ch_data = ctx.game_data["Crosshair"]
        def_data = ch_data["Default"]
        self.enlarge = ch_data["enlarge"]
        wd, ht = ctx.window.rect.size
        self.surface = pygame.Surface((wd // self.enlarge, ht // self.enlarge))
        self.rect = pygame.Rect((0, 0), self.surface.get_size())
        hitbox_scale = self.enlarge

        self.title = AnimatedTitle(
            IMAGES_DIR / "crosshair" / "crosshair_animation.png",
            ch_data["CrosshairTitle_position"],
            ch_data["Shadow_offset"],
            scale=2,
        )
        self.redirect_buttons = SpriteButtonGroup(
            image_path=IMAGES_DIR / "crosshair" / "default" / "redirect_buttons.png",
            order=["back", "customize"],
            positions=def_data["Buttons_position"],
            shadow_offset=ch_data["Shadow_offset"],
            hitbox_scale=hitbox_scale,
            hover_palette=TOGGLE_PALETTES["on"]["hover"],
            screen_to_logical=ctx.window.screen_to_logical,
        )

        toggle_set = pygame.image.load(
            str(IMAGES_DIR / "crosshair" / "default" / "toggleable_buttons.png")
        )
        self.toggle_buttons: dict[str, dict[str, Any]] = {}
        for name, img in zip(CROSSHAIR_ORDER, clip_set_to_list(toggle_set)):
            img_rect = pygame.Rect(tuple(def_data["Buttons_position"][name]), img.get_size())
            shadow_img, shadow_rect = get_shadow(img, img_rect, ch_data["Shadow_offset"])
            hitbox = pygame.Rect(
                img_rect.x * hitbox_scale,
                img_rect.y * hitbox_scale,
                img_rect.width * hitbox_scale,
                img_rect.height * hitbox_scale,
            )
            self.toggle_buttons[name] = {
                "hovered": False,
                "active": ctx.settings.crosshair == name,
                "imgs": _build_toggle_states(img, TOGGLE_PALETTES),
                "rect": img_rect,
                "shadow": (shadow_img, shadow_rect),
                "hitbox": hitbox,
            }

        bg_img = pygame.image.load(
            str(IMAGES_DIR / "crosshair" / "default" / "preview_background.png")
        )
        offset = def_data["PreviewToCrosshair_offset"]
        self.previews = []
        for name in CROSSHAIR_ORDER:
            bg_rect = pygame.Rect(tuple(def_data["Previews_position"][name]), bg_img.get_size())
            ch_img = pygame.image.load(str(IMAGES_DIR / "cursors" / "crosshairs" / f"{name}.png"))
            ch_rect = pygame.Rect(
                bg_rect.x + offset[0], bg_rect.y + offset[1], *ch_img.get_size()
            )
            sh_img, sh_rect = get_shadow(bg_img, bg_rect, ch_data["Shadow_offset"])
            self.previews.append((bg_img, bg_rect, ch_img, ch_rect, sh_img, sh_rect))

    def on_enter(self, **kwargs: Any) -> None:
        self._sync_active()

    def on_resume(self) -> None:
        self._sync_active()

    def _sync_active(self) -> None:
        for btn in self.redirect_buttons.buttons.values():
            btn.is_hovered = False
        for name, btn in self.toggle_buttons.items():
            btn["hovered"] = False
            btn["active"] = self.ctx.settings.crosshair == name

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.MOUSEBUTTONUP:
            pressed = self.redirect_buttons.get_pressed(event)
            if pressed == "back":
                self.ctx.audio.play_button_click()
                self.ctx.scenes.pop()
                return
            if pressed == "customize":
                self.ctx.audio.play_button_click()
                self.ctx.scenes.push("custom_crosshair")
                return

            mouse_pos = self.ctx.window.screen_to_logical(pygame.mouse.get_pos())
            for name, btn in self.toggle_buttons.items():
                if btn["hitbox"].collidepoint(mouse_pos):
                    self.ctx.audio.play_button_click()
                    for other_name, other_btn in self.toggle_buttons.items():
                        other_btn["active"] = other_name == name
                    self.ctx.settings.crosshair = name
                    self.ctx.crosshair.init()
                    return

        if event.type == pygame.MOUSEMOTION:
            self.redirect_buttons.handle_mousemotion(event)
            mouse_pos = self.ctx.window.screen_to_logical(pygame.mouse.get_pos())
            for btn in self.toggle_buttons.values():
                btn["hovered"] = btn["hitbox"].collidepoint(mouse_pos)

    def update(self, dt: float) -> None:
        self.ctx.cursor.update()
        self.title.update(dt, self.ctx.settings.toggles["animation"])

    def draw(self, display: pygame.Surface) -> None:
        self.surface.fill(self.ctx.window.color)
        self.title.draw(self.surface, self.ctx.settings.toggles["animation"])
        self.redirect_buttons.draw(self.surface)

        for btn in self.toggle_buttons.values():
            state_imgs = btn["imgs"]["on" if btn["active"] else "off"]
            img = state_imgs["hover" if btn["hovered"] else "orig"]
            shadow_img, shadow_rect = btn["shadow"]
            self.surface.blit(shadow_img, shadow_rect)
            self.surface.blit(img, btn["rect"])

        for bg_img, bg_rect, ch_img, ch_rect, sh_img, sh_rect in self.previews:
            self.surface.blit(sh_img, sh_rect)
            self.surface.blit(bg_img, bg_rect)
            self.surface.blit(ch_img, ch_rect)

        scaled = pygame.transform.scale(self.surface, display.get_size())
        display.blit(scaled, self.rect)
        self.ctx.cursor.draw("not_game", display)
