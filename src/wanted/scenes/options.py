"""Options scene for toggling animation, audio, dark mode, and window size."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox
from typing import TYPE_CHECKING, Any

import pygame

from wanted.core.config import IMAGES_DIR
from wanted.core.scene import Scene
from wanted.core.sprites import (
    clip_set_to_list,
    get_shadow,
    palette_swap,
    separate_by_color,
    separate_cols_by_color,
)
from wanted.ui.widgets import AnimatedTitle, DEFAULT_HOVER_PALETTE, SpriteButtonGroup

if TYPE_CHECKING:
    from wanted.app import AppContext


TOGGLE_PALETTES = {
    "on": {"hover": DEFAULT_HOVER_PALETTE},
    "off": {
        "orig": {
            (232, 193, 112): (57, 74, 80),
            (222, 158, 65): (32, 46, 55),
            (190, 119, 43): (21, 29, 40),
            (136, 75, 43): (16, 20, 31),
            (9, 10, 20): (9, 10, 20),
        },
        "hover": {
            (232, 193, 112): (87, 114, 119),
            (222, 158, 65): (57, 74, 80),
            (190, 119, 43): (32, 46, 55),
            (136, 75, 43): (21, 29, 40),
            (9, 10, 20): (16, 20, 31),
        },
    },
}

WINDOWSIZE_PALETTES = {
    "on": {
        "hover": {
            (222, 158, 65): (232, 193, 112),
            (190, 119, 43): (222, 158, 65),
            (136, 75, 43): (190, 119, 43),
            (9, 10, 20): (16, 20, 31),
        }
    },
    "off": {
        "orig": {
            (222, 158, 65): (32, 46, 55),
            (190, 119, 43): (21, 29, 40),
            (136, 75, 43): (16, 20, 31),
            (9, 10, 20): (9, 10, 20),
        },
        "hover": {
            (222, 158, 65): (57, 74, 80),
            (190, 119, 43): (32, 46, 55),
            (136, 75, 43): (21, 29, 40),
            (9, 10, 20): (16, 20, 31),
        },
    },
}


def _build_toggle_states(
    img: pygame.Surface,
    palettes: dict[str, dict[str, dict[tuple[int, ...], tuple[int, ...]]]],
) -> dict[str, dict[str, pygame.Surface]]:
    states: dict[str, dict[str, pygame.Surface]] = {}
    for toggle_key, variants in palettes.items():
        states[toggle_key] = {
            variant: palette_swap(img.convert(), pal) for variant, pal in variants.items()
        }
    states["on"]["orig"] = img
    return states


class OptionsScene(Scene):
    """Settings screen for toggles, window resolution, and crosshair customization."""

    def __init__(self, ctx: AppContext) -> None:
        self.ctx = ctx
        opt_data = ctx.game_data["Options"]
        self.enlarge = opt_data["enlarge"]
        wd, ht = ctx.window.rect.size
        self.surface = pygame.Surface((wd // self.enlarge, ht // self.enlarge))
        self.rect = pygame.Rect((0, 0), self.surface.get_size())
        hitbox_scale = self.enlarge * ctx.window.enlarge

        self.title = AnimatedTitle(
            IMAGES_DIR / "options" / "options_animation.png",
            opt_data["OptionsTitle_position"],
            opt_data["Shadow_offset"],
            scale=2,
        )
        self.redirect_buttons = SpriteButtonGroup(
            image_path=IMAGES_DIR / "options" / "redirect_buttons.png",
            order=["back", "crosshair"],
            positions=opt_data["Buttons_position"],
            shadow_offset=opt_data["Shadow_offset"],
            hitbox_scale=hitbox_scale,
            hover_palette=TOGGLE_PALETTES["on"]["hover"],
        )

        # Toggleable buttons
        toggle_set = pygame.image.load(str(IMAGES_DIR / "options" / "toggleable_buttons.png"))
        toggle_order = ["animation", "music", "sound", "dark_mode"]
        self.toggle_buttons: dict[str, dict[str, Any]] = {}
        for name, img in zip(toggle_order, clip_set_to_list(toggle_set)):
            img_rect = pygame.Rect(tuple(opt_data["Buttons_position"][name]), img.get_size())
            shadow_img, shadow_rect = get_shadow(img, img_rect, opt_data["Shadow_offset"])
            hitbox = pygame.Rect(
                img_rect.x * hitbox_scale,
                img_rect.y * hitbox_scale,
                img_rect.width * hitbox_scale,
                img_rect.height * hitbox_scale,
            )
            self.toggle_buttons[name] = {
                "hovered": False,
                "active": ctx.settings.toggles[name],
                "imgs": _build_toggle_states(img, TOGGLE_PALETTES),
                "rect": img_rect,
                "shadow": (shadow_img, shadow_rect),
                "hitbox": hitbox,
            }

        # Window size label + buttons
        ws_set = pygame.image.load(str(IMAGES_DIR / "options" / "windowsize_buttons.png"))
        rows = separate_by_color(ws_set, ["labels", "buttons"], (255, 0, 0, 255))
        cols = separate_cols_by_color(
            rows["buttons"],
            ["640x360", "1280x720", "1920x1080"],
            (0, 255, 0, 255),
        )
        lbl_img = clip_set_to_list(rows["labels"])[0]
        lbl_rect = pygame.Rect(tuple(opt_data["Labels_position"]["window_size"]), lbl_img.get_size())
        lbl_shadow, lbl_shadow_rect = get_shadow(lbl_img, lbl_rect, opt_data["Shadow_offset"])
        self.ws_label = (lbl_img, lbl_rect, lbl_shadow, lbl_shadow_rect)

        current_ws = ctx.settings.window_size
        self.ws_buttons: dict[str, dict[str, Any]] = {}
        for name, strip in cols.items():
            img = clip_set_to_list(strip)[0]
            img_rect = pygame.Rect(tuple(opt_data["Buttons_position"][name]), img.get_size())
            shadow_img, shadow_rect = get_shadow(img, img_rect, opt_data["Shadow_offset"])
            hitbox = pygame.Rect(
                img_rect.x * hitbox_scale,
                img_rect.y * hitbox_scale,
                img_rect.width * hitbox_scale,
                img_rect.height * hitbox_scale,
            )
            self.ws_buttons[name] = {
                "hovered": False,
                "active": current_ws == name,
                "imgs": _build_toggle_states(img, WINDOWSIZE_PALETTES),
                "rect": img_rect,
                "shadow": (shadow_img, shadow_rect),
                "hitbox": hitbox,
            }

    def on_enter(self, **kwargs: Any) -> None:
        self._clear_hover()

    def on_resume(self) -> None:
        self._clear_hover()

    def _clear_hover(self) -> None:
        for btn in self.redirect_buttons.buttons.values():
            btn.is_hovered = False
        for btn in self.toggle_buttons.values():
            btn["hovered"] = False
        for btn in self.ws_buttons.values():
            btn["hovered"] = False

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.MOUSEBUTTONUP:
            mouse_pos = pygame.mouse.get_pos()

            pressed = self.redirect_buttons.get_pressed(event)
            if pressed == "back":
                self.ctx.audio.play_button_click()
                self.ctx.scenes.pop()
                return
            if pressed == "crosshair":
                self.ctx.audio.play_button_click()
                self.ctx.scenes.push("default_crosshair")
                return

            for name, btn in self.toggle_buttons.items():
                if btn["hitbox"].collidepoint(mouse_pos):
                    btn["active"] = not btn["active"]
                    self.ctx.settings.toggles[name] = btn["active"]
                    self.ctx.audio.play_button_click()
                    if name == "music":
                        self.ctx.audio.update_music()
                    elif name == "dark_mode":
                        self.ctx.window.update_color()
                    return

            for name, btn in self.ws_buttons.items():
                if btn["hitbox"].collidepoint(mouse_pos):
                    self.ctx.audio.play_button_click()
                    if self._confirm_window_resize():
                        for ws_name, ws_btn in self.ws_buttons.items():
                            ws_btn["active"] = ws_name == name
                        self.ctx.settings.window_size = name
                        self.ctx.settings.save()
                        self.ctx.scenes.quit()
                    return

        if event.type == pygame.MOUSEMOTION:
            self.redirect_buttons.handle_mousemotion(event)
            mouse_pos = pygame.mouse.get_pos()
            for btn in self.toggle_buttons.values():
                btn["hovered"] = btn["hitbox"].collidepoint(mouse_pos)
            for btn in self.ws_buttons.values():
                btn["hovered"] = btn["hitbox"].collidepoint(mouse_pos)

    @staticmethod
    def _confirm_window_resize() -> bool:
        root = tk.Tk()
        root.withdraw()
        answer = messagebox.askyesno(
            "Confirmation",
            "The game will end after executing the command. "
            "Your progress will not be saved. Do you still wish to proceed?",
        )
        root.destroy()
        return answer

    def update(self, dt: float) -> None:
        self.ctx.cursor.update()

    def draw(self, display: pygame.Surface) -> None:
        self.surface.fill(self.ctx.window.color)
        self.title.draw(self.surface, self.ctx.settings.toggles["animation"])
        self.redirect_buttons.draw(self.surface)

        for btn in self.toggle_buttons.values():
            self._draw_state_button(btn)

        lbl_img, lbl_rect, lbl_shadow, lbl_srect = self.ws_label
        self.surface.blit(lbl_shadow, lbl_srect)
        self.surface.blit(lbl_img, lbl_rect)
        for btn in self.ws_buttons.values():
            self._draw_state_button(btn)

        scaled = pygame.transform.scale(self.surface, display.get_size())
        display.blit(scaled, self.rect)
        self.ctx.cursor.draw("not_game", display)

    def _draw_state_button(self, btn: dict[str, Any]) -> None:
        state_imgs = btn["imgs"]["on" if btn["active"] else "off"]
        img = state_imgs["hover" if btn["hovered"] else "orig"]
        shadow_img, shadow_rect = btn["shadow"]
        self.surface.blit(shadow_img, shadow_rect)
        self.surface.blit(img, btn["rect"])
