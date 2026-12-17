"""Custom crosshair builder and preview scene."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pygame
from PIL import Image

from wanted.core.config import IMAGES_DIR
from wanted.core.scene import Scene
from wanted.core.sprites import (
    clip_set_to_dict,
    clip_set_to_list,
    get_shadow,
    palette_swap,
    separate_by_color,
)
from wanted.scenes.options import TOGGLE_PALETTES, WINDOWSIZE_PALETTES, _build_toggle_states
from wanted.ui.widgets import AnimatedTitle

if TYPE_CHECKING:
    from wanted.app import AppContext

RED_MARKER = (255, 0, 0, 255)
GREEN_MARKER = (0, 255, 0, 255)

COLOR_HOVER_PALETTES = {
    "blue": {(60, 94, 139): (79, 143, 186), (37, 58, 94): (60, 94, 139), (9, 10, 20): (16, 20, 31)},
    "green": {(37, 86, 46): (70, 130, 50), (25, 51, 45): (37, 86, 46), (9, 10, 20): (16, 20, 31)},
    "yellow": {(222, 158, 65): (232, 193, 112), (190, 119, 43): (222, 158, 65), (9, 10, 20): (16, 20, 31)},
    "red": {(165, 48, 48): (207, 87, 60), (117, 36, 56): (165, 48, 48), (9, 10, 20): (16, 20, 31)},
    "purple": {(122, 54, 123): (162, 62, 140), (64, 39, 81): (122, 54, 123), (9, 10, 20): (16, 20, 31)},
    "black": {(32, 46, 55): (57, 74, 80), (16, 20, 31): (21, 29, 40), (9, 10, 20): (16, 20, 31)},
}

SAVE_HOVER_PALETTE = {
    (117, 167, 67): (168, 202, 88),
    (70, 130, 50): (117, 167, 67),
    (37, 86, 46): (70, 130, 50),
    (9, 10, 20): (16, 20, 31),
}

CROSSHAIR_COLOR_PALETTES = {
    "blue": {(117, 36, 56): (37, 58, 94), (165, 48, 48): (60, 94, 139)},
    "green": {(117, 36, 56): (25, 51, 45), (165, 48, 48): (37, 86, 46)},
    "yellow": {(117, 36, 56): (190, 119, 43), (165, 48, 48): (222, 158, 65)},
    "red": {(117, 36, 56): (117, 36, 56), (165, 48, 48): (165, 48, 48)},
    "purple": {(117, 36, 56): (64, 39, 81), (165, 48, 48): (122, 54, 123)},
    "black": {(117, 36, 56): (16, 20, 31), (165, 48, 48): (32, 46, 55)},
}


class CustomCrosshairScene(Scene):
    """Interactive custom crosshair editor with live 3x preview and PNG export."""

    def __init__(self, ctx: AppContext) -> None:
        self.ctx = ctx
        ch_data = ctx.game_data["Crosshair"]
        cust_data = ch_data["Custom"]
        self.enlarge = ch_data["enlarge"]
        self.hitbox_scale = self.enlarge

        wd, ht = ctx.window.rect.size
        self.surface = pygame.Surface((wd // self.enlarge, ht // self.enlarge))
        self.rect = pygame.Rect((0, 0), self.surface.get_size())

        self.title = AnimatedTitle(
            IMAGES_DIR / "crosshair" / "crosshair_animation.png",
            ch_data["CrosshairTitle_position"],
            ch_data["Shadow_offset"],
            scale=2,
        )
        self.labels = self._load_labels(ch_data["Shadow_offset"], cust_data["Labels_position"])
        self._load_buttons(ch_data["Shadow_offset"], cust_data["Buttons_position"])
        self._load_preview_parts(cust_data)

    def _make_hitbox(self, img_rect: pygame.Rect) -> pygame.Rect:
        s = self.hitbox_scale
        return pygame.Rect(img_rect.x * s, img_rect.y * s, img_rect.width * s, img_rect.height * s)

    def _load_labels(
        self,
        shadow_offset: list[int],
        pos_cfg: dict[str, Any],
    ) -> list[tuple[pygame.Surface, pygame.Rect, pygame.Surface, pygame.Rect]]:
        spriteset = pygame.image.load(str(IMAGES_DIR / "crosshair" / "custom" / "labels.png"))
        redsets = separate_by_color(
            spriteset,
            ["color", "inner_circles", "center_type", "overall_size", "graticule"],
            RED_MARKER,
        )
        color_green = separate_by_color(redsets.pop("color"), ["position", "background"], GREEN_MARKER)
        grat_green = separate_by_color(
            redsets.pop("graticule"), ["position", "sublabels", "arrows"], GREEN_MARKER
        )

        labels = []
        for name, strip in redsets.items():
            img = clip_set_to_list(strip)[0]
            rect = pygame.Rect(tuple(pos_cfg[name]), img.get_size())
            sh_img, sh_rect = get_shadow(img, rect, shadow_offset)
            labels.append((img, rect, sh_img, sh_rect))

        for group_name, greens in (("color", color_green), ("graticule", grat_green)):
            for gname, strip in greens.items():
                if gname == "sublabels":
                    for sname, img in zip(
                        ["length", "width", "visible"], clip_set_to_list(strip)
                    ):
                        rect = pygame.Rect(tuple(pos_cfg[group_name][gname][sname]), img.get_size())
                        sh_img, sh_rect = get_shadow(img, rect, shadow_offset)
                        labels.append((img, rect, sh_img, sh_rect))
                else:
                    img = clip_set_to_list(strip)[0]
                    rect = pygame.Rect(tuple(pos_cfg[group_name][gname]), img.get_size())
                    sh_img, sh_rect = get_shadow(img, rect, shadow_offset)
                    labels.append((img, rect, sh_img, sh_rect))

        return labels

    def _build_toggle_dict(
        self,
        imgs: list[pygame.Surface],
        order: list[str],
        pos_map: dict[str, list[int]],
        active_map: dict[str, bool],
        palettes: dict[str, Any],
        shadow_offset: list[int],
    ) -> dict[str, dict[str, Any]]:
        result: dict[str, dict[str, Any]] = {}
        for name, img in zip(order, imgs):
            rect = pygame.Rect(tuple(pos_map[name]), img.get_size())
            sh_img, sh_rect = get_shadow(img, rect, shadow_offset)
            result[name] = {
                "hovered": False,
                "active": active_map[name],
                "imgs": _build_toggle_states(img, palettes),
                "rect": rect,
                "shadow": (sh_img, sh_rect),
                "hitbox": self._make_hitbox(rect),
            }
        return result

    def _load_buttons(self, shadow_offset: list[int], pos_cfg: dict[str, Any]) -> None:
        spriteset = pygame.image.load(str(IMAGES_DIR / "crosshair" / "custom" / "buttons.png"))
        redsets = separate_by_color(
            spriteset,
            ["color", "outer_circle", "inner_circles", "center_type", "overall_size", "graticule", "redirect"],
            RED_MARKER,
        )
        grat_green = separate_by_color(
            redsets.pop("graticule"), ["length", "width", "visible"], GREEN_MARKER
        )
        cfg = self.ctx.settings.custom_crosshair

        # Color buttons
        self.color_buttons: dict[str, dict[str, Any]] = {}
        for name, img in zip(COLOR_HOVER_PALETTES, clip_set_to_list(redsets["color"])):
            rect = pygame.Rect(tuple(pos_cfg["color"][name]), img.get_size())
            sh_img, sh_rect = get_shadow(img, rect, shadow_offset, (168, 181, 178))
            self.color_buttons[name] = {
                "hovered": False,
                "active": cfg["color"][name],
                "orig": img,
                "hover": palette_swap(img.convert(), COLOR_HOVER_PALETTES[name]),
                "rect": rect,
                "shadow": (sh_img, sh_rect),
                "hitbox": self._make_hitbox(rect),
            }

        # Outer circle single toggle
        oc_img = clip_set_to_list(redsets["outer_circle"])[0]
        oc_rect = pygame.Rect(tuple(pos_cfg["outer_circle"]), oc_img.get_size())
        oc_sh, oc_sh_rect = get_shadow(oc_img, oc_rect, shadow_offset)
        self.outer_circle_btn: dict[str, Any] = {
            "hovered": False,
            "active": cfg["outer_circle"],
            "imgs": _build_toggle_states(oc_img, TOGGLE_PALETTES),
            "rect": oc_rect,
            "shadow": (oc_sh, oc_sh_rect),
            "hitbox": self._make_hitbox(oc_rect),
        }

        self.groups: dict[str, dict[str, dict[str, Any]]] = {
            "inner_circles": self._build_toggle_dict(
                clip_set_to_list(redsets["inner_circles"]),
                ["1st", "2nd", "3rd"],
                pos_cfg["inner_circles"],
                cfg["inner_circles"],
                TOGGLE_PALETTES,
                shadow_offset,
            ),
            "center_type": self._build_toggle_dict(
                clip_set_to_list(redsets["center_type"]),
                ["dot", "cross", "none"],
                pos_cfg["center_type"],
                cfg["center_type"],
                WINDOWSIZE_PALETTES,
                shadow_offset,
            ),
            "overall_size": self._build_toggle_dict(
                clip_set_to_list(redsets["overall_size"]),
                ["1x", "2x", "3x"],
                pos_cfg["overall_size"],
                cfg["overall_size"],
                TOGGLE_PALETTES,
                shadow_offset,
            ),
            "graticule_length": self._build_toggle_dict(
                clip_set_to_list(grat_green["length"]),
                ["2", "3", "4", "5", "6"],
                pos_cfg["graticule"]["length"],
                cfg["graticule"]["length"],
                TOGGLE_PALETTES,
                shadow_offset,
            ),
            "graticule_width": self._build_toggle_dict(
                clip_set_to_list(grat_green["width"]),
                ["1", "2", "3", "4"],
                pos_cfg["graticule"]["width"],
                cfg["graticule"]["width"],
                TOGGLE_PALETTES,
                shadow_offset,
            ),
            "graticule_visible": self._build_toggle_dict(
                clip_set_to_list(grat_green["visible"]),
                ["N", "E", "S", "W"],
                pos_cfg["graticule"]["visible"],
                cfg["graticule"]["visible"],
                TOGGLE_PALETTES,
                shadow_offset,
            ),
        }

        # Redirect: back & save
        self.redirect_btns: dict[str, dict[str, Any]] = {}
        for name, img in zip(["back", "save"], clip_set_to_list(redsets["redirect"])):
            rect = pygame.Rect(tuple(pos_cfg[name]), img.get_size())
            sh_img, sh_rect = get_shadow(img, rect, shadow_offset)
            pal = TOGGLE_PALETTES["on"]["hover"] if name == "back" else SAVE_HOVER_PALETTE
            self.redirect_btns[name] = {
                "hovered": False,
                "orig": img,
                "hover": palette_swap(img.convert(), pal),
                "rect": rect,
                "shadow": (sh_img, sh_rect),
                "hitbox": self._make_hitbox(rect),
            }

    def _load_preview_parts(self, cust_data: dict[str, Any]) -> None:
        self.preview_surface = pygame.Surface((17, 17), pygame.SRCALPHA)
        self.preview_rect = pygame.Rect(
            tuple(cust_data["CrosshairPreview_position"]),
            self.preview_surface.get_size(),
        )
        spriteset = pygame.image.load(
            str(IMAGES_DIR / "crosshair" / "custom" / "customization_parts.png")
        )
        sets = separate_by_color(
            spriteset, ["outer_circle", "inner_circles", "graticules", "centers"], RED_MARKER
        )
        parts_pos = cust_data["PreviewParts_position"]

        oc_img = clip_set_to_list(sets["outer_circle"])[0]
        self.part_outer_circle = (
            oc_img,
            pygame.Rect(tuple(parts_pos["outer_circle"]), oc_img.get_size()),
        )

        self.part_inner_circles = {
            name: (img, pygame.Rect(tuple(parts_pos["inner_circles"]), img.get_size()))
            for name, img in clip_set_to_dict(sets["inner_circles"], ["1st", "2nd", "3rd"]).items()
        }
        self.part_centers = {
            name: (img, pygame.Rect(tuple(parts_pos["centers"]), img.get_size()))
            for name, img in clip_set_to_dict(sets["centers"], ["dot", "cross"]).items()
        }

        width_imgs = clip_set_to_dict(sets["graticules"], ["1", "2", "3", "4"])
        self.part_graticules: dict[str, dict[str, dict[str, tuple[pygame.Surface, pygame.Rect]]]] = {}
        for degree, direction in ((0, "N"), (-90, "E"), (-180, "S"), (-270, "W")):
            base_pos = parts_pos["graticules_direction"][direction]
            self.part_graticules[direction] = {}
            for width, base_img in width_imgs.items():
                self.part_graticules[direction][width] = {}
                wd, ht = base_img.get_rect().size
                for length in ("2", "3", "4", "5", "6"):
                    cropped = base_img.subsurface(pygame.Rect(0, 0, wd, ht - (6 - int(length))))
                    rotated = pygame.transform.rotate(cropped, degree)
                    offset_map = {
                        "N": tuple(base_pos),
                        "E": (base_pos[0] + (6 - int(length)), base_pos[1]),
                        "S": (base_pos[0], base_pos[1] + (6 - int(length))),
                        "W": tuple(base_pos),
                    }
                    self.part_graticules[direction][width][length] = (
                        rotated,
                        pygame.Rect(offset_map[direction], rotated.get_size()),
                    )

    def on_enter(self, **kwargs: Any) -> None:
        for btn in self.color_buttons.values():
            btn["hovered"] = False
        self.outer_circle_btn["hovered"] = False
        for group in self.groups.values():
            for btn in group.values():
                btn["hovered"] = False
        for btn in self.redirect_btns.values():
            btn["hovered"] = False

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.MOUSEBUTTONUP:
            mouse_pos = self.ctx.window.screen_to_logical(pygame.mouse.get_pos())

            if self.redirect_btns["back"]["hitbox"].collidepoint(mouse_pos):
                self.ctx.audio.play_button_click()
                self.ctx.scenes.pop()
                return
            if self.redirect_btns["save"]["hitbox"].collidepoint(mouse_pos):
                self.ctx.audio.play_button_click()
                self._save_crosshair()
                return

            self._handle_radio_click(
                mouse_pos, self.color_buttons, self.ctx.settings.custom_crosshair["color"]
            )
            self._handle_radio_click(
                mouse_pos,
                self.groups["center_type"],
                self.ctx.settings.custom_crosshair["center_type"],
            )
            self._handle_radio_click(
                mouse_pos,
                self.groups["overall_size"],
                self.ctx.settings.custom_crosshair["overall_size"],
            )
            self._handle_radio_click(
                mouse_pos,
                self.groups["graticule_width"],
                self.ctx.settings.custom_crosshair["graticule"]["width"],
            )
            self._handle_radio_click(
                mouse_pos,
                self.groups["graticule_length"],
                self.ctx.settings.custom_crosshair["graticule"]["length"],
            )

            if self.outer_circle_btn["hitbox"].collidepoint(mouse_pos):
                self.ctx.audio.play_button_click()
                self.outer_circle_btn["active"] = not self.outer_circle_btn["active"]
                self.ctx.settings.custom_crosshair["outer_circle"] = self.outer_circle_btn["active"]

            for name, btn in self.groups["inner_circles"].items():
                if btn["hitbox"].collidepoint(mouse_pos):
                    self.ctx.audio.play_button_click()
                    btn["active"] = not btn["active"]
                    self.ctx.settings.custom_crosshair["inner_circles"][name] = btn["active"]

            for name, btn in self.groups["graticule_visible"].items():
                if btn["hitbox"].collidepoint(mouse_pos):
                    self.ctx.audio.play_button_click()
                    btn["active"] = not btn["active"]
                    self.ctx.settings.custom_crosshair["graticule"]["visible"][name] = btn["active"]

        if event.type == pygame.MOUSEMOTION:
            mouse_pos = self.ctx.window.screen_to_logical(pygame.mouse.get_pos())
            for btn in self.color_buttons.values():
                btn["hovered"] = btn["hitbox"].collidepoint(mouse_pos)
            self.outer_circle_btn["hovered"] = self.outer_circle_btn["hitbox"].collidepoint(
                mouse_pos
            )
            for group in self.groups.values():
                for btn in group.values():
                    btn["hovered"] = btn["hitbox"].collidepoint(mouse_pos)
            for btn in self.redirect_btns.values():
                btn["hovered"] = btn["hitbox"].collidepoint(mouse_pos)

    def _handle_radio_click(
        self,
        mouse_pos: tuple[int, int],
        btn_group: dict[str, dict[str, Any]],
        cfg_section: dict[str, bool],
    ) -> None:
        for name, btn in btn_group.items():
            if btn["hitbox"].collidepoint(mouse_pos):
                self.ctx.audio.play_button_click()
                for other_name, other_btn in btn_group.items():
                    other_btn["active"] = other_name == name
                    cfg_section[other_name] = other_name == name
                return

    def _render_crosshair_surface(self, surface: pygame.Surface) -> pygame.Surface:
        center = next((n for n, b in self.groups["center_type"].items() if b["active"]), "none")
        if center != "none":
            surface.blit(*self.part_centers[center])

        width = next((n for n, b in self.groups["graticule_width"].items() if b["active"]), "1")
        length = next((n for n, b in self.groups["graticule_length"].items() if b["active"]), "2")
        for direction, btn in self.groups["graticule_visible"].items():
            if btn["active"]:
                img, rect = self.part_graticules[direction][width][length]
                surface.blit(img, rect)

        if self.outer_circle_btn["active"]:
            surface.blit(*self.part_outer_circle)

        for name, btn in self.groups["inner_circles"].items():
            if btn["active"]:
                surface.blit(*self.part_inner_circles[name])

        color = next((n for n, b in self.color_buttons.items() if b["active"]), "red")
        return palette_swap(surface, CROSSHAIR_COLOR_PALETTES[color])

    def _save_crosshair(self) -> None:
        export_surface = pygame.Surface(self.preview_surface.get_size())
        export_surface = self._render_crosshair_surface(export_surface)

        out_path = self.ctx.settings.custom_crosshair_path
        out_path.parent.mkdir(parents=True, exist_ok=True)
        pygame.image.save(export_surface, str(out_path))

        with Image.open(out_path) as img:
            rgba = img.convert("RGBA")
            pixels = [
                (0, 0, 0, 0) if px == (0, 0, 0, 255) else px for px in rgba.getdata()
            ]
            rgba.putdata(pixels)
            rgba.save(out_path)

        self.ctx.settings.crosshair = "custom"
        self.ctx.settings.save()
        self.ctx.crosshair.init()

    def update(self, dt: float) -> None:
        self.ctx.cursor.update()
        self.title.update(dt, self.ctx.settings.toggles["animation"])
        self.preview_surface.fill((0, 0, 0, 0))

    def draw(self, display: pygame.Surface) -> None:
        self.surface.fill(self.ctx.window.color)
        self.title.draw(self.surface, self.ctx.settings.toggles["animation"])

        for img, rect, sh_img, sh_rect in self.labels:
            self.surface.blit(sh_img, sh_rect)
            self.surface.blit(img, rect)

        for btn in self.color_buttons.values():
            sh_img, sh_rect = btn["shadow"]
            self.surface.blit(sh_img, sh_rect)
            self.surface.blit(btn["hover"] if btn["hovered"] else btn["orig"], btn["rect"])

        self._draw_toggle_btn(self.outer_circle_btn)
        for group in self.groups.values():
            for btn in group.values():
                self._draw_toggle_btn(btn)

        for btn in self.redirect_btns.values():
            sh_img, sh_rect = btn["shadow"]
            self.surface.blit(sh_img, sh_rect)
            self.surface.blit(btn["hover"] if btn["hovered"] else btn["orig"], btn["rect"])

        self.preview_surface = self._render_crosshair_surface(self.preview_surface)
        wd, ht = self.preview_rect.size
        self.surface.blit(
            pygame.transform.scale(self.preview_surface, (wd * 3, ht * 3)),
            self.preview_rect,
        )

        scaled = pygame.transform.scale(self.surface, display.get_size())
        display.blit(scaled, self.rect)
        self.ctx.cursor.draw("not_game", display)

    def _draw_toggle_btn(self, btn: dict[str, Any]) -> None:
        state_imgs = btn["imgs"]["on" if btn["active"] else "off"]
        img = state_imgs["hover" if btn["hovered"] else "orig"]
        sh_img, sh_rect = btn["shadow"]
        self.surface.blit(sh_img, sh_rect)
        self.surface.blit(img, btn["rect"])
