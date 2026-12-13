"""Background music and sound effects manager."""

from __future__ import annotations

import pygame

from wanted.core.config import MUSIC_DIR, SOUND_DIR, SettingsManager


class AudioManager:
    """Manages looping background music and UI/gameplay sound effects."""

    def __init__(self, settings: SettingsManager) -> None:
        self.settings = settings
        pygame.mixer.music.load(str(MUSIC_DIR / "ES_Pixel Ghost - HiP CoLouR.mp3"))
        pygame.mixer.music.set_volume(0.75)

        if self.settings.toggles["music"]:
            pygame.mixer.music.play(-1)
            self.music_played = True
        else:
            self.music_played = False

        self.button_click_sound = pygame.mixer.Sound(
            str(SOUND_DIR / "ES_Switch Click 5 - SFX Producer.mp3")
        )
        self.gunshot_sound = pygame.mixer.Sound(
            str(SOUND_DIR / "ES_Gunshot Sniper Rifle - SFX Producer.mp3")
        )
        self.gameover_sound = pygame.mixer.Sound(
            str(SOUND_DIR / "envatoelements_Game Over.mp3")
        )
        self.pause_sound = pygame.mixer.Sound(
            str(SOUND_DIR / "envatoelements_Pause.mp3")
        )

    def update_music(self) -> None:
        """Play, unpause, or pause background music according to settings."""
        if self.settings.toggles["music"]:
            if self.music_played:
                pygame.mixer.music.unpause()
            else:
                pygame.mixer.music.play(-1)
                self.music_played = True
        else:
            pygame.mixer.music.pause()

    def play_button_click(self) -> None:
        if self.settings.toggles["sound"]:
            self.button_click_sound.play()

    def play_gunshot(self) -> None:
        if self.settings.toggles["sound"]:
            self.gunshot_sound.play()

    def play_gameover(self) -> None:
        if self.settings.toggles["sound"]:
            self.gameover_sound.play()

    def play_pause(self) -> None:
        if self.settings.toggles["sound"]:
            self.pause_sound.play()
