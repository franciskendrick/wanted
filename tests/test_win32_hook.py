"""Tests for Win32TitlebarHook message filtering and immediate pause behavior."""

from wanted.app import App
from wanted.core.win32_hook import (
    HTCAPTION,
    HTSYSMENU,
    HT_RESIZE_MIN,
    WM_ENTERSIZEMOVE,
    WM_NCLBUTTONDOWN,
    WM_NCRBUTTONDOWN,
    Win32TitlebarHook,
)


def test_should_trigger_pause_for_titlebar_and_border_messages() -> None:
    assert Win32TitlebarHook.should_trigger_pause(WM_NCLBUTTONDOWN, HTCAPTION) is True
    assert Win32TitlebarHook.should_trigger_pause(WM_NCRBUTTONDOWN, HTCAPTION) is True
    assert Win32TitlebarHook.should_trigger_pause(WM_NCLBUTTONDOWN, HTSYSMENU) is True
    assert Win32TitlebarHook.should_trigger_pause(WM_NCLBUTTONDOWN, HT_RESIZE_MIN) is True
    assert Win32TitlebarHook.should_trigger_pause(WM_ENTERSIZEMOVE, 0) is True

    # Client-area clicks (HTCLIENT=1) or unrelated messages should not trigger pause
    assert Win32TitlebarHook.should_trigger_pause(WM_NCLBUTTONDOWN, 1) is False
    assert Win32TitlebarHook.should_trigger_pause(0x0200, 0) is False


def test_pause_and_present_immediately_only_pauses_in_game() -> None:
    app = App()
    sm = app.ctx.scenes

    # Menu should not pause
    assert sm.current is sm._registry["menu"]
    app._pause_and_present_immediately()
    assert sm.current is sm._registry["menu"]

    # Game should immediately push PauseScene
    sm.switch("game", reset=True)
    assert sm.current is sm._registry["game"]
    app._pause_and_present_immediately()
    assert sm.current is sm._registry["pause"]

    # Calling again while already paused should not push a duplicate PauseScene
    stack_len = len(sm._stack)
    app._pause_and_present_immediately()
    assert len(sm._stack) == stack_len
