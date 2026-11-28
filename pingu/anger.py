"""Getting (cutely) angry.

Pingu gets angry when it's poked, thrown or woken too much, and when you ignore the things
it reminds you about. It is never mean and always forgives you: anger fades on its own after
``angry_max_min`` minutes, and a snack, a "Say sorry" or a few slow, gentle pets fix it sooner.
Turn it off with ``"can_get_angry": false`` in settings.

Two flavours:
- an outburst ("angry" mode): red face, steam, stomping, then it sulks
- sulking ("sulk" mode): turned away from you, the odd "hmph"
"""
import datetime
import random
import time

from . import config as cfg
from .prayer import clock

# ordinary moods that anger replaces (alerts, falls, drags etc. still happen)
CALM_MODES = ("idle", "walk", "happy", "wave", "cowork")
# lines that make leaving right afterwards feel rude
NICE_LINES = ("pet", "cuddle", "cuddle_long", "loved", "unlonely", "levelup", "forgive", "forgive_food",
              "sorry", "gift", "good_morning", "goodnight")
COOLDOWN = 60          # seconds after making up before it can get angry again
GENTLE_SPAN = 0.9      # 5 direction changes slower than this (seconds) = a gentle pet


class AngerMixin:
    def init_anger(self):
        self.angry_until = 0.0
        self.anger_reason = None
        self.pending_outburst = False
        self.calm_until = 0.0          # no new anger before this (just made up)
        self.makeup = 0                # gentle pets so far
        self.makeup_moves = []
        self.last_rough = 0.0
        self.angry_clicks = 0
        self.last_nice = 0.0
        # what it keeps count of
        self.dizzy_pokes = 0
        self.laugh_tickles = 0
        self.throws = []
        self.knocks = []
        self.water_ignored = 0
        self.stand_ignored = 0
        self.urgent_count = {}
        self.watch_prayer = None       # (key, end timestamp, name) of the prayer due right now
        self.cc_fail_streak = 0
        self.late_secs = 0.0
        self.late_done = None
        self.hangry_done = None

    # ---------------- state ----------------
    def is_angry(self):
        return time.time() < self.angry_until

    def get_angry(self, reason, sulk=False, **fmt):
        """Start being angry. Returns False if anger is off, or it only just forgave you."""
        now = time.time()
        if not cfg.CAN_GET_ANGRY or now < self.calm_until:
            return False
        self.angry_until = now + cfg.ANGRY_MAX_MIN * 60
        self.anger_reason = reason
        self.makeup = 0
        self.makeup_moves = []
        self.angry_clicks = 0
        self.pending_outburst = not sulk
        self.say(("sulk_" if sulk else "angry_") + reason, force=True, ticks=220, **fmt)
        if self.mode not in ("dragged", "falling", "jump", "feeding"):
            self.set_mode("sulk" if sulk else "angry")
        return True                        # (mid-air: the outburst starts when it lands)

    def forgive(self, how="time"):
        if not self.angry_until:
            return
        self.angry_until = 0.0
        self.anger_reason = None
        self.pending_outburst = False
        self.calm_until = time.time() + COOLDOWN
        self.say({"time": "calm_down", "food": "forgive_food", "sorry": "sorry"}.get(how, "forgive"),
                 force=True, ticks=200)
        if self.mode in ("angry", "sulk"):
            self.set_mode("happy")
        for _ in range(4):
            self.add_heart()
        if how != "time":
            self.bond(None, 1)

    def say_sorry(self):
        if self.is_angry():
            self.forgive("sorry")
        else:
            self.angry_until = 0.0
            self.say("sorry_none", force=True)
            self.react("happy")

    # ---------------- while angry ----------------
    def angry_click(self):
        self.angry_clicks += 1
        if self.angry_clicks >= 3:                  # still poking an angry penguin: another outburst
            self.angry_clicks = 0
            self.angry_until = time.time() + cfg.ANGRY_MAX_MIN * 60
            self.pending_outburst = True
            self.set_mode("angry")
            self.say("angry_poke", force=True)
        else:
            self.say("hmph", force=True, ticks=60)

    def angry_hover(self, e, row):
        """Mouse wiggling over an angry penguin. Slow strokes on the head make up; anything else, hmph."""
        now = time.time()
        if row >= 20:                               # tickling an angry penguin? no.
            if now - self.last_rough > 3:
                self.last_rough = now
                self.say("angry_not_now", force=True, ticks=70)
            return
        self.makeup_moves = [t for t in self.makeup_moves if now - t < 3.0] + [now]
        if len(self.makeup_moves) < 5:
            return
        span = self.makeup_moves[-1] - self.makeup_moves[0]
        self.makeup_moves = []
        if span < GENTLE_SPAN:
            if now - self.last_rough > 3:
                self.last_rough = now
                self.say("too_rough", force=True, ticks=70)
            return
        self.makeup += 1
        if self.makeup >= 3:
            self.forgive("pets")
        else:
            self.say("softening", force=True, ticks=80)

    def _mode_angry(self):
        # the outburst: red face, steam, stomping
        self.frame = "angry"
        self.facing_left = False
        stomp = (self.tick // 6) % 2
        self.hop = 1.5 if stomp else 0
        self.shake = 1 if stomp else -1
        if self.tick % 6 == 0:
            self.add_steam()
        self.mode_ticks -= 1
        if self.mode_ticks <= 0:
            self.hop = 0
            self.pending_outburst = False
            self.set_mode("sulk")

    def _mode_sulk(self):
        # turned away from you, the odd hmph and puff of steam
        self.hop = 0
        self.frame = "back"
        if self.tick % 90 == 0 and random.random() < 0.5:
            self.add_steam()
        if not self.bubble.visible and random.random() < 1 / 600:
            self.say("sulk", ticks=90)
        if not self.is_angry():
            self.forgive("time")

    def _mode_claude_mad(self):
        # not angry at you: shaking its fist at its little laptop
        self.frame = "angry"
        self.shake = (1 if (self.tick // 3) % 2 else -1)
        self.hop = 0
        if self.tick % 8 == 0:
            self.add_steam()
        self.mode_ticks -= 1
        if self.mode_ticks <= 0:
            self.set_mode("idle")

    def add_steam(self):
        side = random.choice((-1, 1))
        self.particles.append({"kind": "steam", "x": 20 + side * random.randint(8, 11),
                               "y": random.uniform(13, 17), "vx": side * random.uniform(0.1, 0.3),
                               "life": random.randint(14, 22)})

    # ---------------- things that make it angry ----------------
    def poke_dizzy(self):
        """Clicked while it's already dizzy."""
        self.dizzy_pokes += 1
        if self.dizzy_pokes >= 3:
            self.dizzy_pokes = 0
            return self.get_angry("poke")
        return False

    def note_laugh_tickle(self):
        """Tickled while it's already laughing too hard to breathe (after a moment to read "stop!")."""
        if self.mode_ticks > 50:
            return False
        self.laugh_tickles += 1
        if self.laugh_tickles >= 25:
            self.laugh_tickles = 0
            return self.get_angry("tickle")
        return False

    def note_throw(self):
        now = time.time()
        self.throws = [t for t in self.throws if now - t < 60] + [now]
        if len(self.throws) >= 4:
            self.throws = []
            return self.get_angry("thrown")
        return False

    def note_knock(self):
        now = time.time()
        self.knocks = [t for t in self.knocks if now - t < 60] + [now]
        if len(self.knocks) >= 3:
            self.knocks = []
            return self.get_angry("knocked")
        return False

    def note_reminder_ignored(self, kind):
        """kind: "water" or "stand". Called each time that reminder goes off."""
        attr = kind + "_ignored"
        setattr(self, attr, getattr(self, attr) + 1)
        if getattr(self, attr) >= 3:
            setattr(self, attr, 0)
            return self.get_angry(kind)
        return False

    def note_urgent_prayer(self, key, name, left):
        """The "almost over" alert went off again. The 3rd one in a row comes with a stomp."""
        self.urgent_count[key] = self.urgent_count.get(key, 0) + 1
        if self.urgent_count[key] == 3:
            return self.get_angry("prayer", p=name, left=left)
        return False

    def check_missed_prayer(self, now, idle, dt=0):
        """Its time ran out while you were here and you didn't mark it prayed: a quiet sulk.
        (Not if the PC was asleep or you were away when it ended.)"""
        w = self.watch_prayer
        if not w or now < w[1]:
            return
        self.watch_prayer = None
        if (w[0] not in self.prayed and idle < cfg.AWAY_SECONDS and dt < cfg.BREAK_SECONDS
                and now >= self.prayer_paused_until):
            self.get_angry("prayer_missed", sulk=True, p=w[2])

    def check_late_night(self, dt, idle):
        """Still on the computer after bedtime for 15 minutes: "GO. TO. SLEEP." (once a night)."""
        now = datetime.datetime.now()
        bedtime = cfg.BEDTIME_HOUR % 24
        late = (bedtime <= now.hour < 5) if bedtime < 5 else (now.hour >= bedtime or now.hour < 5)
        if not late or dt >= cfg.BREAK_SECONDS:        # daytime, or the PC was asleep: start over
            self.late_secs = 0.0
            return
        if idle > 60:
            return
        self.late_secs += dt
        night = (now - datetime.timedelta(hours=5)).date()
        if self.late_secs >= 15 * 60 and self.late_done != night:
            self.late_done = night
            self.get_angry("late", time=clock(datetime.datetime.now(datetime.timezone.utc)))

    def check_hangry(self):
        """6pm, you've been on for 2+ hours and it hasn't had a single snack today."""
        today = datetime.date.today().isoformat()
        if (datetime.datetime.now().hour >= 18 and self.hangry_done != today
                and self.stats.get("fed_date") != today and self.stats.get("active", 0) >= 2 * 3600
                and self.mode in ("idle", "walk")):
            self.hangry_done = today
            self.get_angry("hangry")

    def note_claude_result(self, failed):
        """3 Claude Code errors in a row: it shakes its fist at the laptop (not at you)."""
        self.cc_fail_streak = self.cc_fail_streak + 1 if failed else 0
        if self.cc_fail_streak >= 3:
            self.cc_fail_streak = 0
            if self.mode not in ("dragged", "falling", "jump", "feeding"):
                self.set_mode("claude_mad")
            self.say("claude_mad", force=True)
            return True
        return False

    def quit_app(self):
        """Say bye. Leaving right after it said something sweet gets a huffy goodbye."""
        if time.time() - self.last_nice < 20 and cfg.CAN_GET_ANGRY:
            self.say("leave_angry", force=True)
            self.stats["left_angry"] = True
            self.save_stats()
            self.react("sad")
            delay = 1800
        else:
            self.say("bye", force=True)
            self.react("wave")
            delay = 1000
        self.root.after(delay, self.root.destroy)
