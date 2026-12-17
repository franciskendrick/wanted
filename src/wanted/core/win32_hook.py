"""Windows WndProc hook to pause immediately when the title bar or border is clicked."""

from __future__ import annotations

import ctypes
import sys
from collections.abc import Callable
from ctypes import wintypes

GWLP_WNDPROC = -4
WM_NCLBUTTONDOWN = 0x00A1
WM_NCRBUTTONDOWN = 0x00A4
WM_ENTERSIZEMOVE = 0x0231

HTCAPTION = 2
HTSYSMENU = 3
HT_RESIZE_MIN = 10  # HTLEFT
HT_RESIZE_MAX = 17  # HTBOTTOMRIGHT

NONCLIENT_PAUSE_HITTESTS = frozenset({HTCAPTION, HTSYSMENU, *range(HT_RESIZE_MIN, HT_RESIZE_MAX + 1)})


class Win32TitlebarHook:
    """Subclasses a Win32 HWND to intercept title-bar clicks before DefWindowProc blocks."""

    def __init__(self) -> None:
        self._hwnd: int | None = None
        self._orig_wndproc: int | None = None
        self._callback: object | None = None
        self._in_callback = False

    @staticmethod
    def should_trigger_pause(msg: int, wparam: int) -> bool:
        """Return True if the Win32 message enters a title-bar/border modal interaction."""
        if msg == WM_ENTERSIZEMOVE:
            return True
        if msg in (WM_NCLBUTTONDOWN, WM_NCRBUTTONDOWN):
            return wparam in NONCLIENT_PAUSE_HITTESTS
        return False

    def install(self, hwnd: int | None, on_modal_enter: Callable[[], None]) -> bool:
        """Install the WndProc hook on `hwnd` (Windows only). Returns True if installed."""
        if sys.platform != "win32" or not hwnd:
            return False
        if self._hwnd == hwnd and self._orig_wndproc is not None:
            return True

        self.uninstall()

        user32 = ctypes.windll.user32
        lresult_t = ctypes.c_ssize_t
        wparam_t = ctypes.c_size_t
        lparam_t = ctypes.c_ssize_t
        wndproc_type = ctypes.WINFUNCTYPE(
            lresult_t, wintypes.HWND, wintypes.UINT, wparam_t, lparam_t
        )

        user32.CallWindowProcW.argtypes = [
            ctypes.c_void_p,
            wintypes.HWND,
            wintypes.UINT,
            wparam_t,
            lparam_t,
        ]
        user32.CallWindowProcW.restype = lresult_t
        user32.SetWindowLongPtrW.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_void_p]
        user32.SetWindowLongPtrW.restype = ctypes.c_void_p

        def _wnd_proc(hwnd_arg: int, msg: int, wparam: int, lparam: int) -> int:
            if not self._in_callback and self.should_trigger_pause(msg, wparam):
                self._in_callback = True
                try:
                    on_modal_enter()
                finally:
                    self._in_callback = False
            return user32.CallWindowProcW(self._orig_wndproc, hwnd_arg, msg, wparam, lparam)

        self._callback = wndproc_type(_wnd_proc)
        new_ptr = ctypes.cast(self._callback, ctypes.c_void_p)
        orig_ptr = user32.SetWindowLongPtrW(hwnd, GWLP_WNDPROC, new_ptr)
        if not orig_ptr:
            self._callback = None
            return False

        self._hwnd = hwnd
        self._orig_wndproc = orig_ptr
        return True

    def uninstall(self) -> None:
        """Restore the original WndProc if currently installed."""
        if sys.platform == "win32" and self._hwnd is not None and self._orig_wndproc is not None:
            ctypes.windll.user32.SetWindowLongPtrW(self._hwnd, GWLP_WNDPROC, self._orig_wndproc)
        self._hwnd = None
        self._orig_wndproc = None
        self._callback = None
