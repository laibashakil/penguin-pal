"""Corner mode: when you ask, Pingu stays in a corner of the screen and keeps itself busy.

It waddles to the left or right corner and picks little things to do there: ice fishing,
building an igloo, knitting, reading, juggling snowballs or sipping cocoa. It doesn't walk
around, climb windows or come looking for you. Petting, feeding and throwing still work, and
afterwards it waddles back. Only you turn it on or off (right-click > Stay in a corner).
"""
import math
import random
import tkinter as tk

from . import config as cfg
from .art import BOOK, EXCLAIM, FISH, GRID_W, ICE_HOLE, IGLOO, MUG, SNOWBALL

ACTIVITIES = ("fish", "igloo", "knit", "read", "juggle", "cocoa")
GROUND = 40                     # art row its feet stand on


class CornerMixin:
    def init_corner(self):
        self.corner = None          # None (roams freely), "left" or "right"
        self.corner_var = tk.StringVar(master=self.root, value="")
        self.activity = None
        self.act_t = 0
        self.act_len = 1
        self.act_mark = 0.5         # when the big moment happens (a catch, a gasp, a drop)
        self.act_drop = False
        self.act_said = False
        self.props = []             # what to draw this tick: ("art", rows, x, y) / ("pix", x, y, color)

    # ---- where ----
    def corner_x(self):
        if self.corner == "left":
            return self.area[0] - self.w * 0.1
        return self.area[2] - self.w * 0.9

    def at_corner(self):
        return not self.platform and abs(self.x - self.corner_x()) < 2

    def set_corner(self, side):
        """Menu: "left", "right" or None (roam freely again)."""
        side = side or None
        was, self.corner = self.corner, side
        self.corner_var.set(side or "")
        if side == was:
            return
        if side:
            self.say("corner_on", force=True)
            if self.mode in ("idle", "walk", "seek", "busy", "homing", "groove", "cowork", "sleep",
                             "wave", "happy", "sad", "celebrate"):
                self.go_to_corner()
        else:
            self.say("corner_off", force=True)
            if self.mode in ("busy", "homing"):
                self.set_mode("idle")

    def go_to_corner(self):
        if self.platform:                          # hop down off the window, towards the corner
            sp = self.S / 3
            self.fall("jumpoff", vy=-5 * sp, vx=(1 if self.corner_x() > self.x else -1) * 3 * sp)
        elif self.at_corner():
            self.start_busy()
        else:
            self.set_mode("homing")

    def corner_next(self):
        """What to do next while staying in the corner (instead of walking around)."""
        if not self.at_corner():
            self.go_to_corner()
        elif self.gift_ready() and random.random() < 0.03 and self.give_gift():
            pass
        else:
            r = random.randint(0, 99)
            if r < (20 if self.time_kind() == "night" else 8):
                self.set_mode("sleep")
            elif r < 22:
                self.set_mode("idle")              # a little breather
            else:
                self.start_busy()

    # ---- getting there ----
    def _mode_homing(self):
        sp = self.S / 3
        if self.platform:
            self.go_to_corner()
            return
        target = self.corner_x()
        step = cfg.WALK_SPEED * 3 * sp              # hurries over
        self.hop = 0
        if abs(target - self.x) <= step:
            self.x = target
            self.start_busy()
            return
        self.dir = 1 if target > self.x else -1
        self.facing_left = self.dir < 0
        self.frame = "walk1" if (self.tick // 8) % 2 == 0 else "walk2"
        self.x += step * self.dir
        if self.tick % 9 == 0:
            self.trail_spark()

    # ---- keeping busy ----
    def start_busy(self, activity=None, ticks=None):
        if self.cc_sessions:
            self.set_mode("idle")                  # Claude is working: it types along instead
            return
        self.set_mode("busy")
        if self.mode != "busy":                    # (too cross to play)
            return
        self.activity = activity or random.choice([a for a in ACTIVITIES if a != self.activity])
        self.act_t = 0
        self.act_len = self.mode_ticks = ticks or random.randint(360, 720)
        self.act_mark = random.uniform(0.45, 0.7)
        self.act_drop = random.random() < 0.5
        self.act_said = False
        self.hop = 0
        if self.corner:
            self.facing_left = self.corner == "right"    # face the middle of the screen
        self.props = []

    def _mode_busy(self):
        self.act_t += 1
        self.hop = 0
        self.props = []
        getattr(self, "_busy_" + self.activity)(self.act_t, self.act_len)
        self.mode_ticks -= 1
        if self.mode_ticks <= 0:
            self.hop = 0
            self.props = []
            if self.corner:
                self.corner_next()
            else:
                self.set_mode("idle")

    def say_once(self, kind, chance=0.6):
        if not self.act_said:
            self.act_said = True
            if random.random() < chance:
                self.say(kind)

    # props are drawn on the side it faces: positions are written facing right and mirrored
    def prop(self, art, x, y):
        if self.facing_left:
            art = [row[::-1] for row in art]
            x = GRID_W - x - len(art[0])
        self.props.append(("art", art, x, y))

    def prop_pix(self, x, y, color):
        if self.facing_left:
            x = GRID_W - 1 - x
        self.props.append(("pix", x, y, color))

    def prop_line(self, x0, y0, x1, y1, color):
        n = max(abs(x1 - x0), abs(y1 - y0))
        for i in range(n + 1):
            self.prop_pix(round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n), color)

    def resting_frame(self, t, every=90):
        return "blink" if t % every < 6 else "idle"

    def _busy_fish(self, t, T):
        """Ice fishing: a bite, a catch, a happy snack."""
        catch = int(T * self.act_mark)
        self.prop(ICE_HOLE, 32, GROUND - 1)
        if catch <= t < catch + 30:                # caught one! holds it up
            self.frame = "happy"
            self.hop = math.sin((t - catch) / 30 * math.pi) * 4
            self.prop(FISH, 14, 27 - round(self.hop))
            if t % 4 == 0:
                self.add_spark(random.uniform(16, 30))
            self.say_once("busy_fish")
            return
        if catch + 30 <= t < catch + 60:           # nom nom
            self.frame = "eat"
            if t == catch + 50:
                self.add_heart()
            return
        self.frame = self.resting_frame(t)
        bite = catch - 25 <= t < catch
        bob = 1 if bite and t % 4 < 2 else 0
        self.prop_line(31, 30, 36, 23, "d")        # rod
        self.prop_line(36, 24, 36, GROUND - 3 + bob, "M")    # line
        self.prop_pix(36, GROUND - 2 + bob, "r")   # float
        if bite:
            self.shake = 1 if t % 4 < 2 else 0

    def _busy_igloo(self, t, T):
        """Builds an igloo next to itself, one row of snow blocks at a time."""
        build = int(T * 0.7)
        rows = len(IGLOO)
        built = min(rows, t * rows // build + 1)
        self.prop(IGLOO[rows - built:], 32, GROUND - built + 1)
        if t < build:
            placing = t % (build // rows) < 8
            self.frame = "happy" if placing else self.resting_frame(t)
            if placing and t % 4 == 0:
                self.add_spark(random.uniform(30, 38))
        else:                                      # done: admires it
            self.frame = "happy"
            self.hop = abs(math.sin((t - build) / 10)) * 3
            if t % 8 == 0:
                self.add_spark(random.uniform(26, 36))
            self.say_once("busy_igloo")

    def _busy_knit(self, t, T):
        """Knits a scarf that slowly gets longer."""
        self.frame = "blink" if (t // 40) % 3 == 0 else "idle"
        k = (t // 6) % 2
        self.prop_line(15 + k, 26, 19 + k, 30, "d")
        self.prop_line(25 - k, 26, 21 - k, 30, "d")
        length = 1 + min(9, t * 10 // T)
        for j in range(length):
            for x in (19, 20, 21):
                self.prop_pix(x, 31 + j, "k" if (j // 2) % 2 else "Y")
        if t > T // 2:
            self.say_once("busy_knit", 0.4)

    def _busy_read(self, t, T):
        """Reads a little book, flips pages, gasps at the plot twist."""
        gasp = int(T * self.act_mark)
        self.prop(BOOK, 15, 26)
        if gasp <= t < gasp + 30:
            self.frame = "talk"
            self.prop(EXCLAIM, 28, 1)
            self.say_once("busy_read")
            return
        self.frame = "blink" if (t // 50) % 4 == 0 else "idle"
        flip = t % 80
        if flip < 8:                               # a page turning over
            for y in range(26 - flip // 2, 31):
                self.prop_pix(20 + (1 if flip < 4 else -1), y, "w")

    def _busy_juggle(self, t, T):
        """Juggles three snowballs. Sometimes one lands on its head."""
        drop = int(T * self.act_mark)
        if self.act_drop and drop <= t < drop + 15:          # one's coming down...
            self.frame = "idle"
            self.prop(SNOWBALL, 19, 2 + (t - drop) * 8 // 15)
            return
        if self.act_drop and drop + 15 <= t < drop + 55:     # *bonk*
            self.frame = "dizzy"
            self.say_once("busy_juggle")
            return
        self.frame = "happy" if (t // 8) % 2 else "idle"
        for k in range(3):
            a = t * 0.18 + k * 2 * math.pi / 3
            self.prop(SNOWBALL, round(19 + 9 * math.cos(a)), round(6 + 4 * math.sin(a)))

    def _busy_cocoa(self, t, T):
        """Sips hot cocoa: sip, ahh, steam."""
        c = t % 100
        if 60 <= c < 85:
            self.frame = "eat"
            self.prop(MUG, 16, 23)
            if c == 70 and t > T // 2:
                self.say_once("busy_cocoa", 0.5)
            return
        self.frame = "blink" if c >= 85 else "idle"
        self.prop(MUG, 16, 28)
        for i in range(3):                         # steam
            self.prop_pix(18 + ((t // 6 + i) % 2), 25 - i * 2, "w")
