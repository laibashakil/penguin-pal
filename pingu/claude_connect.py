"""Connect (or disconnect) Pingu and Claude Code.

Adds a few background "hooks" to ~/.claude/settings.json so Claude Code can tell the penguin
what's happening. A backup of your settings is saved first. The hook script itself
(claude_hook.py) is copied to ~/.penguin-pal/penguin_hook.py so it keeps working even if you
move this folder.
"""
import os
import sys
import json
import shutil
import datetime

HOME = os.path.expanduser("~")
PAL_DIR = os.path.join(HOME, ".penguin-pal")
SETTINGS = os.path.join(HOME, ".claude", "settings.json")
HERE = os.path.dirname(os.path.abspath(__file__))
EVENTS = ["SessionStart", "UserPromptSubmit", "PostToolUse", "PostToolUseFailure",
          "Notification", "Stop", "StopFailure", "SessionEnd"]
MARK = "penguin_hook.py"                 # installed name (also how we recognise our hooks)
HOOK_SOURCE = os.path.join(HERE, "claude_hook.py")


def short_path(path):
    """Windows trick to get a path without spaces (C:/Users/JOHNSM~1/...)."""
    try:
        import ctypes
        buf = ctypes.create_unicode_buffer(1024)
        if ctypes.windll.kernel32.GetShortPathNameW(path, buf, 1024):
            return buf.value
    except Exception:
        pass
    return path


def python_exe():
    exe = sys.executable
    folder = os.path.dirname(exe)
    for name in ("pythonw.exe", "pythonw3.exe"):   # pythonw = no flashing console windows
        cand = os.path.join(folder, name)
        if os.path.exists(cand):
            return cand
    return exe


def hook_handler(event, hook_path):
    py = short_path(python_exe()).replace("\\", "/")
    script = short_path(hook_path).replace("\\", "/")
    handler = {"type": "command", "async": True, "timeout": 15}
    if " " in py or " " in script:
        handler["command"] = '& "%s" "%s" %s' % (py, script, event)
        handler["shell"] = "powershell"
    else:
        handler["command"] = "%s %s %s" % (py, script, event)
    return handler


def load_settings():
    if not os.path.exists(SETTINGS):
        return {}
    with open(SETTINGS, encoding="utf-8") as f:
        text = f.read()
    return json.loads(text) if text.strip() else {}


def is_ours(group):
    return any(MARK in str(h.get("command", "")) for h in group.get("hooks", []) if isinstance(h, dict))


def remove_ours(settings):
    hooks = settings.get("hooks", {})
    for ev in list(hooks):
        if isinstance(hooks[ev], list):
            hooks[ev] = [g for g in hooks[ev] if not (isinstance(g, dict) and is_ours(g))]
            if not hooks[ev]:
                del hooks[ev]
    if "hooks" in settings and not settings["hooks"]:
        del settings["hooks"]


def connected(settings):
    for groups in settings.get("hooks", {}).values():
        if isinstance(groups, list) and any(isinstance(g, dict) and is_ours(g) for g in groups):
            return True
    return False


def save(settings):
    os.makedirs(os.path.dirname(SETTINGS), exist_ok=True)
    if os.path.exists(SETTINGS):
        stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
        shutil.copy2(SETTINGS, SETTINGS + ".penguin-backup-" + stamp)
    with open(SETTINGS, "w", encoding="utf-8") as f:
        json.dump(settings, f, indent=2)


def connect(settings):
    os.makedirs(PAL_DIR, exist_ok=True)
    hook_path = os.path.join(PAL_DIR, MARK)
    shutil.copy2(HOOK_SOURCE, hook_path)
    remove_ours(settings)
    hooks = settings.setdefault("hooks", {})
    for ev in EVENTS:
        hooks.setdefault(ev, []).append({"hooks": [hook_handler(ev, hook_path)]})
    save(settings)


def run_connect_dialog(parent=None):
    """Ask, then connect / update / disconnect. Works standalone or from Pingu's menu."""
    import tkinter as tk
    from tkinter import messagebox
    root = parent
    if root is None:
        root = tk.Tk()
        root.withdraw()
    title = "Penguin Pal + Claude Code"
    try:
        _run(messagebox, title, root)
    finally:
        if parent is None:
            root.destroy()


def _run(messagebox, title, root):
    opts = {"parent": root}
    try:
        settings = load_settings()
    except Exception as e:
        messagebox.showerror(title, "Couldn't read your Claude Code settings file:\n%s\n\n%s\n\n"
                             "Nothing was changed." % (SETTINGS, e), **opts)
        return
    if not os.path.exists(HOOK_SOURCE):
        messagebox.showerror(title, "claude_hook.py is missing from the pingu folder.", **opts)
        return
    try:
        if connected(settings):
            if messagebox.askyesno(title, "Your penguin is connected to Claude Code.\n\n"
                                          "Click Yes to update the connection, or No to disconnect.", **opts):
                connect(settings)
                messagebox.showinfo(title, "Updated! Start a new Claude Code session and say hi.", **opts)
            else:
                remove_ours(settings)
                save(settings)
                messagebox.showinfo(title, "Disconnected. Your penguin won't hear from Claude Code anymore.",
                                    **opts)
        elif messagebox.askyesno(title, "Connect your penguin to Claude Code?\n\n"
                                        "This adds a few background hooks to:\n%s\n"
                                        "(a backup copy is saved first)" % SETTINGS, **opts):
            connect(settings)
            messagebox.showinfo(title, "Connected!\n\nStart a new Claude Code session (terminal, "
                                       "VS Code or the Claude app) and your penguin will react.", **opts)
    except Exception as e:
        messagebox.showerror(title, "Something went wrong:\n%s\n\nIf anything changed, a backup of your "
                                    "settings is saved next to it." % e, **opts)


if __name__ == "__main__":
    run_connect_dialog()
