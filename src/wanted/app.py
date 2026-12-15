"""Application context and top-level Pygame loop."""

from __future__ import annotations

from dataclasses import dataclass

import pygame

from wanted.audio.sound import AudioManager
from wanted.core.config import SettingsManager, load_game_data
from wanted.core.scene import SceneManager
from wanted.core.window import Window
from wanted.scenes.custom_crosshair import CustomCrosshairScene
from wanted.scenes.default_crosshair import DefaultCrosshairScene
from wanted.scenes.game import GameScene
from wanted.scenes.game_over import GameOverScene
from wanted.scenes.menu import MenuScene
from wanted.scenes.options import OptionsScene
from wanted.scenes.pause import PauseScene
from wanted.ui.cursor import Crosshair, Cursor
from wanted.ui.font import Font


@dataclass
class AppContext:
    """Shared services injected into all scenes."""

    settings: SettingsManager
    game_data: dict
    window: Window
    audio: AudioManager
    font: Font
    cursor: Cursor
    crosshair: Crosshair
    scenes: SceneManager


class App:
    """Initializes Pygame, constructs AppContext, and runs the main loop."""

    def __init__(self) -> None:
        pygame.init()
        settings = SettingsManager()
        game_data = load_game_data()
        window = Window(settings)
        window.init_window()
        window.set_icon()
        pygame.mouse.set_visible(False)

        self.ctx = AppContext(
            settings=settings,
            game_data=game_data,
            window=window,
            audio=AudioManager(settings),
            font=Font(),
            cursor=Cursor(window),
            crosshair=Crosshair(window, settings),
            scenes=SceneManager(),
        )
        self._register_scenes()

    def _register_scenes(self) -> None:
        sm = self.ctx.scenes
        sm.register("menu", MenuScene(self.ctx))
        sm.register("game", GameScene(self.ctx))
        sm.register("pause", PauseScene(self.ctx))
        sm.register("game_over", GameOverScene(self.ctx))
        sm.register("options", OptionsScene(self.ctx))
        sm.register("default_crosshair", DefaultCrosshairScene(self.ctx))
        sm.register("custom_crosshair", CustomCrosshairScene(self.ctx))
        sm.switch("menu")

    def run(self) -> None:
        """Run the main event/update/draw loop until quit."""
        clock = pygame.time.Clock()
        sm = self.ctx.scenes
        window = self.ctx.window

        while not sm.should_quit:
            scene = sm.current
            if scene is None:
                break

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    sm.quit()
                    break
                if event.type == pygame.VIDEORESIZE:
                    window.handle_resize(event.w, event.h)
                    continue
                scene.handle_event(event)

            if sm.should_quit:
                break

            dt = window.update_deltatime()
            scene = sm.current
            if scene is not None:
                scene.update(dt)
                if window.display is not None:
                    scene.draw(window.display)
                    window.present()

            clock.tick(window.framerate)

        self.ctx.settings.save()
        pygame.quit()
