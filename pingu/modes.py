"""One method per mode (idle, walk, sleep, ...). Penguin.think() calls the one for the current mode."""

import math
import random

from . import config as cfg
from .art import FEET_GAP, OFF_Y
from .winapi import window_rect


class ModesMixin:
    def _mode_idle(self):
        talking = self.is_talking()
        self.hop = 0
        if self.blink > 0:
            self.blink -= 1
        elif random.randint(0, 89) == 0:
            self.blink = 5
        base = "sad" if self.lonely_cache else "idle"
        if talking:
            self.frame = "talk" if (self.tick // 5) % 2 else base
        else:
            self.frame = "blink" if self.blink > 0 else base
        if self.loved_cache and self.tick % 120 == 0:
            self.add_heart()
        self.mode_ticks -= 1
        if self.mode_ticks <= 0:
            self.choose_next()

    def _mode_walk(self):
        sp = self.S / 3
        self.hop = abs(math.sin(self.tick / 4.0)) * 2 if self.loved_cache else 0   # loved = bouncy
        self.frame = "walk1" if (self.tick // 8) % 2 == 0 else "walk2"
        self.facing_left = self.dir < 0
        self.x += cfg.WALK_SPEED * self.dir * sp
        if self.platform:
            l, r = self.plat_rect[0], self.plat_rect[2]
            cx = self.center_x()
            if (self.dir < 0 and cx < l + 8) or (self.dir > 0 and cx > r - 8):
                if random.random() < 0.4:
                    self.fall("jumpoff", vy=-5 * sp)
                else:
                    self.dir = -self.dir
        else:
            min_x = self.area[0] - self.w * 0.1
            max_x = self.area[2] - self.w * 0.9
            if self.x < min_x:
                self.x, self.dir = min_x, 1
            if self.x > max_x:
                self.x, self.dir = max_x, -1
        if self.tick % (5 if self.loved_cache else 9) == 0:
            self.trail_spark()
        self.mode_ticks -= 1
        if self.mode_ticks <= 0 and self.mode == "walk":
            self.set_mode("idle")

    def _mode_sleep(self):
        self.hop = 0
        self.frame = "sleep1" if (self.tick // 30) % 2 == 0 else "sleep2"
        if not self.away and not self.deep_nap:         # a nap you started lasts until you wake it
            self.mode_ticks -= 1
            if self.mode_ticks <= 0:
                self.set_mode("idle")

    def _mode_happy(self):
        self.frame = "happy"
        self.hop = math.sin((24 - self.mode_ticks) / 24 * math.pi) * 5
        self.mode_ticks -= 1
        if self.mode_ticks <= 0:
            self.hop = 0
            self.set_mode("idle")

    def _mode_wave(self):
        self.hop = 0
        self.frame = "wave1" if (self.tick // 8) % 2 == 0 else "wave2"
        self.mode_ticks -= 1
        if self.mode_ticks <= 0:
            self.set_mode("idle")

    def _mode_pet(self):
        self.frame = "happy"
        self.hop = abs(math.sin(self.tick / 4)) * 1.5
        if self.tick % 5 == 0:
            self.add_heart()
        self.mode_ticks -= 1
        if self.mode_ticks <= 0:
            self.hop = 0
            self.set_mode("idle")

    def _mode_dizzy(self):
        self.hop = 0
        self.frame = "dizzy"
        self.facing_left = (self.tick // 10) % 2 == 0
        self.mode_ticks -= 1
        if self.mode_ticks <= 0:
            self.set_mode("idle")

    def _mode_eat(self):
        self.hop = 0
        self.frame = "eat" if (self.tick // 6) % 2 else "happy"
        self.mode_ticks -= 1
        if self.mode_ticks <= 0:
            self.set_mode(getattr(self, "after_eat", "happy"))

    def _mode_feeding(self):
        self.hop = 0
        self.frame = "talk"
        self.berry["y"] += self.berry["vy"]
        self.berry["vy"] += 0.06
        if self.berry["y"] >= OFF_Y + 15:
            line = self.berry["line"]
            self.after_eat = self.berry["after"]
            self.berry = None
            self.set_mode("eat")
            self.say(line, force=True)
            for _ in range(4):
                self.add_heart()

    def _mode_cowork(self):
        self.hop = 0
        self.frame = "type1" if (self.tick // 4) % 2 == 0 else "type2"
        if self.tick % 20 == 0 and random.random() < 0.5:
            self.add_spark(random.uniform(18, 30))
        if not self.cc_sessions:
            self.set_mode("idle")

    def _mode_celebrate(self):
        self.frame = "happy"
        phase = (60 - self.mode_ticks) % 20
        self.hop = math.sin(phase / 20 * math.pi) * 6
        for _ in range(2):
            self.add_confetti()
        self.mode_ticks -= 1
        if self.mode_ticks <= 0:
            self.hop = 0
            self.set_mode("idle")

    def _mode_sad(self):
        self.hop = 0
        self.frame = "sad"
        self.mode_ticks -= 1
        if self.mode_ticks <= 0:
            self.set_mode("idle")

    def _mode_alert(self):
        self.frame = "wave1" if (self.tick // 6) % 2 else "happy"
        self.hop = abs(math.sin(self.tick / 5)) * 4
        self.mode_ticks -= 1
        if self.mode_ticks <= 0:
            self.hop = 0
            self.set_mode("idle")

    def _mode_stretch(self):
        # good morning: stretches up tall, then a big yawn
        t = 100 - self.mode_ticks
        if t < 50:
            self.frame = "happy"
            self.hop = min(3.0, t / 12)
            if t == 40:
                for _ in range(6):
                    self.add_spark(random.uniform(4, 20))
        else:
            self.frame = "yawn"
            self.hop = max(0.0, 3 - (t - 50) / 10)
        self.mode_ticks -= 1
        if self.mode_ticks <= 0:
            self.hop = 0
            self.set_mode("wave")

    def _mode_seek(self):
        sp = self.S / 3
        # lonely (or bored): waddles over to wherever your mouse is
        self.hop = 0
        dx = self.ptr[0] - self.center_x()
        arrived = abs(dx) < self.w * 0.4
        stuck = False
        if not arrived:
            self.dir = 1 if dx > 0 else -1
            self.facing_left = self.dir < 0
            self.frame = "walk1" if (self.tick // 10) % 2 == 0 else "walk2"
            move = cfg.WALK_SPEED * 0.8 * self.dir * sp
            self.x += move
            if self.platform:
                cx = self.center_x()
                if cx < self.plat_rect[0] + 8 or cx > self.plat_rect[2] - 8:
                    self.x -= move
                    stuck = True
            else:
                min_x = self.area[0] - self.w * 0.1
                max_x = self.area[2] - self.w * 0.9
                if self.x < min_x or self.x > max_x:
                    self.x = min(max(self.x, min_x), max_x)
                    stuck = True
        self.mode_ticks -= 1
        if arrived or stuck or self.mode_ticks <= 0:
            line = self.seek_line
            self.set_mode("idle")
            self.mode_ticks = 150
            if arrived or stuck:
                self.say(line, force=True, ticks=200)

    def _mode_gift(self):
        # holds up a little present for you
        self.frame = "happy"
        t = 120 - self.mode_ticks
        self.hop = math.sin(t / 20 * math.pi) * 4 if t < 20 else 0
        if self.tick % 10 == 0:
            self.add_spark(random.uniform(16, 30))
        self.mode_ticks -= 1
        if self.mode_ticks <= 0:
            self.gift = None
            for _ in range(3):
                self.add_heart()
            self.set_mode("idle")

    def _mode_groove(self):
        # you're typing fast: sways and bops along
        beat = (self.tick // 8) % 4
        self.frame = "happy" if beat % 2 else "idle"
        self.shake = (-1, 0, 1, 0)[beat]
        self.hop = abs(math.sin(self.tick * math.pi / 16)) * 2
        if self.tick % 24 == 0:
            self.add_note()
        if self.type_frac < 0.08 or self.cc_sessions:
            self.hop = 0
            self.set_mode("idle")

    def _mode_giggle(self):
        m = self.mode
        # tickled: wobbles side to side, flaps, eyes squeezed shut from laughing
        hard = m == "laugh"
        self.frame = "happy" if (self.tick // (3 if hard else 5)) % 2 == 0 else "blink"
        self.shake = (1 if (self.tick // 2) % 2 else -1) * (2 if hard else 1)
        self.hop = abs(math.sin(self.tick / (2.5 if hard else 4.0))) * (3 if hard else 2)
        if self.tick % (3 if hard else 6) == 0:
            self.add_spark(random.uniform(8, 30))
        self.mode_ticks -= 1
        if self.mode_ticks <= 0:
            self.hop = 0
            self.set_mode("idle")

    _mode_laugh = _mode_giggle

    def _mode_startled(self):
        # woken up: pops up with a little "!"
        self.frame = "idle"
        self.hop = math.sin((18 - self.mode_ticks) / 18 * math.pi) * 7
        self.mode_ticks -= 1
        if self.mode_ticks <= 0:
            self.hop = 0
            self.set_mode(getattr(self, "after_startle", "wave"))

    def _mode_cuddle(self):
        # your mouse is resting on it: eyes closed, slow hearts, whispering love notes
        self.hop = 0
        self.frame = "blink"
        self.cuddle_t += 1
        if self.tick % 18 == 0:
            self.add_heart()
        if self.cuddle_t % (30 * 10) == 0 and self.cuddle_t < 30 * 40:
            # a new little love note / affirmation every 10 seconds you stay
            self.say(random.choice(("cuddle_long", "affirm", "love_note")), force=True, ticks=200)
        if self.cuddle_t % (30 * 15) == 0:
            self.bond(None, 1)
        if self.cuddle_t >= 30 * 40:
            self.set_mode("sleep")
            self.say("cuddle_sleep", force=True)

    def _mode_chase(self):
        S = self.S
        sp = self.S / 3
        # the only time Pingu floats: it flies after your mouse anywhere on screen
        left, top, right, bottom = self.area
        low = bottom - self.h + FEET_GAP * S            # y when standing on the taskbar
        # where the mouse is, kept inside the area Pingu can actually reach
        tx = min(max(self.root.winfo_pointerx(), left + self.w * 0.4), right - self.w * 0.4)
        ty = min(max(self.root.winfo_pointery(), top + self.h / 2), low + self.h / 2)
        dx = tx - self.center_x()
        dy = ty - (self.y + self.h / 2)
        if not self.chase_armed:
            # wait on the ground until you move the mouse away, then take off
            self.hop = 0
            self.y = self.floor()
            self.frame = "talk" if (self.tick // 5) % 2 else "idle"
            if abs(dx) > self.w or abs(dy) > self.h:
                self.chase_armed = True
                self.platform = None
                self.plat_rect = None
                self.cv = [0.0, -2.0 * sp]              # a little hop to lift off
                self.last_ptr = None
                self.mouse_speed = 0.0
                self.mode_ticks = 300                   # ~10 seconds to catch you
                for _ in range(6):
                    self.add_spark(random.uniform(20, 38))
        elif abs(dx) < self.w * 0.35 and abs(dy) < self.h * 0.4:
            self.hop = 0
            self.fall()                                 # caught it! drop back down
            self.say("chase_win", force=True)
            for _ in range(4):
                self.add_heart()
        else:
            # how fast is the mouse moving? (smoothed so one twitch doesn't matter)
            px, py = self.root.winfo_pointerx(), self.root.winfo_pointery()
            if self.last_ptr:
                moved = math.hypot(px - self.last_ptr[0], py - self.last_ptr[1])
                self.mouse_speed += (moved - self.mouse_speed) * 0.15
            self.last_ptr = (px, py)
            # faster mouse = faster Pingu. It goes a bit slower than the mouse,
            # so you can still escape if you keep moving, but it catches you when you stop.
            speed = min(max(4.0 * sp, self.mouse_speed * 0.85), 25.0 * sp) * cfg.WALK_SPEED
            steer = 0.08 + min(0.17, self.mouse_speed / 200.0)    # turns sharper when it's fast
            dist = max(1.0, math.hypot(dx, dy))
            # steer smoothly toward the mouse so it swoops instead of jerking
            self.cv[0] += (dx / dist * speed - self.cv[0]) * steer
            self.cv[1] += (dy / dist * speed - self.cv[1]) * steer
            self.x = min(max(self.x + self.cv[0], left - self.w * 0.1), right - self.w * 0.9)
            self.y = min(max(self.y + self.cv[1], top), low)
            if abs(self.cv[0]) > 0.2 * sp:
                self.dir = 1 if self.cv[0] > 0 else -1
                self.facing_left = self.dir < 0
            # flaps and sparkles faster the faster it flies
            pace = math.hypot(self.cv[0], self.cv[1]) / sp
            flap = max(2, int(10 - pace / 2))
            self.frame = "happy" if (self.tick // flap) % 2 == 0 else "wave2"   # arms out, flapping
            self.hop = math.sin(self.tick / max(2.0, 5.0 - pace / 4)) * 1.5
            if self.tick % (1 if pace > 10 else 2 if pace > 5 else 3) == 0:
                self.trail_spark()
            self.mode_ticks -= 1
            if self.mode_ticks <= 0:
                self.hop = 0
                self.fall()                             # too slow: float back down
                self.say("chase_lose", force=True)

    def _mode_dragged(self):
        self.frame = "dangle"
        if self.tick % 6 == 0:
            self.add_spark(random.uniform(8, 36))

    def _mode_falling(self):
        """Thrown or dropped: gravity, air drag, bouncing off the screen edges and hard landings."""
        S = self.S
        sp = self.S / 3
        self.frame = "dangle"
        prev = self.feet_y()
        self.vy = min(self.vy + 0.9 * sp, 40 * sp)            # gravity, up to a top speed
        self.vx *= 0.99                                        # air drag
        self.x += self.vx
        self.y += self.vy
        if abs(self.vx) > 1:
            self.facing_left = self.vx < 0

        left, right = self.area[0] - self.w * 0.1, self.area[2] - self.w * 0.9
        if not left <= self.x <= right:                        # hit the side of the screen
            self.x = min(max(self.x, left), right)
            if abs(self.vx) > 15 * sp and random.random() < 0.5:
                self.say("bonk", force=True)
            self.vx = -self.vx * 0.5
        top = self.area[1] - OFF_Y * S
        if self.y < top:                                       # hit the top of the screen
            self.y = top
            self.vy = -self.vy * 0.5

        if self.vy <= 0:
            return
        land = self.try_land(prev, self.feet_y())
        if land:
            surface = land[1][1]
        elif self.y >= self.area[3] - self.h + FEET_GAP * S:
            surface = self.area[3]
        else:
            return
        self.y = surface - self.h + FEET_GAP * S
        if self.vy > 8 * sp:                                   # landed hard: bounce
            self.vy = -self.vy * 0.4
            self.vx *= 0.7
            return
        if land:
            self.platform, self.plat_rect = land
        self.vx = self.vy = 0
        self.set_mode("happy")
        if self.thrown and random.random() < 0.6:
            self.say("dropped", force=True)              # "again! again!"
        self.thrown = False

    def _mode_jump(self):
        j = self.jump
        j["t"] += 1
        t = j["t"] / j["T"]
        self.frame = "happy"
        self.x = j["x0"] + (j["x1"] - j["x0"]) * t
        self.y = j["y0"] + (j["y1"] - j["y0"]) * t - 4 * j["peak"] * t * (1 - t)
        if self.tick % 3 == 0:
            self.add_spark(random.uniform(20, 38))
        if t >= 1:
            rect = window_rect(j["hwnd"])
            self.jump = None
            if rect and abs(rect[1] - self.feet_y()) < 40:
                self.platform, self.plat_rect = j["hwnd"], rect
                self.y = self.floor()
                self.set_mode("happy")
            else:
                self.fall()
