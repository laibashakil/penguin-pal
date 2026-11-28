"""Windows helpers: window positions, idle time, transparent windows."""

import ctypes
import os
import sys
import tkinter as tk

from .art import KEY


WIN = False


try:
    from ctypes import wintypes
    user32 = ctypes.windll.user32
    dwmapi = ctypes.windll.dwmapi
    kernel32 = ctypes.windll.kernel32
    WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    user32.EnumWindows.argtypes = [WNDENUMPROC, wintypes.LPARAM]
    user32.IsWindowVisible.argtypes = [wintypes.HWND]
    user32.IsIconic.argtypes = [wintypes.HWND]
    user32.IsWindow.argtypes = [wintypes.HWND]
    user32.GetWindowTextLengthW.argtypes = [wintypes.HWND]
    user32.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
    user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
    user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
    user32.GetWindowLongW.argtypes = [wintypes.HWND, ctypes.c_int]
    user32.GetForegroundWindow.restype = wintypes.HWND
    dwmapi.DwmGetWindowAttribute.argtypes = [wintypes.HWND, wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD]

    class LASTINPUTINFO(ctypes.Structure):
        _fields_ = [("cbSize", wintypes.UINT), ("dwTime", wintypes.DWORD)]
    WIN = True
except Exception:
    pass


MY_PID = os.getpid()


def window_rect(hwnd):
    """(left, top, right, bottom) of a normal visible window, else None."""
    if not WIN:
        return None
    try:
        if not user32.IsWindow(hwnd) or not user32.IsWindowVisible(hwnd) or user32.IsIconic(hwnd):
            return None
        cloaked = ctypes.c_int(0)
        dwmapi.DwmGetWindowAttribute(hwnd, 14, ctypes.byref(cloaked), 4)
        if cloaked.value:
            return None
        r = wintypes.RECT()
        if dwmapi.DwmGetWindowAttribute(hwnd, 9, ctypes.byref(r), ctypes.sizeof(r)) != 0:
            user32.GetWindowRect(hwnd, ctypes.byref(r))
        return (r.left, r.top, r.right, r.bottom)
    except Exception:
        return None


def list_windows():
    """Visible app windows, top-most first: [(hwnd, (l, t, r, b)), ...]"""
    if not WIN:
        return []
    found = []

    def cb(hwnd, _):
        try:
            pid = wintypes.DWORD()
            user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
            if pid.value == MY_PID:
                return True
            n = user32.GetWindowTextLengthW(hwnd)
            if n == 0:
                return True
            buf = ctypes.create_unicode_buffer(n + 1)
            user32.GetWindowTextW(hwnd, buf, n + 1)
            if buf.value in ("Program Manager",):
                return True
            ex = user32.GetWindowLongW(hwnd, -20)
            if ex & 0x80 or ex & 0x20:          # tool windows / click-through overlays
                return True
            rect = window_rect(hwnd)
            if rect and rect[2] - rect[0] >= 150 and rect[3] - rect[1] >= 80:
                found.append((hwnd, rect))
        except Exception:
            pass
        return True

    user32.EnumWindows(WNDENUMPROC(cb), 0)
    return found


def edge_visible(windows, hwnd, x, y):
    """Is the point just inside this window's top edge not covered by a window above it?"""
    for h, (l, t, r, b) in windows:
        if h == hwnd:
            return True
        if l <= x < r and t <= y < b:
            return False
    return True


def idle_seconds():
    if not WIN:
        return 0
    try:
        lii = LASTINPUTINFO()
        lii.cbSize = ctypes.sizeof(lii)
        user32.GetLastInputInfo(ctypes.byref(lii))
        # & 0xFFFFFFFF keeps this right after the PC has been on for 25+ days (tick counter wraps)
        return ((kernel32.GetTickCount() - lii.dwTime) & 0xFFFFFFFF) / 1000.0
    except Exception:
        return 0


def input_stamp():
    """Windows' 'last keyboard/mouse input' counter. Changes on every input, says nothing about which key."""
    if not WIN:
        return None
    try:
        lii = LASTINPUTINFO()
        lii.cbSize = ctypes.sizeof(lii)
        user32.GetLastInputInfo(ctypes.byref(lii))
        return lii.dwTime
    except Exception:
        return None


def work_area(root):
    """Screen area above the taskbar."""
    try:
        r = wintypes.RECT()
        ctypes.windll.user32.SystemParametersInfoW(0x30, 0, ctypes.byref(r), 0)
        return r.left, r.top, r.right, r.bottom
    except Exception:
        return 0, 0, root.winfo_screenwidth(), root.winfo_screenheight()


def make_transparent_window(root, title):
    w = tk.Toplevel(root) if root else tk.Tk()
    w.title(title)
    w.overrideredirect(True)
    w.attributes("-topmost", True)
    w.config(bg=KEY)
    try:
        w.attributes("-transparentcolor", KEY)
    except tk.TclError:
        pass
    return w


def enable_dpi_awareness():
    """Crisp pixels on high-res screens."""
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


_instance_mutex = None


def already_running():
    """True if another Pingu is already on screen (so a second launch quietly does nothing)."""
    global _instance_mutex
    if not WIN:
        return False
    try:
        _instance_mutex = kernel32.CreateMutexW(None, False, r"Local\PenguinPal.SingleInstance")
        return kernel32.GetLastError() == 183          # ERROR_ALREADY_EXISTS
    except Exception:
        return False


def release_instance():
    """Let a freshly started Pingu (after Settings > Save) take over."""
    global _instance_mutex
    if _instance_mutex:
        try:
            kernel32.CloseHandle(_instance_mutex)
        except Exception:
            pass
        _instance_mutex = None


RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
RUN_NAME = "PenguinPal"


def launch_command():
    """How to start Pingu without a console window: pythonw + the launcher next to the package."""
    exe = sys.executable
    pyw = os.path.join(os.path.dirname(exe), "pythonw.exe")
    if os.path.exists(pyw):
        exe = pyw
    launcher = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "penguin.pyw")
    if os.path.exists(launcher):
        return '"%s" "%s"' % (exe, launcher)
    return '"%s" -m pingu' % exe                   # installed with pip


def startup_enabled():
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as key:
            winreg.QueryValueEx(key, RUN_NAME)
            return True
    except Exception:
        return False


def set_startup(on):
    """Start Pingu when you sign in to Windows (a per-user Run entry, no admin needed)."""
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as key:
            if on:
                winreg.SetValueEx(key, RUN_NAME, 0, winreg.REG_SZ, launch_command())
            else:
                try:
                    winreg.DeleteValue(key, RUN_NAME)
                except FileNotFoundError:
                    pass
        return True
    except Exception:
        return False
