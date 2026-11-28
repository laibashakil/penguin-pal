"""Settings and file locations.

Your own settings live in ``~/.penguin-pal/settings.json``. It is created the first time
Pingu runs (from the welcome window) and can be changed any time from
right-click > Settings, or by editing the file and restarting Pingu.

Every setting is available here as an UPPER_CASE attribute, e.g. ``cfg.NAME``.
"""
import json
import os

PAL_DIR = os.path.join(os.path.expanduser("~"), ".penguin-pal")
SETTINGS_FILE = os.path.join(PAL_DIR, "settings.json")
STATS_FILE = os.path.join(PAL_DIR, "stats.json")
PRAYERS_FILE = os.path.join(PAL_DIR, "prayers.json")
NOTES_FILE = os.path.join(PAL_DIR, "notes.json")
EVENTS_FILE = os.path.join(PAL_DIR, "events.jsonl")
LINES_FILE = os.path.join(PAL_DIR, "lines.json")       # optional: your own speech lines
LOG_FILE = os.path.join(PAL_DIR, "pingu.log")

DEFAULTS = {
    # you and your penguin
    "name": "friend",              # what Pingu calls you
    "pet_name": "Pingu",
    "birthday": "",                # "MM-DD", e.g. "03-14": party hat all day
    # look and feel
    "pixel_size": 3,               # 2 = tiny, 3 = normal, 4 = big
    "walk_speed": 1.0,
    "chat_every": [40, 100],       # seconds between random lines (min, max)
    "away_seconds": 300,           # naps after this long without keyboard/mouse
    # feeling close
    "eyes_follow": True,
    "lonely_after_min": 90,        # active minutes without any affection = lonely
    "loved_at": 10,                # pets/tickles/cuddles/snacks in a day = extra bouncy
    "note_every_min": 45,
    "typing_buddy": True,
    "bored_after_min": 30,
    # getting (cutely) angry
    "can_get_angry": True,
    "angry_max_min": 3,            # always calms down on its own after this long
    "bedtime_hour": 1,             # still on the computer after this hour (1 = 1am) = "go to sleep!!"
    # health
    "water_every_min": 60,
    "stand_every_min": 45,
    "stand_again_min": 10,
    "break_seconds": 180,
    # pomodoro
    "pomo_focus_min": 25,
    "pomo_break_min": 5,
    "pomo_sound": True,
    # prayer times
    "prayer_reminders": False,
    "prayer_city": "Makkah",
    "prayer_lat": 21.4225,
    "prayer_lng": 39.8262,
    "prayer_tz": "auto",           # "auto" = this computer's time zone, or hours from UTC like 5 or 5.5
    "prayer_method": "makkah",     # see prayer.METHODS
    "asr_hanafi": False,           # True = Hanafi Asr (later), False = Shafi'i/Maliki/Hanbali
    "prayer_offsets": {"Fajr": 0, "Dhuhr": 0, "Asr": 0, "Maghrib": 0, "Isha": 0},
    "prayer_nag_min": 15,
    "prayer_urgent_min": 15,
    "prayer_urgent_nag_min": 3,
    "prayer_sound": True,
}

TEST_MODE = False
_values = {}


def _coerce(value, default):
    """Keep a setting's type sane even if settings.json was edited by hand."""
    if isinstance(default, bool):
        return value if isinstance(value, bool) else str(value).lower() in ("1", "true", "yes", "on")
    if isinstance(default, int) and not isinstance(default, bool):
        return int(float(value))
    if isinstance(default, float):
        return float(value)
    if isinstance(default, list):
        if not isinstance(value, (list, tuple)):
            raise ValueError("expected a list")
        return list(value)
    if isinstance(default, dict):
        merged = dict(default)
        merged.update({k: v for k, v in dict(value).items() if k in default})
        return merged
    return value


def apply(values=None):
    """Use these settings (missing ones fall back to the defaults)."""
    _values.clear()
    for key, default in DEFAULTS.items():
        value = default
        if values and key in values:
            try:
                value = _coerce(values[key], default)
            except (TypeError, ValueError):
                value = default
        _values[key] = value
        globals()[key.upper()] = value
    try:                                         # (min, max) seconds, both at least 1
        lo, hi = sorted(int(x) for x in _values["chat_every"])
        _values["chat_every"] = [max(1, lo), max(1, hi)]
    except (TypeError, ValueError):
        _values["chat_every"] = list(DEFAULTS["chat_every"])
    globals()["CHAT_EVERY"] = tuple(_values["chat_every"])


def current():
    return dict(_values)


def is_first_run():
    return not os.path.exists(SETTINGS_FILE)


def load():
    data = {}
    try:
        with open(SETTINGS_FILE, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        pass
    apply(data)
    return current()


def save(values):
    merged = current()
    merged.update(values)
    apply(merged)
    os.makedirs(PAL_DIR, exist_ok=True)
    with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
        json.dump(current(), f, indent=2, ensure_ascii=False)


def enable_test_mode():
    """Everything happens within minutes, for trying features out (run with --test)."""
    global TEST_MODE, WATER_EVERY_MIN, STAND_EVERY_MIN, STAND_AGAIN_MIN, PRAYER_NAG_MIN
    global PRAYER_URGENT_NAG_MIN, BREAK_SECONDS
    TEST_MODE = True
    WATER_EVERY_MIN, STAND_EVERY_MIN, STAND_AGAIN_MIN, PRAYER_NAG_MIN = 1, 2, 1, 1
    PRAYER_URGENT_NAG_MIN = 1
    BREAK_SECONDS = 30


apply()
