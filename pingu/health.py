"""Wellbeing: water and stretch reminders, prayer reminders and the pomodoro hooks."""

import datetime
import json
import math
import time

from . import config as cfg
from .prayer import clock, current_prayer, day_times, next_prayer, prayer_today
from .winapi import idle_seconds


class HealthMixin:
    def init_health(self):
        now = time.time()
        self.started = now
        self.last_check = now
        self.last_save = now
        self.sit_secs = 0.0          # active time since your last break
        self.water_secs = 0.0        # active time since the last water reminder / glass
        self.stand_next = cfg.STAND_EVERY_MIN * 60
        self.stand_nagged = False
        self.praise_break = False
        self.next_reminder_ok = now + 20
        self.prayer_alerted = set()  # prayers we've already done the "it's time!" alert for
        self.prayer_urgent_done = set()   # prayers we've already done the "almost over!!" alert for
        self.prayer_last_nag = 0.0
        self.prayer_nag_seen = True  # False = last reminder went off while you were away
        self.load_prayers()

    def chime(self, urgent=False):
        if not cfg.PRAYER_SOUND:
            return
        try:
            import winsound
            if urgent:                         # three loud warning sounds in a row
                for i in range(3):
                    self.root.after(i * 700, lambda: winsound.MessageBeep(winsound.MB_ICONEXCLAMATION))
            else:
                winsound.MessageBeep(winsound.MB_ICONASTERISK)
        except Exception:
            pass

    def roll_health_day(self):
        today = datetime.date.today().isoformat()
        if self.stats.get("hdate") != today:
            self.stats["hdate"] = today
            self.stats["water"] = 0
            self.stats["active"] = 0
            self.save_stats()

    def check_reminders(self):
        """Runs about once a second."""
        now = time.time()
        dt = now - self.last_check
        self.last_check = now
        idle = idle_seconds()
        self.roll_health_day()

        # 1) count time you're actually at the computer.
        #    No mouse/keyboard for cfg.BREAK_SECONDS (or the PC was asleep) = you got up.
        if idle >= cfg.BREAK_SECONDS or dt >= cfg.BREAK_SECONDS:
            if self.stand_nagged:
                self.praise_break = True
            self.sit_secs = 0.0
            self.stand_next = cfg.STAND_EVERY_MIN * 60
            self.stand_nagged = False
            self.stand_ignored = 0
        elif dt > 0:
            self.sit_secs += dt
            self.water_secs += dt
            self.lonely_secs += dt
            self.no_type_secs += dt
            self.stats["active"] = self.stats.get("active", 0) + dt
            if now - self.last_save > 60:
                self.last_save = now
                self.save_stats()

        self.check_late_night(dt, idle)
        if cfg.PRAYER_REMINDERS:
            self.check_missed_prayer(now, idle, dt)

        # 2) prayer always comes first (even during a pomodoro)
        if self.check_prayer(now, idle):
            self.next_reminder_ok = now + 30
            return

        # 3) water + stretch: only while you're using the computer.
        #    During a pomodoro focus block they wait for the break.
        if idle > 60 or self.pomo.in_focus() or now < self.next_reminder_ok:
            return
        if self.praise_break:
            self.praise_break = False
            self.react("happy")
            self.say("stand_done", force=True)
        elif self.sit_secs >= self.stand_next:
            self.say("stand_again" if self.stand_nagged else "stand", force=True, ticks=300,
                     min=int(self.sit_secs // 60))
            self.stand_nagged = True
            self.stand_next = self.sit_secs + cfg.STAND_AGAIN_MIN * 60
            self.react("happy")
            self.note_reminder_ignored("stand")
        elif self.water_secs >= cfg.WATER_EVERY_MIN * 60:
            self.water_secs = 0.0
            self.say("water", force=True, ticks=300)
            self.react("wave")
            self.note_reminder_ignored("water")
        else:
            return
        self.next_reminder_ok = now + 30

    def check_prayer(self, now, idle):
        """Alert when a prayer starts, then nag every cfg.PRAYER_NAG_MIN until marked prayed."""
        if not cfg.PRAYER_REMINDERS or now < self.prayer_paused_until or now - self.started < 6:
            return False
        cur = current_prayer()
        if not cur or cur[1] in self.prayed:
            return False
        name, key, start, end = cur
        self.watch_prayer = (key, end.timestamp(), name)
        present = idle < cfg.AWAY_SECONDS
        secs_left = end.timestamp() - now
        left = max(1, math.ceil(secs_left / 60))
        urgent = secs_left <= cfg.PRAYER_URGENT_MIN * 60
        every = cfg.PRAYER_URGENT_NAG_MIN if urgent else cfg.PRAYER_NAG_MIN
        if key not in self.prayer_alerted and not urgent:
            # the "it's time!" alert goes off even if you're away (in case you're just reading/watching)
            self.prayer_alerted.add(key)
            if now - start.timestamp() > 180:
                self.say("prayer_late", force=True, ticks=450, p=name, at=clock(start))
            else:
                self.say("prayer_start", force=True, ticks=450, p=name)
        elif urgent and key not in self.prayer_urgent_done:
            # not prayed and its time is nearly over: the big alert (goes off even if you're away,
            # and again the moment you're back)
            self.prayer_alerted.add(key)
            self.prayer_urgent_done.add(key)
        elif present and (not self.prayer_nag_seen or now - self.prayer_last_nag >= every * 60):
            # repeat reminders only when you're at the computer; if one went off while you
            # were away, you get it again the moment you're back
            if not urgent:
                self.say("prayer_last" if left <= 20 else "prayer_nag", force=True, ticks=450, p=name, left=left)
        else:
            return False
        if urgent:
            self.say("prayer_urgent", force=True, ticks=600, p=name, left=left)
        self.prayer_last_nag = now
        self.prayer_nag_seen = present
        self.chime(urgent)
        self.react("alert", ticks=360 if urgent else 240)
        if urgent and present:
            self.note_urgent_prayer(key, name, left)    # the 3rd ignored one comes with a stomp
        return True

    def load_prayers(self):
        try:
            with open(cfg.PRAYERS_FILE, encoding="utf-8") as f:
                data = json.load(f)
            self.prayed = set(data.get("prayed", []))
            self.prayer_paused_until = float(data.get("paused_until", 0))
        except Exception:
            self.prayed, self.prayer_paused_until = set(), 0.0

    def save_prayers(self):
        cutoff = (prayer_today() - datetime.timedelta(days=3)).isoformat()
        self.prayed = {k for k in self.prayed if k[:10] >= cutoff}
        try:
            with open(cfg.PRAYERS_FILE, "w", encoding="utf-8") as f:
                json.dump({"prayed": sorted(self.prayed), "paused_until": self.prayer_paused_until}, f)
        except Exception:
            pass

    def mark_prayed(self):
        cur = current_prayer()
        if not cur or cur[1] in self.prayed:
            self.bubble.show("no prayer due right now")
            return
        self.prayed.add(cur[1])
        self.save_prayers()
        if self.anger_reason == "prayer":
            self.forgive("prayer")
        self.react("celebrate")
        self.say("prayer_done", force=True, p=cur[0])

    def toggle_prayer_pause(self):
        if time.time() < self.prayer_paused_until:
            self.prayer_paused_until = 0.0
            self.bubble.show("prayer reminders are back on!")
        else:
            now = datetime.datetime.now(datetime.timezone.utc)
            fajr = day_times(prayer_today(now))["Fajr"]
            if fajr <= now:
                fajr = day_times(prayer_today(now) + datetime.timedelta(days=1))["Fajr"]
            self.prayer_paused_until = fajr.timestamp()
            self.bubble.show("prayer reminders paused till fajr (%s)" % clock(fajr))
        self.save_prayers()

    def show_prayer_times(self):
        day = prayer_today()
        t = day_times(day)
        names = ["Fajr", "Sunrise", "Dhuhr", "Asr", "Maghrib", "Isha"]
        parts = []
        for n in names:
            label = "Jummah" if n == "Dhuhr" and day.weekday() == 4 else n
            parts.append("%s %s" % (label, clock(t[n])))
        self.bubble.show("  ".join(parts), ticks=450)

    def drank_water(self):
        self.roll_health_day()
        self.stats["water"] = self.stats.get("water", 0) + 1
        self.water_secs = 0.0
        self.water_ignored = 0
        self.save_stats()
        self.react("happy")
        self.say("water_done", force=True, n=self.stats["water"])

    def stretched(self):
        self.sit_secs = 0.0
        self.stand_next = cfg.STAND_EVERY_MIN * 60
        self.stand_nagged = False
        self.praise_break = False
        self.stand_ignored = 0
        self.react("happy")
        self.say("stand_done", force=True)

    def show_day(self):
        self.roll_health_day()
        mins = int(self.stats.get("active", 0) // 60)
        today = prayer_today().isoformat()
        prayed = sum(1 for k in self.prayed if k.startswith(today))
        water = self.stats.get("water", 0)
        text = "active %dh %02dm today · %d glass%s of water · sitting %d min" % (
            mins // 60, mins % 60, water, "" if water == 1 else "es", int(self.sit_secs // 60))
        if cfg.PRAYER_REMINDERS:
            text += " · prayed %d/5" % prayed
        self.bubble.show(text, ticks=400)

    def refresh_menu(self):
        if not cfg.PRAYER_REMINDERS:
            return
        cur = current_prayer()
        if cur and cur[1] not in self.prayed:
            self.menu.entryconfig(self.prayed_idx, label="✓ I've prayed %s" % cur[0], state="normal")
        else:
            nxt = next_prayer()
            label = "Next: %s at %s" % (nxt[0], clock(nxt[2])) if nxt else "No prayer due"
            self.menu.entryconfig(self.prayed_idx, label=label, state="disabled")
        paused = time.time() < self.prayer_paused_until
        self.prayer_menu.entryconfig(1, label="Resume prayer reminders" if paused
                                     else "Pause prayer reminders till Fajr")

    def start_pomo(self):
        self.pomo.start()
        self.say("pomo_start", force=True, min=cfg.POMO_FOCUS_MIN)

    def stop_pomo(self):
        if self.pomo.running:
            self.pomo.stop()
            self.say("pomo_stop", force=True)

    def on_pomo(self, phase):
        """The timer window calls this when focus or break starts."""
        if cfg.POMO_SOUND:
            try:
                import winsound
                winsound.MessageBeep(winsound.MB_OK)
            except Exception:
                pass
        if phase == "break":
            self.react("celebrate")
            self.say("pomo_break", force=True, ticks=300, min=cfg.POMO_BREAK_MIN, n=self.pomo.count)
        else:
            self.react("wave")
            self.say("pomo_focus", force=True, ticks=300, min=cfg.POMO_FOCUS_MIN)
