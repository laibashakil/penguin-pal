"""The penguin itself: state, movement, drawing and mouse handling."""

import datetime
import json
import math
import random
import time
import tkinter as tk
import traceback

from . import config as cfg
from .anger import AngerMixin, CALM_MODES, NICE_LINES
from .art import (
    ANGER_MARK,
    BLANKET,
    BOW_CENTER,
    CONFETTI,
    EXCLAIM,
    EYE_FRAMES,
    FEET_GAP,
    FOODS,
    FRAMES,
    GRID_H,
    GRID_W,
    HAT,
    HEART,
    KEY,
    LAPTOP,
    NOTE,
    OFF_X,
    OFF_Y,
    PALETTE,
    PARTICLE_COLORS,
    SPARK_COLORS,
    SPRITE_W,
    STEAM,
    shift_eyes,
)
from .bubble import Bubble
from .claude import ClaudeMixin
from .closeness import ClosenessMixin
from .corner import CornerMixin
from .dialogs import DialogsMixin
from .health import HealthMixin
from .lines import LINES
from .modes import ModesMixin
from .pomodoro import Pomodoro
from .winapi import (
    WIN,
    edge_visible,
    idle_seconds,
    list_windows,
    make_transparent_window,
    set_startup,
    startup_enabled,
    user32,
    window_rect,
    work_area,
)

TICK = 0.033            # seconds per animation tick
THROW_SPEED = 6         # px/tick at pixel size 3: faster than this counts as a throw
MAX_SPEED = 40          # px/tick at pixel size 3: the hardest possible throw
# what it still says in a nap you started: reminders, sleep talk and the pomodoro
NAP_LINES = ("prayer_", "stand", "water", "pomo_", "stir", "nap")
REPEAT_AFTER = 45 * 60  # seconds before the exact same line can come up again (if there's another choice)
TIME_CHAT_EVERY = 20 * 60   # seconds between time-of-day lines ("afternoon slump?" etc.)


class Penguin(ModesMixin, HealthMixin, ClaudeMixin, ClosenessMixin, AngerMixin, CornerMixin, DialogsMixin):
    """Pingu: one see-through, always-on-top window, updated about 30 times a second by think()."""

    def __init__(self, first_run=False):
        self.root = root = make_transparent_window(None, cfg.PET_NAME)

        dpi = root.winfo_fpixels("1i")
        self.S = S = max(2, round(cfg.PIXEL_SIZE * dpi / 96))
        self.w, self.h = GRID_W * S, GRID_H * S

        self.canvas = tk.Canvas(root, width=self.w, height=self.h, bg=KEY,
                                highlightthickness=0, bd=0)
        self.canvas.pack()

        self.images = {}
        for name, rows in FRAMES.items():
            self.images[(name, False)] = self.make_image(rows, False)
            self.images[(name, True)] = self.make_image(rows, True)
        if cfg.EYES_FOLLOW:                       # extra copies with the pupils moved (screen direction)
            for name in EYE_FRAMES:
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        if dx or dy:
                            for flip in (False, True):
                                art = shift_eyes(FRAMES[name], -dx if flip else dx, dy)
                                self.images[(name, flip, dx, dy)] = self.make_image(art, flip)
        self.sprite = self.canvas.create_image(OFF_X * S, OFF_Y * S, anchor="nw",
                                               image=self.images[("idle", False)])
        self.bubble = Bubble(root, S)

        self.frame = "idle"
        self.facing_left = False
        self.hop = 0.0
        self.particles = []
        self.mode = "idle"
        self.mode_ticks = 0
        self.tick = 0
        self.blink = 0
        self.dir = 1
        self.vx = self.vy = 0.0
        self.drag_trail = []        # recent (time, x, y) mouse samples, for the throw speed
        self.thrown = False         # flying because you threw it (it loves that)
        self.deep_nap = False       # you put it to bed: it sleeps until you wake it
        self.user_action = False    # True while handling something you did (click, menu)
        self.down = False
        self.dragging = False
        self.platform = None        # hwnd of the window it's standing on (None = taskbar)
        self.plat_rect = None
        self.rode = False
        self.jump = None
        self.berry = None
        self.away = False
        self.clicks = []
        self.shake = 0               # side-to-side wobble (giggling, stomping, grooving)
        self.ptr = (0, 0)            # mouse position this tick
        self.next_chat = 30 * random.randint(25, 50)
        self.said_at = {}            # line text -> when it was last said (so lines don't repeat too soon)
        self.last_time_chat = 0.0    # last "good morning / afternoon slump / ..." line
        self.stats = self.load_stats()
        self.init_health()
        self.init_claude()
        self.init_closeness()
        self.init_anger()
        self.init_corner()
        self.pomo = Pomodoro(self)   # its own little timer window

        self.area = work_area(root)
        left, top, right, bottom = self.area
        self.x = (left + right) / 2 - self.w / 2
        self.y = self.floor()
        self.place()

        self.canvas.bind("<ButtonPress-1>", self.on_down)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_up)
        self.canvas.bind("<Motion>", self.on_hover)
        self.canvas.bind("<Button-3>", self.on_menu)
        self.build_menu()

        self.set_mode("wave")
        self.refresh_moods()
        self.greet()
        if first_run:
            root.after(900, lambda: self.open_settings(welcome=True))
        root.after(33, self.step)

    def build_menu(self):
        root = self.root

        def submenu(label):
            sub = tk.Menu(self.menu, tearoff=0)
            self.menu.add_cascade(label=label, menu=sub)
            return sub

        self.menu = tk.Menu(root, tearoff=0)
        if cfg.PRAYER_REMINDERS:
            self.menu.add_command(label="I've prayed", command=self.by_you(self.mark_prayed))
            self.prayed_idx = self.menu.index("end")
            self.prayer_menu = submenu("Prayer")
            self.prayer_menu.add_command(label="Prayer times today", command=self.show_prayer_times)
            self.prayer_menu.add_command(label="Pause prayer reminders till Fajr", command=self.toggle_prayer_pause)
            self.menu.add_separator()
        self.menu.add_command(label="I drank water", command=self.by_you(self.drank_water))
        self.menu.add_command(label="I stretched", command=self.by_you(self.stretched))
        self.menu.add_command(label="My day so far", command=self.show_day)
        self.menu.add_separator()
        feed = submenu("Feed")
        feed.add_command(label="Strawberry", command=self.by_you(self.feed))
        feed.add_command(label="Fish", command=self.by_you(self.feed, "fish"))
        feed.add_command(label="Cake", command=self.by_you(self.feed, "cake"))
        play = submenu("Play")
        play.add_command(label="Chase my mouse", command=self.by_you(self.start_chase))
        play.add_command(label="Climb a window", command=self.by_you(self.try_climb, True))
        play.add_command(label="Go for a walk", command=self.by_you(self.set_mode, "walk"))
        play.add_command(label="Nap time", command=self.by_you(self.nap))
        play.add_command(label="Say something!", command=self.by_you(self.chatter, True))
        corner = submenu("Stay in a corner")
        for label, side in (("Left corner", "left"), ("Right corner", "right"), ("No, roam around", "")):
            corner.add_radiobutton(label=label, variable=self.corner_var, value=side,
                                   command=self.by_you(self.set_corner, side))
        pomo = submenu("Pomodoro")
        pomo.add_command(label="Start (%d min focus / %d min break)" % (cfg.POMO_FOCUS_MIN, cfg.POMO_BREAK_MIN),
                         command=self.by_you(self.start_pomo))
        pomo.add_command(label="Stop", command=self.stop_pomo)
        us = submenu("Us")
        us.add_command(label="Our friendship <3", command=self.show_bond)
        us.add_command(label="My gift collection", command=self.show_gifts)
        us.add_command(label="Notes for me...", command=self.open_notes)
        us.add_command(label="Claude tasks today?", command=lambda: self.bubble.show(
            "%d claude tasks today!" % self.tasks_today()))
        self.menu.add_command(label="Say sorry", command=self.by_you(self.say_sorry))
        self.menu.add_separator()
        self.menu.add_command(label="Settings...", command=self.open_settings)
        self.menu.add_command(label="Connect to Claude Code...", command=self.connect_claude)
        self.start_var = tk.BooleanVar(value=startup_enabled())
        self.menu.add_checkbutton(label="Start with Windows", variable=self.start_var,
                                  command=lambda: set_startup(self.start_var.get()))
        self.menu.add_separator()
        self.menu.add_command(label="Say bye to %s (quit)" % cfg.PET_NAME, command=self.quit_app)

    def make_image(self, rows, flip):
        img = tk.PhotoImage(width=SPRITE_W, height=len(rows))
        for y, row in enumerate(rows):
            if flip:
                row = row[::-1]
            x = 0
            while x < len(row):
                if row[x] == ".":
                    x += 1
                    continue
                start, colors = x, []
                while x < len(row) and row[x] != ".":
                    colors.append(PALETTE[row[x]])
                    x += 1
                img.put("{" + " ".join(colors) + "}", to=(start, y))
        return img.zoom(self.S)

    def say(self, kind, force=False, ticks=None, **fmt):
        if self.bubble.visible and not force:
            return
        if self.in_deep_nap() and not self.user_action and not kind.startswith(NAP_LINES):
            return                                # fast asleep: no chatter
        if kind in NICE_LINES:
            self.last_nice = time.time()          # (leaving right after this makes it huffy)
        now = time.time()
        options = LINES[kind]
        fresh = [t for t in options if now - self.said_at.get(t, 0) > REPEAT_AFTER]
        line = random.choice(fresh or options)
        self.said_at[line] = now
        text = line.replace("{name}", cfg.NAME).replace("{pet}", cfg.PET_NAME)
        for k, v in fmt.items():
            text = text.replace("{" + k + "}", str(v))
        self.bubble.show(text, ticks)

    def is_talking(self):
        return self.bubble.visible and self.bubble.ticks > 30

    def surface_top(self):
        return self.plat_rect[1] if self.platform else self.area[3]

    def floor(self):
        return self.surface_top() - self.h + FEET_GAP * self.S

    def feet_y(self, y=None):
        return (self.y if y is None else y) + self.h - FEET_GAP * self.S

    def center_x(self):
        return self.x + self.w / 2

    def place(self):
        self.root.geometry("%dx%d+%d+%d" % (self.w, self.h, int(self.x), int(self.y)))

    def fall(self, kind=None, vy=0.0, vx=0.0):
        self.berry = None
        self.platform = None
        self.plat_rect = None
        self.mode = "falling"
        self.vx, self.vy = vx, vy
        self.thrown = False
        if kind:
            self.say(kind, force=True)
        if kind == "vanished":
            self.note_knock()                     # its window disappeared from under it (3x = angry)

    def time_kind(self):
        now = datetime.datetime.now()
        h = now.hour
        if now.weekday() == 4 and random.random() < 0.4:
            return "friday"
        if h >= 23 or h < 5:
            return "night"
        if h < 12:
            return "morning"
        if h < 18:
            return "afternoon"
        return "evening"

    def chatter(self, force=False):
        now = time.time()
        if self.notes and now >= self.next_note and random.random() < 0.5:
            self.next_note = now + cfg.NOTE_EVERY_MIN * 60
            self.say("note", force=True, ticks=350, note=random.choice(self.notes)["text"])
            return
        r = random.random()
        if self.bday_cache and r < 0.4:
            kind = "bday"
        elif self.lonely_cache and r < 0.35:
            kind = "lonely_chat"
        elif self.loved_cache and r < 0.3:
            kind = "loved"
        elif self.platform and r < 0.3:
            kind = "window"
        elif r < 0.45 and now - self.last_time_chat > TIME_CHAT_EVERY:
            self.last_time_chat = now
            kind = self.time_kind()               # morning / afternoon / evening... now and then
        elif r < 0.8:
            kind = random.choice(("affirm", "affirm", "love_note"))
        else:
            kind = "any"
        self.say(kind, force=force)

    def by_you(self, fn, *args):
        """Wrap a menu command: things you ask for can wake it from a nap you started."""
        def run():
            self.user_action = True
            try:
                return fn(*args)
            finally:
                self.user_action = False
        return run

    def in_deep_nap(self):
        return self.deep_nap and self.mode == "sleep"

    def nap(self):
        """Nap time from the menu: tucked in, and it sleeps until you wake it up."""
        self.set_mode("sleep")
        if self.mode == "sleep":
            self.deep_nap = True
            self.tucked = True
            self.say("nap", force=True)

    def set_mode(self, m):
        if self.in_deep_nap() and m != "sleep" and not self.user_action:
            return                # you put it to bed: only you can wake it
        if m != "sleep":
            self.deep_nap = False
        if self.mode == "chase" and getattr(self, "chase_armed", False) and m != "chase":
            self.hop = 0
            self.fall()           # it's flying mid-chase: drop down instead of teleporting to the floor
            return
        if self.is_angry() and m in CALM_MODES:
            m = "angry" if self.pending_outburst else "sulk"   # anger beats ordinary moods
        if m == "idle" and self.cc_sessions:
            m = "cowork"          # Claude is working: sit and type along
        self.mode = m
        if m == "idle":
            self.mode_ticks = random.randint(60, 180)
        elif m == "walk":
            self.mode_ticks = random.randint(150, 450)
            if random.random() < 0.5:
                self.dir = -self.dir
        elif m == "sleep":
            self.mode_ticks = random.randint(300, 700)
            self.tucked = self.is_night()
        elif m == "happy":
            self.mode_ticks = 24
            for _ in range(10):
                self.add_spark(random.uniform(3, 30))
        elif m == "wave":
            self.mode_ticks = 60
        elif m == "pet":
            self.mode_ticks = 45
        elif m == "dizzy":
            self.mode_ticks = 75
            self.dizzy_pokes = 0
        elif m == "eat":
            self.mode_ticks = 50
        elif m == "celebrate":
            self.mode_ticks = 60
        elif m == "sad":
            self.mode_ticks = 90
        elif m == "alert":
            self.mode_ticks = 150
        elif m == "cowork":
            self.mode_ticks = 0
        elif m == "chase":
            self.mode_ticks = 300         # gives up after ~10 seconds
        elif m == "giggle":
            self.mode_ticks = 30
        elif m == "laugh":
            self.mode_ticks = 80
            self.laugh_tickles = 0
        elif m == "startled":
            self.mode_ticks = 18
        elif m == "cuddle":
            self.mode_ticks = 0
            self.cuddle_t = 0
        elif m == "stretch":
            self.mode_ticks = 100
        elif m == "seek":
            self.mode_ticks = 400
        elif m == "gift":
            self.mode_ticks = 120
        elif m == "groove":
            self.mode_ticks = 0
        elif m == "angry":
            self.mode_ticks = 150
        elif m == "sulk":
            self.mode_ticks = 0
        elif m == "claude_mad":
            self.mode_ticks = 100

    def react(self, m, ticks=None):
        """Show a reaction without breaking a drag, jump or fall in progress."""
        if self.mode in ("dragged", "falling", "jump", "feeding"):
            return
        self.set_mode(m)
        if ticks:
            self.mode_ticks = ticks

    def save_stats(self):
        try:
            with open(cfg.STATS_FILE, "w", encoding="utf-8") as f:
                json.dump(self.stats, f)
        except Exception:
            pass

    def start_chase(self):
        if self.mode in ("dragged", "falling", "jump", "feeding", "chase"):
            return
        self.set_mode("chase")
        self.chase_armed = False          # your mouse starts on the penguin (you just clicked it)
        self.say("chase_start", force=True)

    def choose_next(self):
        if self.corner:
            self.corner_next()                # asked to stay put: keep busy in the corner
            return
        now = time.time()
        if self.lonely_cache and now > self.next_seek:
            self.next_seek = now + 180
            self.seek_line = "lonely"
            self.set_mode("seek")             # waddle over to your cursor
            return
        if self.gift_ready() and random.random() < 0.03 and self.give_gift():
            return
        night = self.time_kind() == "night"
        r = random.randint(0, 99)
        if r < (25 if night else 10):
            self.set_mode("sleep")
        elif r < 35 and self.try_climb():
            pass
        elif self.platform and r < 45:
            self.fall("jumpoff", vy=-6 * self.S / 3)
        elif r < 80:
            self.set_mode("walk")
        else:
            self.set_mode("idle")

    def try_climb(self, force=False):
        wins = list_windows()
        if not wins:
            if force:
                self.bubble.show("no windows to climb :(")
            return False
        fg = user32.GetForegroundWindow() if WIN else None
        order = sorted(wins, key=lambda w: 0 if w[0] == fg else 1)
        for hwnd, (l, t, r, b) in order[:6]:
            if hwnd == self.platform:
                continue
            if t - self.h < self.area[1] + 10 or r - l < self.w * 1.5:
                continue
            for _ in range(6):
                cx = random.uniform(l + self.w * 0.6, r - self.w * 0.6)
                if edge_visible(wins, hwnd, cx, t + 3):
                    tx = cx - self.w / 2
                    ty = t - self.h + FEET_GAP * self.S
                    rise = max(0, self.y - ty)
                    self.jump = {"x0": self.x, "y0": self.y, "x1": tx, "y1": ty, "t": 0,
                                 "T": int(28 + min(30, rise / 25)), "peak": 50 + rise * 0.25,
                                 "hwnd": hwnd}
                    self.dir = 1 if tx > self.x else -1
                    self.facing_left = self.dir < 0
                    self.platform = None
                    self.plat_rect = None
                    self.mode = "jump"
                    if random.random() < 0.6:
                        self.say("climb", force=True)
                    return True
        if force:
            self.bubble.show("can't reach any windows :(")
        return False

    def try_land(self, prev_feet, new_feet):
        """While falling: is there a window top to land on between these heights?"""
        cx = self.center_x()
        wins = list_windows()
        best = None
        for hwnd, (l, t, r, b) in wins:
            if prev_feet - 2 <= t <= new_feet and l + 10 <= cx <= r - 10:
                if t - self.h < self.area[1]:
                    continue
                if edge_visible(wins, hwnd, cx, t + 3) and (best is None or t < best[1][1]):
                    best = (hwnd, (l, t, r, b))
        return best

    def step(self):
        try:
            self.think()
        except tk.TclError:
            return
        except Exception as err:
            # log each different error, and a repeating one at most once a minute
            now = time.time()
            if repr(err) != getattr(self, "last_error", None) or now - getattr(self, "last_error_at", 0) > 60:
                self.last_error, self.last_error_at = repr(err), now
                traceback.print_exc()
        self.root.after(33, self.step)

    def think(self):
        self.tick += 1
        S = self.S
        sp = S / 3
        try:
            self.ptr = self.root.winfo_pointerxy()
        except tk.TclError:
            pass
        if self.tick % 60 == 0:
            self.area = work_area(self.root)
            self.root.attributes("-topmost", True)
            self.root.lift()
            if self.bubble.visible:
                self.bubble.win.lift()

        # notice when you're away / back
        if self.tick % 30 == 0:
            idle = idle_seconds()
            self.refresh_moods()
            if self.maybe_good_morning(idle):
                pass
            elif not self.away and idle > cfg.AWAY_SECONDS and self.mode in ("idle", "walk", "sleep", "cuddle", "busy", "homing"):
                self.away = True
                if not self.in_deep_nap():
                    self.set_mode("sleep")
                    self.say("sleepy", force=True)
            elif self.away and idle < 2:
                self.away = False
                if not self.in_deep_nap():
                    self.set_mode("wave")
                    self.say("back", force=True)
            try:
                self.check_reminders()
            except Exception:
                traceback.print_exc()

        # ride the window it's standing on
        if self.platform and self.mode not in ("dragged", "falling", "jump"):
            rect = window_rect(self.platform)
            if rect is None or rect[1] - self.h < self.area[1]:
                self.fall("vanished")
            else:
                dx = rect[0] - self.plat_rect[0]
                dy = rect[1] - self.plat_rect[1]
                if dx or dy:
                    self.x += dx
                    if abs(dx) + abs(dy) > 4 and not self.rode:
                        self.rode = True
                        self.say("ride", force=True)
                else:
                    self.rode = False
                self.plat_rect = rect
                cx = self.center_x()
                if cx < rect[0] or cx > rect[2]:
                    self.fall("vanished")
                elif self.tick % 15 == 0:
                    wins = list_windows()
                    if not edge_visible(wins, self.platform, cx, rect[1] + 3):
                        self.fall()

        # little notes from Claude Code
        if self.tick % 15 == 0:
            self.poll_events()
        if self.cc_sessions and time.time() - self.cc_last_event > 900:
            self.cc_sessions.clear()

        if self.tick % 3 == 0:
            self.check_cuddle()
        if cfg.EYES_FOLLOW and self.tick % 2 == 0:
            self.update_look()
        if cfg.TYPING_BUDDY:
            self.track_typing()

        m = self.mode
        self.shake = 0

        handler = getattr(self, "_mode_" + m, None)
        if handler is not None:
            handler()

        if self.mode != "sleep":
            self.deep_nap = False                 # dragged, fed or fell: the nap is over

        # stick to the floor / window top
        if self.mode not in ("dragged", "falling", "jump", "chase"):
            self.y = self.floor()

        # random chatter
        self.next_chat -= 1
        if self.next_chat <= 0:
            self.next_chat = 30 * random.randint(cfg.CHAT_EVERY[0], cfg.CHAT_EVERY[1])
            if self.mode in ("idle", "walk"):
                self.chatter()

        if self.mode != "dragged":
            self.place()
        self.update_particles()
        self.draw()
        head_y = self.y + (OFF_Y + 6 - round(self.hop)) * S
        self.bubble.follow(self.center_x(), head_y, self.area)

    def draw(self):
        S = self.S
        key = (self.frame, self.facing_left)
        if self.look != (0, 0) and key + self.look in self.images:
            key = key + self.look                  # eyes looking at your mouse
        self.canvas.itemconfig(self.sprite, image=self.images[key])
        self.canvas.coords(self.sprite, (OFF_X + self.shake) * S, (OFF_Y - round(self.hop)) * S)
        self.canvas.delete("fx")
        for p in self.particles:
            cx, cy = round(p["x"]), round(p["y"])
            if p["kind"] == "heart":
                self.blit(HEART, cx - 3, cy - 3)
            elif p["kind"] == "note":
                self.blit(NOTE, cx - 2, cy - 2)
            elif p["kind"] == "steam":
                for dx, dy in ((0, 0), (1, 0), (0, -1), (1, -1)) if p["life"] > 8 else ((0, 0),):
                    self.pix(cx + dx, cy + dy, STEAM)
            elif p["kind"] == "confetti":
                self.pix(cx, cy, p["color"])
                if p["wide"]:
                    self.pix(cx + 1, cy, p["color"])
            else:
                dots = [(cx, cy, "#ffffff")]
                if p["life"] > 6:
                    c = p["color"]
                    dots += [(cx + 1, cy, c), (cx - 1, cy, c), (cx, cy + 1, c), (cx, cy - 1, c)]
                for dx, dy, c in dots:
                    self.pix(dx, dy, c)
        if self.mode == "startled":
            self.blit(EXCLAIM, OFF_X + 24, OFF_Y - 5 - round(self.hop))
        if self.tucked and self.frame in ("sleep1", "sleep2"):
            self.blit(BLANKET, OFF_X + 4, OFF_Y + 27)
        if self.bday_cache and self.frame in BOW_CENTER:
            c = BOW_CENTER[self.frame]
            if self.facing_left:
                c = SPRITE_W - 1 - c
            self.blit(HAT, OFF_X + self.shake + c - 3, OFF_Y - round(self.hop))
        if self.mode == "gift" and self.gift:
            art = self.gift[1]
            self.blit(art, OFF_X + 16 - len(art[0]) // 2, OFF_Y + 22 - round(self.hop))
        if self.mode in ("angry", "claude_mad"):
            self.blit(ANGER_MARK, OFF_X + 23, OFF_Y + 4 - round(self.hop))
        if self.mode in ("cowork", "claude_mad"):
            self.blit(LAPTOP, OFF_X + 8, OFF_Y + 24 - round(self.hop))
        if self.mode == "busy":
            for p in self.props:
                if p[0] == "art":
                    self.blit(p[1], p[2], p[3])
                else:
                    self.pix(p[1], p[2], PARTICLE_COLORS[p[3]])
        if self.berry:
            art = self.berry["art"]
            self.blit(art, round(self.berry["x"]) - len(art[0]) // 2, round(self.berry["y"]))

    def pix(self, x, y, color):
        S = self.S
        self.canvas.create_rectangle(x * S, y * S, x * S + S, y * S + S, fill=color, outline="", tags="fx")

    def blit(self, art, x0, y0):
        for j, row in enumerate(art):
            for i, ch in enumerate(row):
                if ch != ".":
                    self.pix(x0 + i, y0 + j, PARTICLE_COLORS[ch])

    def add_spark(self, y):
        self.particles.append({"kind": "spark", "x": random.randint(3, GRID_W - 4), "y": y,
                               "life": random.randint(18, 32), "color": random.choice(SPARK_COLORS)})

    def add_heart(self):
        self.particles.append({"kind": "heart", "x": random.randint(6, GRID_W - 6),
                               "y": random.uniform(10, 22), "life": random.randint(20, 30)})

    def add_note(self):
        self.particles.append({"kind": "note", "x": random.randint(6, GRID_W - 8),
                               "y": random.uniform(12, 20), "life": random.randint(25, 35)})

    def trail_spark(self):
        x = random.randint(3, 12) if self.dir > 0 else random.randint(GRID_W - 12, GRID_W - 3)
        self.particles.append({"kind": "spark", "x": x, "y": OFF_Y + 31 + random.randint(-3, 1),
                               "life": random.randint(20, 34), "color": random.choice(SPARK_COLORS)})

    def add_confetti(self):
        self.particles.append({"kind": "confetti", "x": random.uniform(1, GRID_W - 3),
                               "y": random.uniform(0, 8), "vx": random.uniform(-0.3, 0.3),
                               "life": random.randint(40, 60), "color": random.choice(CONFETTI),
                               "wide": random.random() < 0.5})

    def update_particles(self):
        for p in self.particles:
            if p["kind"] == "confetti":
                p["y"] += 0.45
                p["x"] += p["vx"]
            elif p["kind"] == "steam":
                p["y"] -= 0.3
                p["x"] += p["vx"]
            else:
                p["y"] -= 0.35 if p["kind"] == "heart" else 0.25
            p["life"] -= 1
        self.particles = [p for p in self.particles
                          if p["life"] > 0 and 1 <= p["y"] < GRID_H - 2]

    def load_stats(self):
        try:
            with open(cfg.STATS_FILE, encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {"date": "", "today": 0, "total": 0}

    def feed(self, food="strawberry"):
        if self.mode in ("dragged", "falling", "jump"):
            return
        if self.is_angry():
            self.forgive("food")                  # food fixes everything
        self.stats["fed_date"] = datetime.date.today().isoformat()
        art, line, after = FOODS[food]
        self.berry = {"x": GRID_W / 2, "y": 0.0, "vy": 0.3, "art": art, "line": line, "after": after}
        self.facing_left = False
        self.mode = "feeding"
        self.bond("feeds", 2)

    def on_down(self, e):
        self.down, self.dragging = True, False
        self.drag_trail = [(time.monotonic(), e.x_root, e.y_root)]
        self.start = (e.x_root, e.y_root)
        self.win_start = (self.x, self.y)

    def on_drag(self, e):
        if not self.down:
            return
        dx, dy = e.x_root - self.start[0], e.y_root - self.start[1]
        now = time.monotonic()
        self.drag_trail = [s for s in self.drag_trail if now - s[0] < 0.15] + [(now, e.x_root, e.y_root)]
        if not self.dragging:
            if abs(dx) + abs(dy) < 4:
                return
            self.dragging = True
            self.mode = "dragged"
            self.platform = None
            self.plat_rect = None
            self.jump = None
            self.berry = None
            self.hop = 0
        self.x, self.y = self.win_start[0] + dx, self.win_start[1] + dy
        self.place()

    def on_up(self, e):
        self.user_action = True                   # a click can wake it from a nap you started
        try:
            self.handle_up(e)
        finally:
            self.user_action = False
        self.down = self.dragging = False

    def handle_up(self, e):
        if self.dragging:
            vx, vy = self.throw_velocity(e)
            self.fall(vx=vx, vy=vy)
            if math.hypot(vx, vy) > THROW_SPEED * self.S / 3:      # a real throw: playtime!
                self.thrown = True
                self.bond("throws")
                if random.random() < 0.5:
                    self.say("thrown", force=True)
        elif self.mode == "chase":
            for _ in range(3):                 # clicking a chasing penguin just makes hearts
                self.add_heart()
        elif self.mode in ("feeding", "jump", "falling"):
            pass                                  # busy: let it finish
        elif self.is_angry():
            self.angry_click()
        elif self.mode == "dizzy":
            self.poke_dizzy()                     # still poking a dizzy penguin...
        else:
            now = time.time()
            self.clicks = [t for t in self.clicks if now - t < 2.0] + [now]
            if len(self.clicks) >= 5:
                self.clicks = []
                self.set_mode("dizzy")
                self.say("dizzy", force=True)
            else:
                self.set_mode("happy")

    def throw_velocity(self, e):
        """How fast the mouse was moving when you let go, in pixels per tick (0 if you'd stopped)."""
        now = time.monotonic()
        recent = [s for s in self.drag_trail + [(now, e.x_root, e.y_root)] if now - s[0] <= 0.1]
        if len(recent) < 2:
            return 0.0, 0.0
        dt = max(recent[-1][0] - recent[0][0], 1 / 60)
        vx = (recent[-1][1] - recent[0][1]) / dt * TICK
        vy = (recent[-1][2] - recent[0][2]) / dt * TICK
        top = MAX_SPEED * self.S / 3
        speed = math.hypot(vx, vy)
        if speed > top:
            vx, vy = vx * top / speed, vy * top / speed
        return vx, vy

    def on_menu(self, e):
        try:
            self.refresh_menu()
        except Exception:
            traceback.print_exc()
        try:
            self.menu.tk_popup(e.x_root, e.y_root)
        finally:
            self.menu.grab_release()

    def run(self):
        self.root.mainloop()
