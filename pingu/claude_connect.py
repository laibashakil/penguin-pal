"""Connect (or disconnect) Pingu and Claude Code.

Adds a few background "hooks" to Claude Code's settings.json so Claude Code can tell the penguin
what's happening. A backup of your settings is saved first. The hook script itself
(claude_hook.py) is copied to ~/.penguin-pal/penguin_hook.py so it keeps working even if you
move this folder.

Several Claude accounts? Claude Code keeps each one in its own config folder (the default
~/.claude, or whatever CLAUDE_CONFIG_DIR points at, e.g. ~/.claude-work). Pingu finds them all
and connects every one, and when Pingu starts it quietly connects any new one it finds.
"""
import datetime
import glob
import json
import os
import re
import shutil
import sys

HOME = os.path.expanduser("~")
PAL_DIR = os.path.join(HOME, ".penguin-pal")
DEFAULT_DIR = os.path.join(HOME, ".claude")
SETTINGS = os.path.join(DEFAULT_DIR, "settings.json")
KNOWN_DIRS_FILE = os.path.join(PAL_DIR, "claude_dirs.json")   # config folders we connected before
HERE = os.path.dirname(os.path.abspath(__file__))
EVENTS = ["SessionStart", "UserPromptSubmit", "PostToolUse", "PostToolUseFailure",
          "Notification", "Stop", "StopFailure", "SessionEnd"]
MARK = "penguin_hook.py"                 # installed name (also how we recognise our hooks)
HOOK_SOURCE = os.path.join(HERE, "claude_hook.py")
HOOK_PATH = os.path.join(PAL_DIR, MARK)
# older versions wrote the hook as a Windows short path (C:/Users/me/PENGUI~1/PENGUI~1.PY)
OLD_SHORT_MARK = re.compile(r"pengui~\d+[\\/]+pengui~\d+\.py", re.I)
# things that only a real Claude Code config folder has
CONFIG_SIGNS = ("settings.json", ".credentials.json", "projects", "history.jsonl", "sessions")
KEEP_BACKUPS = 5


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


def no_spaces(path):
    """Only shorten paths that need it, so our hook stays recognisable by its name."""
    return short_path(path) if " " in path else path


def python_exe():
    exe = sys.executable
    folder = os.path.dirname(exe)
    for name in ("pythonw.exe", "pythonw3.exe"):   # pythonw = no flashing console windows
        cand = os.path.join(folder, name)
        if os.path.exists(cand):
            return cand
    return exe


def hook_handler(event, hook_path=HOOK_PATH):
    py = no_spaces(python_exe()).replace("\\", "/")
    script = no_spaces(hook_path).replace("\\", "/")
    handler = {"type": "command", "async": True, "timeout": 15}
    if " " in py or " " in script:
        handler["command"] = '& "%s" "%s" %s' % (py, script, event)
        handler["shell"] = "powershell"
    else:
        handler["command"] = "%s %s %s" % (py, script, event)
    return handler


# ---------------- finding Claude Code's config folders ----------------
def _key(path):
    return os.path.normcase(os.path.abspath(path))


def looks_like_config_dir(path):
    return os.path.isdir(path) and any(os.path.exists(os.path.join(path, s)) for s in CONFIG_SIGNS)


def load_known_dirs():
    try:
        with open(KNOWN_DIRS_FILE, encoding="utf-8") as f:
            dirs = json.load(f)
        return [d for d in dirs if isinstance(d, str)]
    except (OSError, ValueError):
        return []


def save_known_dirs(dirs):
    try:
        os.makedirs(PAL_DIR, exist_ok=True)
        with open(KNOWN_DIRS_FILE, "w", encoding="utf-8") as f:
            json.dump(sorted(set(dirs)), f, indent=2)
    except OSError:
        pass


def config_dirs():
    """Every Claude Code config folder on this computer: ~/.claude, $CLAUDE_CONFIG_DIR,
    ~/.claude-<anything> (one per account) and any folder we connected before."""
    found = [DEFAULT_DIR]
    env = os.environ.get("CLAUDE_CONFIG_DIR", "").strip().strip('"')
    if env:
        found.append(os.path.expanduser(env))
    for pattern in (".claude-*", ".claude_*", ".claude.*"):
        found += [p for p in glob.glob(os.path.join(HOME, pattern)) if looks_like_config_dir(p)]
    found += [d for d in load_known_dirs() if os.path.isdir(d)]
    out, seen = [], set()
    for d in found:
        k = _key(d)
        if k not in seen:
            seen.add(k)
            out.append(os.path.abspath(d))
    return out


def settings_path(config_dir):
    return os.path.join(config_dir, "settings.json")


def nice_name(config_dir):
    home = _key(HOME)
    k = _key(config_dir)
    name = "~" + config_dir[len(HOME):] if k.startswith(home + os.sep) else config_dir
    name = name.replace("\\", "/")
    return name + (" (default)" if k == _key(DEFAULT_DIR) else "")


# ---------------- reading and writing one settings file ----------------
def load_settings(path=SETTINGS):
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as f:
        text = f.read()
    return json.loads(text) if text.strip() else {}


def is_ours_command(command):
    command = str(command or "")
    return MARK in command.lower() or bool(OLD_SHORT_MARK.search(command))


def is_ours(group):
    return any(is_ours_command(h.get("command")) for h in group.get("hooks", []) if isinstance(h, dict))


def remove_ours(settings):
    hooks = settings.get("hooks", {})
    if not isinstance(hooks, dict):
        return
    for ev in list(hooks):
        if isinstance(hooks[ev], list):
            hooks[ev] = [g for g in hooks[ev] if not (isinstance(g, dict) and is_ours(g))]
            if not hooks[ev]:
                del hooks[ev]
    if "hooks" in settings and not settings["hooks"]:
        del settings["hooks"]


def connected(settings):
    hooks = settings.get("hooks", {})
    if not isinstance(hooks, dict):
        return False
    for groups in hooks.values():
        if isinstance(groups, list) and any(isinstance(g, dict) and is_ours(g) for g in groups):
            return True
    return False


def up_to_date(settings):
    """Exactly one hook of ours per event, pointing at this Python and the installed script."""
    hooks = settings.get("hooks", {})
    if not isinstance(hooks, dict):
        return False
    for ev in EVENTS:
        ours = [g for g in hooks.get(ev, []) if isinstance(g, dict) and is_ours(g)]
        if len(ours) != 1 or ours[0].get("hooks") != [hook_handler(ev)]:
            return False
    extra = [ev for ev, groups in hooks.items() if ev not in EVENTS and isinstance(groups, list)
             and any(isinstance(g, dict) and is_ours(g) for g in groups)]
    return not extra


def prune_backups(path):
    backups = sorted(glob.glob(path + ".penguin-backup-*"))
    for old in backups[:-KEEP_BACKUPS]:
        try:
            os.remove(old)
        except OSError:
            pass


def save(settings, path=SETTINGS):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if os.path.exists(path):
        stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
        shutil.copy2(path, path + ".penguin-backup-" + stamp)
        prune_backups(path)
    tmp = path + ".penguin-tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(settings, f, indent=2)
    os.replace(tmp, path)


def install_hook_script():
    os.makedirs(PAL_DIR, exist_ok=True)
    shutil.copy2(HOOK_SOURCE, HOOK_PATH)


def connect(settings, path=SETTINGS):
    install_hook_script()
    remove_ours(settings)
    hooks = settings.setdefault("hooks", {})
    for ev in EVENTS:
        hooks.setdefault(ev, []).append({"hooks": [hook_handler(ev)]})
    save(settings, path)


# ---------------- all accounts at once ----------------
def status():
    """[(config_dir, connected?, error or None)] for every config folder found."""
    out = []
    for d in config_dirs():
        try:
            out.append((d, connected(load_settings(settings_path(d))), None))
        except Exception as e:
            out.append((d, False, e))
    return out


def connect_all(dirs=None):
    """Connect (or refresh) every config folder. Returns {config_dir: error} for any that failed."""
    install_hook_script()
    failed, done = {}, []
    for d in dirs or config_dirs():
        try:
            path = settings_path(d)
            connect(load_settings(path), path)
            done.append(d)
        except Exception as e:
            failed[d] = e
    save_known_dirs(load_known_dirs() + done)
    return failed


def disconnect_all():
    failed = {}
    for d in config_dirs():
        path = settings_path(d)
        try:
            settings = load_settings(path)
            if connected(settings):
                remove_ours(settings)
                save(settings, path)
        except Exception as e:
            failed[d] = e
    save_known_dirs([])
    return failed


def sync():
    """On Pingu's start: if you connected Claude Code before, make sure every account is connected
    and up to date (new account folder, Python moved, Pingu updated). Touches nothing otherwise."""
    try:
        states = status()
        if not any(on for _, on, _ in states):
            return []
        if os.path.exists(HOOK_SOURCE):
            same = False
            try:
                with open(HOOK_SOURCE, "rb") as a, open(HOOK_PATH, "rb") as b:
                    same = a.read() == b.read()
            except OSError:
                pass
            if not same:
                install_hook_script()
        todo = []
        for d, _, err in states:
            if err is None and not up_to_date(load_settings(settings_path(d))):
                todo.append(d)
        if todo:
            connect_all(todo)
        return todo
    except Exception:
        import traceback
        traceback.print_exc()
        return []


# ---------------- the dialog ----------------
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


def _problems(failed):
    return "\n".join("  %s: %s" % (nice_name(d), e) for d, e in failed.items())


def _run(messagebox, title, root):
    opts = {"parent": root}
    if not os.path.exists(HOOK_SOURCE):
        messagebox.showerror(title, "claude_hook.py is missing from the pingu folder.", **opts)
        return
    states = status()
    unreadable = {d: e for d, _, e in states if e is not None}
    if unreadable:
        messagebox.showwarning(title, "Couldn't read these Claude Code settings files, so they'll be "
                                      "skipped:\n%s" % _problems(unreadable), **opts)
    states = [(d, on) for d, on, e in states if e is None]
    if not states:
        return
    listing = "\n".join("  %s %s" % ("✓" if on else "•", nice_name(d)) for d, on in states)
    try:
        if any(on for _, on in states):
            answer = messagebox.askyesnocancel(
                title, "Claude Code accounts found on this computer (✓ = connected):\n\n%s\n\n"
                       "Yes: connect / update all of them\nNo: disconnect all of them\n"
                       "Cancel: leave everything as it is" % listing, **opts)
            if answer is None:
                return
            if answer:
                failed = connect_all([d for d, _ in states])
                msg = "Connected %d account%s! Start a new Claude Code session and say hi." % (
                    len(states) - len(failed), "" if len(states) - len(failed) == 1 else "s")
            else:
                failed = disconnect_all()
                msg = "Disconnected. Your penguin won't hear from Claude Code anymore."
        elif messagebox.askyesno(title, "Connect your penguin to Claude Code?\n\n"
                                        "Found these Claude Code accounts:\n%s\n\n"
                                        "This adds a few background hooks to each one's settings.json\n"
                                        "(a backup copy is saved first)." % listing, **opts):
            failed = connect_all([d for d, _ in states])
            msg = ("Connected!\n\nStart a new Claude Code session (terminal, VS Code or the Claude app) "
                   "with any of your accounts and your penguin will react.")
        else:
            return
        if failed:
            msg += "\n\nThese didn't work:\n" + _problems(failed)
        messagebox.showinfo(title, msg, **opts)
    except Exception as e:
        messagebox.showerror(title, "Something went wrong:\n%s\n\nIf anything changed, a backup of your "
                                    "settings is saved next to it." % e, **opts)


if __name__ == "__main__":
    run_connect_dialog()
