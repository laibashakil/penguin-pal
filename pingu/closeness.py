"""Feeling close: petting, tickling, cuddles, eyes, moods, mornings, gifts and friendship."""

import collections
import datetime
import json
import math
import random
import time
import tkinter as tk

from . import config as cfg
from .art import GIFTS, OFF_X, OFF_Y
from .winapi import input_stamp


# friendship: points needed for each level (pet/tickle +1, cuddle/feeding +2)
BOND_LEVELS = [(0, "new friends"), (10, "buddies"), (30, "pals"), (70, "good friends"),
               (130, "close friends"), (220, "best friends"), (350, "besties"),
               (550, "inseparable"), (800, "soulmates"), (1200, "penguin family")]


ANNIVERSARIES = (7, 30, 50, 100, 200, 365, 500, 730, 1000)


def load_notes():
    try:
        with open(cfg.NOTES_FILE, encoding="utf-8") as f:
            return [n for n in json.load(f) if n.get("text")]
    except (OSError, ValueError, AttributeError):
        return []


class ClosenessMixin:
    def init_closeness(self):
        old_bday = self.stats.pop("birthday", None)      # saved by an older version: now a setting
        if old_bday:
            if not cfg.BIRTHDAY:
                cfg.save({"birthday": old_bday})
            self.save_stats()
        self.pet_moves = []
        self.last_mx = None
        self.last_mdir = 0
        self.tickle_power = 0        # keep tickling and it laughs too hard
        self.zone_moves = 0          # wiggles on the other end (head vs tummy) mid-rub
        self.last_stir = 0.0         # last sleep-mumble when you hover over it napping
        self.wakes = []              # times you woke it up (too often = grumpy)
        self.hover_ptr = None        # where the mouse was last time we checked (for cuddles)
        self.still_ticks = 0         # how long the mouse has rested on it
        self.cuddle_t = 0
        self.look = (0, 0)           # where its eyes point (-1/0/1, -1/0/1)
        self.look_ptr = None
        self.look_moved = 0.0
        self.tucked = False          # blanket on (night naps)
        self.last_goodnight = 0.0
        self.lonely_secs = 0.0       # active time since the last pet/tickle/cuddle/snack
        self.lonely_cache = self.loved_cache = self.bday_cache = False
        self.next_seek = 0.0
        self.seek_line = "lonely"
        self.gift = None
        self.last_stamp = self.type_ptr = None
        self.type_hist = collections.deque(maxlen=300)   # last 10 s: input without mouse movement?
        self.type_sum = 0
        self.type_frac = 0.0
        self.type_streak = 0
        self.no_type_secs = 0.0
        self.last_groove_say = 0.0
        self.notes = load_notes()
        self.next_note = time.time() + 10 * 60
        self.notes_win = None
        self.settings_win = None

    def on_hover(self, e):
        """Mouse moving over Pingu, no clicks needed.
        Wiggle over the head = pet, wiggle over the tummy = tickle.
        Napping: just passing over makes it mumble, a wiggle wakes it up.
        Angry: slow strokes on the head make up, anything else gets a hmph."""
        last, self.last_mx = self.last_mx, e.x
        if self.down or self.mode in ("dragged", "falling", "jump", "feeding", "dizzy",
                                      "startled", "chase", "gift", "stretch", "claude_mad"):
            return
        angry = self.is_angry()
        if (not angry and self.mode in ("idle", "walk", "busy") and self.is_night()
                and time.time() - self.last_goodnight > 1800):
            self.last_goodnight = time.time()      # late at night: say goodnight and tuck in
            self.last_stir = time.time() + 6       # don't mumble over the goodnight right away
            self.set_mode("sleep")
            self.say("goodnight", force=True)
            return
        if last is None or abs(e.x - last) < 2:
            return
        sign = 1 if e.x > last else -1
        if sign == self.last_mdir:
            return
        self.last_mdir = sign
        now = time.time()
        row = e.y / self.S - (OFF_Y - round(self.hop))   # which part of Pingu you're on
        if angry:
            self.angry_hover(e, row)
            return
        zone = "tummy" if row >= 20 else "head"
        m = self.mode
        if m in ("giggle", "laugh", "pet"):
            if zone != ("head" if m == "pet" else "tummy"):
                # slid over to the other end mid-rub: a few wiggles there and it switches
                self.zone_moves += 1
                if self.zone_moves >= 3:
                    self.zone_moves = 0
                    self.pet_moves = []
                    self.start_rub(zone)
                return
            self.zone_moves = 0
        if m == "laugh":                           # it already said stop...
            self.note_laugh_tickle()
            return
        self.pet_moves = [t for t in self.pet_moves if now - t < 1.2] + [now]
        wiggles = len(self.pet_moves)

        if m == "sleep":
            if wiggles >= 4:
                self.pet_moves = []
                self.wake_up()
            elif now - self.last_stir > 6:
                self.last_stir = now
                self.say("stir", force=True, ticks=70)
            return
        if m == "giggle":                          # keep tickling = it laughs harder
            self.mode_ticks = max(self.mode_ticks, 25)
            self.tickle_power += 1
            if self.tickle_power >= 25:
                self.tickle_power = 0
                self.pet_moves = []
                self.set_mode("laugh")
                self.say("tickle_max", force=True)
            return
        if m == "pet":                             # keep petting = more hearts
            self.mode_ticks = max(self.mode_ticks, 30)
            return
        if wiggles >= 5:
            self.pet_moves = []
            self.start_rub(zone)

    def start_rub(self, zone):
        """Tummy (and feet) = tickles, head = pats."""
        self.tickle_power = 0
        if zone == "tummy":
            self.set_mode("giggle")
            self.bond("tickles")
            if random.random() < 0.7:
                self.say("tickle", force=True)
        else:
            self.set_mode("pet")
            self.bond("pets")
            if random.random() < 0.5:
                self.say("pet", force=True)

    def wake_up(self):
        self.deep_nap = False
        self.user_action = True
        try:
            self.wake_from_nap()
        finally:
            self.user_action = False

    def wake_from_nap(self):
        now = time.time()
        self.wakes = [t for t in self.wakes if now - t < 600] + [now]
        self.away = False
        if len(self.wakes) >= 4 and self.get_angry("woken", sulk=True):
            self.wakes = []                        # turns its back on you and won't get up
            return
        grumpy = len(self.wakes) >= 3
        self.after_startle = "sad" if grumpy else "wave"
        self.set_mode("startled")
        self.say("woke_grumpy" if grumpy else "woke", force=True)

    def pointer_on_body(self):
        try:
            px, py = self.root.winfo_pointerxy()
        except tk.TclError:
            return None
        ax = (px - self.x) / self.S - OFF_X
        ay = (py - self.y) / self.S - (OFF_Y - round(self.hop))
        return (px, py) if 6 <= ax <= 25 and 9 <= ay <= 33 else None

    def check_cuddle(self):
        """Mouse resting still on Pingu for a moment = cuddle. Moving it off ends it."""
        pos = self.pointer_on_body()
        if pos is None:
            self.still_ticks = 0
            self.hover_ptr = None
            if self.mode == "cuddle":
                if self.cuddle_t > 90 and random.random() < 0.6:
                    self.say("cuddle_end", force=True)
                self.set_mode("idle")
            return
        self.still_ticks = self.still_ticks + 3 if pos == self.hover_ptr else 0
        self.hover_ptr = pos
        if self.mode in ("idle", "walk", "busy") and self.still_ticks >= 45 and not self.down:
            self.set_mode("cuddle")
            self.bond("cuddles", 2)
            if random.random() < 0.6:
                self.say("cuddle", force=True)

    @staticmethod
    def is_night():
        h = datetime.datetime.now().hour
        return h >= 23 or h < 5

    def update_look(self):
        """Eyes follow the mouse. Looks straight ahead if the mouse hasn't moved for a while."""
        now = time.time()
        if self.ptr != self.look_ptr:
            self.look_ptr, self.look_moved = self.ptr, now
        vx = self.ptr[0] - self.center_x()
        vy = self.ptr[1] - (self.y + (OFF_Y + 16 - round(self.hop)) * self.S)
        dist = math.hypot(vx, vy)
        if now - self.look_moved > 8 or dist < 10 * self.S:
            self.look = (0, 0)                     # mouse resting, or right on its face
            return
        nx, ny = vx / dist, vy / dist
        self.look = (1 if nx > 0.38 else -1 if nx < -0.38 else 0,
                     1 if ny > 0.55 else -1 if ny < -0.55 else 0)

    def track_typing(self):
        """Typing guess without reading keys: Windows says 'there was input' and the mouse didn't move.
        (A scroll wheel looks the same, so short scroll bursts can count too.)"""
        stamp = input_stamp()
        keyish = 1 if (stamp is not None and self.last_stamp is not None and stamp != self.last_stamp
                       and self.ptr == self.type_ptr) else 0
        self.last_stamp, self.type_ptr = stamp, self.ptr
        if len(self.type_hist) == self.type_hist.maxlen:
            self.type_sum -= self.type_hist[0]
        self.type_hist.append(keyish)
        self.type_sum += keyish
        self.type_frac = frac = self.type_sum / self.type_hist.maxlen
        if frac >= 0.18:
            self.no_type_secs = 0.0                # real typing going on: not "just scrolling"
        self.type_streak = self.type_streak + 1 if frac >= 0.22 else 0
        if self.type_streak >= 30 * 15 and self.mode in ("idle", "walk") and not self.cc_sessions:
            self.type_streak = 0
            self.set_mode("groove")
            if time.time() - self.last_groove_say > 600:
                self.last_groove_say = time.time()
                self.say("groove")

    def refresh_moods(self):
        """About once a second: lonely / loved / birthday / hangry, and the bored nudge."""
        today = datetime.date.today()
        self.check_hangry()
        b = self.stats.get("bond", {})
        self.lonely_cache = self.lonely_secs >= cfg.LONELY_AFTER_MIN * 60
        self.loved_cache = b.get("love_date") == today.isoformat() and b.get("love_today", 0) >= cfg.LOVED_AT
        bday = cfg.BIRTHDAY
        was = self.bday_cache
        self.bday_cache = bool(bday) and today.strftime("%m-%d") == bday
        if self.bday_cache and not was and self.tick > 60:     # it just became your birthday
            self.react("celebrate")
            self.say("bday_start", force=True, ticks=250)
        if self.bday_cache and self.mode == "idle" and random.random() < 0.01:
            self.set_mode("celebrate")             # birthday confetti every couple of minutes
        if (cfg.TYPING_BUDDY and self.no_type_secs >= cfg.BORED_AFTER_MIN * 60 and self.mode in ("idle", "walk")
                and not self.cc_sessions and not self.pomo.in_focus() and not self.corner):
            self.no_type_secs = 0.0
            self.seek_line = "bored"
            self.set_mode("seek")

    def morning_pending(self):
        return (5 <= datetime.datetime.now().hour < 12
                and self.stats.get("morning") != datetime.date.today().isoformat())

    def maybe_good_morning(self, idle):
        """First time you're active each morning: stretch, yawn, good morning."""
        if idle > 2 or self.in_deep_nap() or not self.morning_pending():
            return False
        if self.mode not in ("idle", "walk", "sleep", "cuddle", "wave", "seek", "busy", "homing"):
            return False
        self.stats["morning"] = datetime.date.today().isoformat()
        self.save_stats()
        self.away = False
        self.set_mode("stretch")
        self.say("good_morning", force=True, ticks=200)
        return True

    def gift_ready(self):
        b = self.stats.get("bond", {})
        return (self.bond_level(b.get("pts", 0)) >= 2
                and self.stats.get("gift_date") != datetime.date.today().isoformat()
                and self.stats.get("active", 0) > 30 * 60)

    def give_gift(self):
        lvl = self.bond_level(self.stats.get("bond", {}).get("pts", 0))
        pool = [g for g in GIFTS if lvl >= g[2]]
        if not pool:
            return False
        name, art, _, _ = random.choices(pool, weights=[g[3] for g in pool])[0]
        self.stats["gift_date"] = datetime.date.today().isoformat()
        gifts = self.stats.setdefault("gifts", {})
        gifts[name] = gifts.get(name, 0) + 1
        self.save_stats()
        self.gift = (name, art)
        self.set_mode("gift")
        self.say("gift", force=True, ticks=200, gift=name)
        return True

    def show_gifts(self):
        gifts = self.stats.get("gifts", {})
        if gifts:
            parts = ["%d %s" % (n, name if n == 1 or name.endswith("fish") else name + "s")
                     for name, n in gifts.items()]
            text = "my gifts to you: " + " · ".join(parts)
        elif self.bond_level(self.stats.get("bond", {}).get("pts", 0)) < 2:
            text = "no gifts yet... i bring gifts to my pals (friendship level 3)"
        else:
            text = "no gifts yet... maybe today?"
        self.react("happy")
        self.bubble.show(text, ticks=350)

    @staticmethod
    def bond_level(pts):
        lvl = 0
        for i, (need, _) in enumerate(BOND_LEVELS):
            if pts >= need:
                lvl = i
        return lvl

    def bond(self, what=None, pts=1):
        b = self.stats.setdefault("bond", {})
        before = self.bond_level(b.get("pts", 0))
        b["pts"] = b.get("pts", 0) + pts
        if what:
            b[what] = b.get(what, 0) + 1
        today = datetime.date.today().isoformat()
        b["last_seen"] = today
        was_lonely = self.lonely_cache
        self.lonely_secs = 0.0
        self.lonely_cache = False
        if what in ("pets", "tickles", "cuddles", "feeds"):
            if b.get("love_date") != today:
                b["love_date"], b["love_today"] = today, 0
            b["love_today"] = b.get("love_today", 0) + 1
            if b["love_today"] == cfg.LOVED_AT:
                self.loved_cache = True
                self.root.after(2500, lambda: self.say("loved", force=True))
            if was_lonely:
                self.root.after(1200, lambda: self.say("unlonely", force=True))
        self.save_stats()
        after = self.bond_level(b["pts"])
        if after > before:
            def level_up():
                self.react("celebrate")
                self.say("levelup", force=True, ticks=200, lvl=after + 1, title=BOND_LEVELS[after][1])
            self.root.after(1800, level_up)       # let the pet/tickle reaction play first

    def greet(self):
        b = self.stats.setdefault("bond", {})
        today = datetime.date.today()
        met, last = b.get("met"), b.get("last_seen")
        b["last_seen"] = today.isoformat()
        if not met:
            b["met"] = today.isoformat()
            self.save_stats()
            old_friend = self.stats.get("total") or self.stats.get("hdate")   # used Pingu before this update
            self.say("start" if old_friend else "met", force=True)
            return
        self.save_stats()
        try:
            together = (today - datetime.date.fromisoformat(met)).days + 1
            gap = (today - datetime.date.fromisoformat(last)).days if last else 0
        except ValueError:
            together, gap = 1, 0
        if self.stats.pop("left_angry", False):
            self.save_stats()
            self.say("came_back", force=True)      # you left in a huff last time
        elif self.bday_cache:
            self.set_mode("celebrate")
            self.say("bday_start", force=True, ticks=250)
        elif gap >= 2:
            self.say("missed", force=True, n=gap)
        elif last != today.isoformat() and together in ANNIVERSARIES:
            self.set_mode("celebrate")
            self.say("anniv", force=True, ticks=200, n=together)
        elif self.morning_pending():
            pass                                   # the good-morning stretch says hi in a second
        else:
            self.say("start", force=True)

    def show_bond(self):
        b = self.stats.get("bond", {})
        pts = b.get("pts", 0)
        lvl = self.bond_level(pts)
        try:
            days = (datetime.date.today() - datetime.date.fromisoformat(b.get("met", ""))).days + 1
        except ValueError:
            days = 1
        hearts = "♥" * (lvl + 1) + "♡" * (len(BOND_LEVELS) - lvl - 1)
        nxt = ""
        if lvl + 1 < len(BOND_LEVELS):
            nxt = " · %d to go" % (BOND_LEVELS[lvl + 1][0] - pts)
        self.react("pet")
        self.bubble.show("%s %s%s · friends %d day%s · %d pets · %d tickles · %d cuddles · %d snacks"
                         % (BOND_LEVELS[lvl][1], hearts, nxt, days, "" if days == 1 else "s",
                            b.get("pets", 0), b.get("tickles", 0), b.get("cuddles", 0),
                            b.get("feeds", 0)), ticks=400)
