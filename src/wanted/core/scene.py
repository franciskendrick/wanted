"""Scene base class and stack-based SceneManager."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

import pygame


class Scene(ABC):
    """Base interface for all game screens and overlays."""

    def on_enter(self, **kwargs: Any) -> None:
        """Called when the scene becomes active."""

    def on_exit(self) -> None:
        """Called when the scene is popped or replaced."""

    def on_resume(self) -> None:
        """Called when a pushed overlay scene pops back to this scene."""

    @abstractmethod
    def handle_event(self, event: pygame.event.Event) -> None:
        """Process a single Pygame event."""

    @abstractmethod
    def update(self, dt: float) -> None:
        """Advance scene state for the current frame."""

    @abstractmethod
    def draw(self, display: pygame.Surface) -> None:
        """Render the scene onto the logical display surface."""


class SceneManager:
    """Manages a stack of registered scenes without recursive game loops."""

    def __init__(self) -> None:
        self._registry: dict[str, Scene] = {}
        self._stack: list[Scene] = []
        self.should_quit = False

    def register(self, name: str, scene: Scene) -> None:
        """Register a named scene instance."""
        self._registry[name] = scene

    @property
    def current(self) -> Scene | None:
        """Return the currently active top-of-stack scene."""
        return self._stack[-1] if self._stack else None

    def switch(self, name: str, **kwargs: Any) -> None:
        """Clear the stack and enter the target scene."""
        scene = self._registry[name]
        while self._stack:
            self._stack.pop().on_exit()
        self._stack.append(scene)
        scene.on_enter(**kwargs)

    def push(self, name: str, **kwargs: Any) -> None:
        """Push an overlay scene (e.g., pause or options) onto the stack."""
        scene = self._registry[name]
        self._stack.append(scene)
        scene.on_enter(**kwargs)

    def pop(self) -> None:
        """Pop the top scene and resume the underlying scene."""
        if not self._stack:
            return
        self._stack.pop().on_exit()
        if self._stack:
            self._stack[-1].on_resume()

    def quit(self) -> None:
        """Signal the main application loop to exit."""
        self.should_quit = True
