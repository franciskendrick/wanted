"""Tests for SceneManager transitions and lifecycle hooks."""

from typing import Any

import pygame

from wanted.core.scene import Scene, SceneManager


class DummyScene(Scene):
    def __init__(self) -> None:
        self.events: list[str] = []

    def on_enter(self, **kwargs: Any) -> None:
        self.events.append("enter")

    def on_exit(self) -> None:
        self.events.append("exit")

    def on_resume(self) -> None:
        self.events.append("resume")

    def handle_event(self, event: pygame.event.Event) -> None:
        pass

    def update(self, dt: float) -> None:
        pass

    def draw(self, display: pygame.Surface) -> None:
        pass


def test_scene_manager_switch_push_pop() -> None:
    sm = SceneManager()
    menu = DummyScene()
    options = DummyScene()
    sm.register("menu", menu)
    sm.register("options", options)

    sm.switch("menu")
    assert sm.current is menu
    assert menu.events == ["enter"]

    sm.push("options")
    assert sm.current is options
    assert options.events == ["enter"]

    sm.pop()
    assert sm.current is menu
    assert options.events == ["enter", "exit"]
    assert menu.events == ["enter", "resume"]

    sm.switch("options")
    assert sm.current is options
    assert menu.events == ["enter", "resume", "exit"]
