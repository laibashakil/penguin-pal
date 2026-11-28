"""Drive a real Pingu window: petting, tickling, cuddles, moods, reminders and every way it gets angry.

These need a desktop session (they open small windows for a moment) and are skipped without one.
"""
import datetime
import random
import time
import types
import unittest

from helpers import cfg, tk_available

from pingu import closeness, health, penguin, prayer

UTC = datetime.timezone.utc


def ev(x, y):
    return types.SimpleNamespace(x=x, y=y, x_root=x, y_root=y)


@unittest.skipUnless(tk_available(), "needs a desktop session")
class PenguinTest(unittest.TestCase):
    def setUp(self):
        cfg.apply({"name": "Sam", "prayer_reminders": True, "prayer_lat": 24.8607, "prayer_lng": 67.0011,
                   "prayer_tz": 5, "prayer_method": "karachi", "asr_hanafi": True})
        prayer.clear_cache()
        self.idle = 0
        penguin.idle_seconds = health.idle_seconds = lambda: self.idle
        self.stamp = None
        closeness.input_stamp = lambda: self.stamp
        self.P = P = penguin.Penguin()
        self.said = []
        real_show = P.bubble.show
        P.bubble.show = lambda text, ticks=None: (self.said.append(text), real_show(text, ticks))
        self.ptr = (0, 0)
        P.root.winfo_pointerxy = lambda: self.ptr
        P.chime = lambda urgent=False: None
        P.try_climb = lambda force=False: False          # stay off the real windows
        self.step(70)
        self.calm()

    def tearDown(self):
        try:
            self.P.root.destroy()
        except Exception:
            pass

    # ---- helpers ----
    def step(self, ticks):
        for _ in range(ticks):
            self.P.think()
            self.P.root.update()

    def calm(self):
        self.P.set_mode("idle")
        self.P.mode_ticks = 10 ** 6
        self.P.bubble.hide()

    def wiggle(self, row, n=6):
        P = self.P
        y = int((row + 6 - round(P.hop)) * P.S)
        for i in range(n):
            P.on_hover(ev((14 if i % 2 else 22) * P.S, y))

    def click(self):
        self.P.on_down(ev(100, 100))
        self.P.on_up(ev(100, 100))

    def last(self):
        return self.said[-1] if self.said else ""

    # ---- petting, tickling, cuddles, sleeping ----
    def test_pet_tickle_and_laugh(self):
        self.wiggle(12)
        self.assertEqual(self.P.mode, "pet")
        self.calm()
        self.wiggle(26)
        self.assertEqual(self.P.mode, "giggle")
        for _ in range(6):
            self.wiggle(26)
            self.step(1)
            if self.P.mode == "laugh":
                break
        self.assertEqual(self.P.mode, "laugh")
        self.assertFalse(self.P.is_angry())

    def test_hover_sleeping_mumbles_and_wiggle_wakes(self):
        P = self.P
        P.set_mode("sleep")
        P.last_mx, P.last_mdir, P.pet_moves = None, 0, []
        P.on_hover(ev(10 * P.S, 20 * P.S))
        P.on_hover(ev(14 * P.S, 20 * P.S))
        self.assertEqual(P.mode, "sleep")
        self.wiggle(20)
        self.assertEqual(P.mode, "startled")

    def test_sliding_from_tummy_to_head_turns_tickles_into_pats(self):
        P = self.P
        self.wiggle(26)
        self.assertEqual(P.mode, "giggle")
        self.wiggle(26, n=10)                            # keeps tickling...
        self.assertEqual(P.mode, "giggle")
        self.wiggle(12, n=2)                             # passing over the head isn't enough
        self.assertEqual(P.mode, "giggle")
        self.wiggle(12, n=4)                             # ...but patting there is
        self.assertEqual(P.mode, "pet")
        self.wiggle(26, n=4)                             # and back down to the tummy
        self.assertEqual(P.mode, "giggle")

    def test_patting_the_head_calms_a_laughing_penguin(self):
        P = self.P
        P.set_mode("laugh")
        P.mode_ticks = 40
        self.wiggle(12, n=40)                            # head pats, not more tickling
        self.assertEqual(P.mode, "pet")
        self.assertFalse(P.is_angry())

    def test_a_nap_you_start_lasts_until_you_wake_it(self):
        P = self.P
        P.by_you(P.nap)()
        self.assertEqual(P.mode, "sleep")
        self.assertTrue(P.tucked)
        P.mode_ticks = 1                                 # an ordinary nap would end now
        self.step(60)
        P.react("alert")                                 # reminders and Claude don't wake it
        P.set_mode("cowork")
        self.assertFalse(P.get_angry("poke"))
        n = len(self.said)
        P.say("cc_hello", force=True)
        self.assertEqual(len(self.said), n)              # no chatter in its sleep...
        P.say("water", force=True)
        self.assertEqual(len(self.said), n + 1)          # ...but reminders still show
        self.assertEqual(P.mode, "sleep")
        P.last_mx, P.last_mdir, P.pet_moves = None, 0, []
        self.wiggle(20)                                  # you wake it
        self.assertEqual(P.mode, "startled")
        self.assertFalse(P.deep_nap)

    def test_a_click_wakes_a_nap_you_started(self):
        P = self.P
        P.by_you(P.nap)()
        self.click()
        self.assertEqual(P.mode, "happy")

    def test_naps_it_takes_by_itself_still_end(self):
        P = self.P
        P.set_mode("sleep")
        P.mode_ticks = 1
        self.step(5)
        self.assertNotEqual(P.mode, "sleep")

    # ---- staying in a corner ----
    def go_home(self, limit=900):
        for _ in range(limit):
            if self.P.mode == "busy":
                return
            self.step(1)
        self.fail("never got busy in its corner (mode %s)" % self.P.mode)

    def test_corner_mode_walks_over_and_keeps_busy_without_wandering(self):
        P = self.P
        P.x = (P.area[0] + P.area[2]) / 2
        P.by_you(P.set_corner, "right")()
        self.assertEqual(P.corner_var.get(), "right")
        self.go_home()
        home = P.corner_x()
        self.assertEqual(P.x, home)
        self.assertTrue(P.facing_left)                   # faces the middle of the screen
        modes, seen = set(), set()
        P.lonely_cache, P.next_seek = True, 0            # lonely: normally it would come find you
        for _ in range(40):
            P.choose_next()
            modes.add(P.mode)
            if P.mode == "busy":
                seen.add(P.activity)
            self.assertEqual(P.x, home)
        self.assertFalse(modes & {"walk", "seek", "jump", "homing"})
        self.assertGreaterEqual(len(seen), 4)

    def test_every_corner_activity_plays_through(self):
        P = self.P
        P.check_reminders = lambda: None                 # no prayer/water interruptions here
        P.set_corner("left")
        P.x = P.corner_x()
        for act in ("fish", "igloo", "knit", "read", "juggle", "cocoa"):
            P.start_busy(act, ticks=150)
            self.assertEqual((P.mode, P.activity), ("busy", act))
            self.assertFalse(P.facing_left)
            drew = False
            while P.act_t < 145:                         # (the app's own timer ticks too)
                self.step(1)
                self.assertEqual(P.mode, "busy", act)
                drew = drew or bool(P.props)
            self.assertTrue(drew, act)
            P.act_drop = True
        self.step(5)
        self.assertEqual(P.x, P.corner_x())

    def test_after_playing_it_goes_back_to_its_corner(self):
        P = self.P
        P.set_corner("left")
        P.x = P.corner_x()
        P.start_busy("knit")
        P.x, P.y = P.corner_x() + 300, P.area[1] + 100
        P.fall(vx=5)                                     # thrown out of its corner
        self.land()
        P.mode_ticks = 1
        self.go_home()
        self.assertEqual(P.x, P.corner_x())

    def test_claude_working_still_means_the_laptop(self):
        P = self.P
        P.set_corner("right")
        P.x = P.corner_x()
        P.cc_sessions["s"] = time.time()
        P.start_busy()
        self.assertEqual(P.mode, "cowork")
        P.cc_sessions.clear()

    def test_roaming_again(self):
        P = self.P
        P.set_corner("left")
        P.x = P.corner_x()
        P.start_busy("read")
        P.by_you(P.set_corner, None)()
        self.assertEqual((P.corner, P.mode, P.corner_var.get()), (None, "idle", ""))
        random.seed(3)
        modes = set()
        for _ in range(40):
            P.set_mode("idle")
            P.choose_next()
            modes.add(P.mode)
        self.assertIn("walk", modes)
        self.assertNotIn("busy", modes)

    # ---- throwing ----
    def throw(self, dx, dy, stop_first=False):
        P = self.P
        P.on_down(ev(500, 500))
        P.on_drag(ev(500 + dx, 500 + dy))
        if stop_first:                                   # held still for a moment before letting go
            P.drag_trail = [(t - 1, x, y) for t, x, y in P.drag_trail]
        P.on_up(ev(500 + dx, 500 + dy))

    def land(self, limit=400):
        for _ in range(limit):
            if self.P.mode != "falling":
                return
            self.step(1)
        self.fail("never landed")

    def test_throw_carries_momentum_and_lands(self):
        P = self.P
        P.x = P.area[0] + 50
        self.throw(60, -20)
        self.assertGreater(P.vx, 0)
        self.assertLess(P.vy, 0)                         # flies up first
        x0 = P.x
        self.step(5)
        self.assertGreater(P.x, x0)
        self.land()
        self.assertEqual(P.y, P.floor())

    def test_throw_bounces_off_the_screen_edge(self):
        P = self.P
        P.x, P.y = P.area[2] - P.w, P.area[1] + 50       # up high, by the right edge
        self.throw(60, 0)
        bounced = False
        for _ in range(60):
            self.step(1)
            bounced = bounced or P.vx < 0
            self.assertLessEqual(P.x, P.area[2] - P.w * 0.9)
        self.assertTrue(bounced)

    def test_hard_landing_bounces(self):
        P = self.P
        P.y = P.area[1]
        P.fall()
        up = False
        for _ in range(400):
            self.step(1)
            up = up or (P.mode == "falling" and P.vy < 0)
            if P.mode != "falling":
                break
        self.assertTrue(up)
        self.assertEqual(P.y, P.floor())

    def test_gentle_drop_is_not_a_throw(self):
        P = self.P
        for _ in range(5):
            self.throw(40, -40, stop_first=True)
            self.assertEqual((P.vx, P.vy), (0.0, 0.0))
            self.land()
        self.assertFalse(P.thrown)

    def test_resting_mouse_cuddles(self):
        P = self.P
        self.ptr = (int(P.x + 19 * P.S), int(P.y + 26 * P.S))
        self.step(60)
        self.assertEqual(P.mode, "cuddle")
        self.ptr = (0, 0)
        self.step(6)
        self.assertEqual(P.mode, "idle")

    def test_eyes_follow_the_mouse(self):
        P = self.P
        self.ptr = (int(P.center_x() + 600), int(P.y - 600))
        self.step(4)
        self.assertEqual(P.look, (1, -1))

    def test_friendship_and_gift(self):
        P = self.P
        for _ in range(30):
            P.bond("pets")
        P.stats["active"] = 3600
        P.stats.pop("gift_date", None)
        self.assertTrue(P.gift_ready())
        self.assertTrue(P.give_gift())
        self.assertIn("gift", P.mode)

    def test_typing_buddy(self):
        P = self.P
        self.ptr = (5, 5)
        for _ in range(30 * 26):
            self.stamp = (self.stamp or 0) + 1        # input every tick, mouse still = typing
            P.think()
        self.assertEqual(P.mode, "groove")

    def test_birthday_hat_day(self):
        cfg.BIRTHDAY = datetime.date.today().strftime("%m-%d")
        self.step(31)
        self.assertTrue(self.P.bday_cache)

    # ---- prayer ----
    def test_urgent_prayer_alert_and_third_one_stomps(self):
        P = self.P
        now = time.time()
        end = datetime.datetime.fromtimestamp(now, UTC) + datetime.timedelta(minutes=14)
        start = end - datetime.timedelta(hours=2)
        health.current_prayer = lambda now=None: ("Asr", "2026-11-28 Asr", start, end)
        P.started -= 100
        self.assertTrue(P.check_prayer(now, 0))
        self.assertRegex(self.last(), r"1[45] min")
        self.assertTrue(P.check_prayer(now + 180, 0))
        self.assertFalse(P.is_angry())
        self.assertTrue(P.check_prayer(now + 360, 0))
        self.assertTrue(P.is_angry())
        self.assertEqual(P.anger_reason, "prayer")
        P.prayed.add("2026-11-28 Asr")
        self.assertFalse(P.check_prayer(now + 540, 0))

    # ---- the 11 ways it gets angry ----
    def assertAngry(self, sulk=False):
        P = self.P
        self.assertTrue(P.is_angry(), "should be angry")
        self.step(1)
        self.assertEqual(P.mode, "sulk" if sulk else "angry")

    def test_angry_1_poking(self):
        for _ in range(5):
            self.click()
        self.assertEqual(self.P.mode, "dizzy")
        for _ in range(3):
            self.click()
        self.assertAngry()
        self.assertIn(self.last(), ["STOP POKING ME!!", "ow ow OW! stop it!!", "i'm not a button!!"])

    def test_angry_2_tickling_after_stop(self):
        self.P.set_mode("laugh")
        self.P.last_mx = None
        self.wiggle(26, n=20)
        self.assertFalse(self.P.is_angry())             # a moment to read "i can't breathe"
        self.P.mode_ticks = 40
        self.wiggle(26, n=30)
        self.assertAngry()

    def test_throwing_is_play_not_anger(self):
        P = self.P
        b = P.stats.setdefault("bond", {})
        pts, throws = b.get("pts", 0), b.get("throws", 0)
        for _ in range(8):
            P.x, P.y = P.area[0] + 200, P.area[1] + 200
            self.throw(60, -30)
            self.assertTrue(P.thrown)
            self.land()
        self.assertFalse(P.is_angry())
        self.assertEqual(P.stats["bond"]["throws"], throws + 8)
        self.assertEqual(P.stats["bond"]["pts"], pts + 8)

    def test_angry_4_woken_too_often(self):
        P = self.P
        for _ in range(4):
            P.set_mode("sleep")
            P.pet_moves = []
            self.wiggle(20)
        self.assertAngry(sulk=True)
        self.assertEqual(P.frame if P.mode == "sulk" else "back", "back")

    def test_angry_5_knocked_off_windows(self):
        P = self.P
        for _ in range(3):
            P.fall("vanished")
        self.assertTrue(P.is_angry())
        self.assertEqual(P.anger_reason, "knocked")

    def test_angry_6_missed_prayer_sulk(self):
        P = self.P
        P.watch_prayer = ("2026-11-28 Asr", time.time() - 1, "Asr")
        P.check_missed_prayer(time.time(), 0)
        self.assertAngry(sulk=True)
        self.assertIn("Asr", self.last())

    def test_angry_7_up_too_late(self):
        P = self.P
        cfg.BEDTIME_HOUR = 0                            # make "now" count as after bedtime...
        real_hour = datetime.datetime.now().hour
        if real_hour >= 5:
            closeness_dt = datetime.datetime
            fake_now = datetime.datetime.now().replace(hour=2)

            class FakeDT(closeness_dt):
                @classmethod
                def now(cls, tz=None):
                    return fake_now if tz is None else fake_now.astimezone(tz)
            import pingu.anger as anger
            anger.datetime = types.SimpleNamespace(datetime=FakeDT, timedelta=datetime.timedelta,
                                                   timezone=datetime.timezone, date=datetime.date)
            self.addCleanup(setattr, anger, "datetime", datetime)
        for _ in range(16):
            P.check_late_night(60, 0)                   # 16 minutes on the computer after bedtime
        self.assertTrue(P.is_angry())
        self.assertEqual(P.anger_reason, "late")

    def test_late_night_ignores_pc_sleep_and_supports_any_bedtime(self):
        import pingu.anger as anger
        fake = datetime.datetime.now().replace(hour=23, minute=30)

        class FakeDT(datetime.datetime):
            @classmethod
            def now(cls, tz=None):
                return fake if tz is None else fake.astimezone(tz)
        anger.datetime = types.SimpleNamespace(datetime=FakeDT, timedelta=datetime.timedelta,
                                               timezone=datetime.timezone, date=datetime.date)
        self.addCleanup(setattr, anger, "datetime", datetime)
        cfg.BEDTIME_HOUR = 23
        self.P.check_late_night(3 * 3600, 0)             # waking the PC up: hours of "dt" at once
        self.assertFalse(self.P.is_angry())
        for _ in range(16):
            self.P.check_late_night(60, 0)               # 16 real minutes after bedtime
        self.assertEqual(self.P.anger_reason, "late")

    def test_no_sulk_for_a_prayer_that_ended_while_the_pc_slept(self):
        P = self.P
        P.watch_prayer = ("2026-11-28 Asr", time.time() - 1, "Asr")
        P.check_missed_prayer(time.time(), 0, dt=4 * 3600)
        self.assertFalse(P.is_angry())

    def test_knocked_line_is_the_one_you_see(self):
        for _ in range(3):
            self.P.fall("vanished")
        self.assertIn(self.last(), ["you did that on purpose!!", "stop knocking me off!!",
                                    "hey!! that's the 3rd time!!"])

    def test_clicking_an_angry_penguin_never_freezes_its_food(self):
        P = self.P
        P.get_angry("water")
        P.calm_until = 0
        P.feed("fish")                                   # forgives, then the fish drops
        P.get_angry("poke")
        for _ in range(3):
            self.click()
        self.assertEqual(P.mode, "feeding")
        self.step(120)
        self.assertIsNone(P.berry)

    def test_dizzy_pokes_count_per_dizzy_spell(self):
        P = self.P
        for _ in range(5):
            self.click()
        self.click()
        self.click()                                     # 2 pokes this time...
        self.calm()
        for _ in range(5):
            self.click()                                 # ...dizzy again: counting starts over
        self.click()
        self.assertFalse(P.is_angry())

    def test_birthday_from_an_older_version_moves_into_settings(self):
        self.P.root.destroy()
        cfg.BIRTHDAY = ""
        stats = {"birthday": "03-14"}
        import json
        import os
        os.makedirs(cfg.PAL_DIR, exist_ok=True)
        with open(cfg.STATS_FILE, "w") as f:
            json.dump(stats, f)
        self.P = penguin.Penguin()
        self.assertEqual(cfg.BIRTHDAY, "03-14")
        self.assertNotIn("birthday", self.P.stats)
        os.remove(cfg.SETTINGS_FILE)
        os.remove(cfg.STATS_FILE)

    def test_angry_8_ignored_water_and_stretch(self):
        P = self.P
        for _ in range(3):
            P.note_reminder_ignored("water")
        self.assertEqual(P.anger_reason, "water")
        P.forgive("sorry")
        P.calm_until = 0
        P.drank_water()
        self.assertEqual(P.water_ignored, 0)
        for _ in range(3):
            P.note_reminder_ignored("stand")
        self.assertEqual(P.anger_reason, "stand")

    def test_angry_9_hangry(self):
        P = self.P
        import pingu.anger as anger
        fake_evening = datetime.datetime.now().replace(hour=19)

        class FakeDT(datetime.datetime):
            @classmethod
            def now(cls, tz=None):
                return fake_evening
        anger.datetime = types.SimpleNamespace(datetime=FakeDT, timedelta=datetime.timedelta,
                                               timezone=datetime.timezone, date=datetime.date)
        self.addCleanup(setattr, anger, "datetime", datetime)
        P.stats["active"] = 3 * 3600
        P.stats.pop("fed_date", None)
        P.check_hangry()
        self.assertEqual(P.anger_reason, "hangry")
        P.feed("strawberry")                           # snacks fix everything
        self.assertFalse(P.is_angry())

    def test_angry_10_mad_at_claude_not_you(self):
        P = self.P
        for _ in range(3):
            P.handle_event({"event": "Stop", "session_id": "s", "reply": "It still fails with an error."})
        self.assertEqual(P.mode, "claude_mad")
        self.assertFalse(P.is_angry())                 # not angry at you

    def test_angry_11_leaving_after_something_sweet(self):
        P = self.P
        P.say("pet", force=True)
        destroyed = []
        P.root.after = lambda ms, fn=None, *a: destroyed.append(ms) if fn == P.root.destroy else None
        P.quit_app()
        self.assertIn(self.last(), ["fine. leave. hmph", "oh so you're just leaving?? fine."])
        self.assertTrue(P.stats.get("left_angry"))
        P.greet()
        self.assertIn(self.last(), ["you left me!! ...jk hi <3", "hmph, you left... but i missed you"])

    # ---- making up ----
    def test_angry_penguin_ignores_rough_pets_but_gentle_ones_make_up(self):
        P = self.P
        P.get_angry("poke")
        self.step(160)
        self.assertEqual(P.mode, "sulk")
        self.wiggle(12, n=5)                            # fast and rough
        self.assertTrue(P.is_angry())
        for _ in range(3):                              # slow, gentle strokes
            P.makeup_moves = []
            for i in range(5):
                P.last_mdir = 0
                P.last_mx = None
                P.on_hover(ev(14 * P.S, 12 * P.S))
                P.on_hover(ev(22 * P.S, 12 * P.S))
                P.makeup_moves = [t - 0.3 for t in P.makeup_moves]
        self.assertFalse(P.is_angry())

    def test_say_sorry_and_calming_down_on_its_own(self):
        P = self.P
        P.get_angry("poke")
        P.say_sorry()
        self.assertFalse(P.is_angry())
        P.calm_until = 0
        P.get_angry("poke")
        P.angry_until = time.time() - 1                 # time's up
        self.step(160)
        self.assertFalse(P.is_angry())
        self.assertNotIn(P.mode, ("angry", "sulk"))

    def test_anger_can_be_turned_off(self):
        cfg.CAN_GET_ANGRY = False
        self.assertFalse(self.P.get_angry("poke"))

    # ---- windows ----
    def test_settings_and_notes_windows_open(self):
        P = self.P
        P.open_settings(welcome=True)
        P.root.update()
        self.assertTrue(P.settings_win.winfo_exists())
        P.settings_win.destroy()
        P.open_notes()
        P.root.update()
        self.assertTrue(P.notes_win.winfo_exists())

    def test_runs_for_a_while_without_errors(self):
        random.seed(1)
        self.P.set_mode("walk")
        self.step(600)
        self.P.set_corner("left")                        # and a while in its corner
        self.step(600)


if __name__ == "__main__":
    unittest.main()
