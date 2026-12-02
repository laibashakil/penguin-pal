"""Config, speech lines, pixel art and the Claude Code hook: everything that doesn't need a window."""
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import unittest

from helpers import HOME, ROOT, cfg

from pingu import art, claude, claude_connect, lines


class Config(unittest.TestCase):
    def tearDown(self):
        if os.path.exists(cfg.SETTINGS_FILE):
            os.remove(cfg.SETTINGS_FILE)
        cfg.apply()

    def test_defaults_are_generic(self):
        cfg.apply()
        self.assertEqual(cfg.NAME, "friend")
        self.assertFalse(cfg.PRAYER_REMINDERS)
        self.assertEqual(cfg.CHAT_EVERY, (40, 100))

    def test_save_and_load_round_trip(self):
        self.assertTrue(cfg.is_first_run())
        cfg.save({"name": "Sam", "pixel_size": 4, "prayer_reminders": True})
        self.assertFalse(cfg.is_first_run())
        cfg.apply()
        cfg.load()
        self.assertEqual((cfg.NAME, cfg.PIXEL_SIZE, cfg.PRAYER_REMINDERS), ("Sam", 4, True))

    def test_hand_edited_values_are_coerced(self):
        cfg.apply({"pixel_size": "4", "eyes_follow": "false", "walk_speed": 2, "prayer_offsets": {"Asr": 3, "x": 1},
                   "unknown_setting": 1})
        self.assertEqual(cfg.PIXEL_SIZE, 4)
        self.assertIs(cfg.EYES_FOLLOW, False)
        self.assertEqual(cfg.WALK_SPEED, 2.0)
        self.assertEqual(cfg.PRAYER_OFFSETS["Asr"], 3)
        self.assertNotIn("x", cfg.PRAYER_OFFSETS)

    def test_bad_values_fall_back_to_defaults(self):
        cfg.apply({"pixel_size": "huge"})
        self.assertEqual(cfg.PIXEL_SIZE, 3)

    def test_chat_every_is_always_a_valid_range(self):
        for bad in ([50], "40", [None, 3], 7):
            cfg.apply({"chat_every": bad})
            self.assertEqual(cfg.CHAT_EVERY, (40, 100), bad)
        cfg.apply({"chat_every": [100, 40]})
        self.assertEqual(cfg.CHAT_EVERY, (40, 100))
        cfg.apply({"chat_every": [0, 0]})
        self.assertEqual(cfg.CHAT_EVERY, (1, 1))


class App(unittest.TestCase):
    def test_restart_does_not_reopen_the_welcome_window(self):
        from pingu import app
        app._ARGV = ["--setup", "--test"]
        try:
            args = app.relaunch_args()
        finally:
            app._ARGV = []
        self.assertNotIn("--setup", args)
        self.assertIn("--test", args)
        self.assertTrue(args[1].endswith("penguin.pyw"))


class Lines(unittest.TestCase):
    def source(self):
        text = ""
        for path in glob.glob(os.path.join(ROOT, "pingu", "*.py")):
            with open(path, encoding="utf-8") as f:
                text += f.read()
        return text

    def test_every_line_used_in_code_exists(self):
        used = set(re.findall(r'self\.say\(\s*"(\w+)"', self.source()))
        self.assertTrue(used)
        self.assertEqual(sorted(used - set(lines.LINES)), [])

    def test_every_anger_reason_has_a_line(self):
        src = self.source()
        for reason in re.findall(r'get_angry\("(\w+)"', src):
            sulk = re.search(r'get_angry\("%s"[^)]*sulk=True' % reason, src)
            self.assertIn(("sulk_" if sulk else "angry_") + reason, lines.LINES, reason)

    def test_lines_only_use_known_placeholders(self):
        known = {"name", "pet", "p", "at", "left", "min", "n", "file", "note", "gift", "title", "lvl", "time"}
        for key, options in lines.LINES.items():
            self.assertTrue(options, key)
            for text in options:
                self.assertLessEqual(set(re.findall(r"{(\w+)}", text)), known, (key, text))

    def test_custom_lines_file(self):
        path = os.path.join(HOME, "lines.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"any": ["custom hello"], "not_a_key": ["x"], "pet": "not a list"}, f)
        saved = dict(lines.LINES)
        try:
            self.assertEqual(lines.load_custom_lines(path), 1)
            self.assertEqual(lines.LINES["any"], ["custom hello"])
            self.assertNotIn("not_a_key", lines.LINES)
        finally:
            lines.LINES.clear()
            lines.LINES.update(saved)


class Art(unittest.TestCase):
    def test_frames_are_the_same_size(self):
        for name, rows in art.FRAMES.items():
            self.assertEqual(len(rows), len(art.FRAMES["idle"]), name)
            for row in rows:
                self.assertEqual(len(row), art.SPRITE_W, name)
                self.assertLessEqual(set(row) - {"."}, set(art.PALETTE), name)

    def test_little_pictures_use_known_colors(self):
        pictures = [art.STRAWBERRY, art.HEART, art.LAPTOP, art.FISH, art.CAKE, art.EXCLAIM, art.HAT,
                    art.BLANKET, art.NOTE, art.ANGER_MARK] + [g[1] for g in art.GIFTS]
        for pic in pictures:
            for row in pic:
                self.assertLessEqual(set(row) - {"."}, set(art.PARTICLE_COLORS), pic)

    def test_eyes_move(self):
        moved = art.shift_eyes(art.FRAMES["idle"], 1, -1)
        self.assertNotEqual(moved, art.FRAMES["idle"])
        self.assertEqual(sum(r.count("e") for r in moved), sum(r.count("e") for r in art.FRAMES["idle"]))

    def test_angry_and_back_frames(self):
        self.assertIn("a", "".join(art.FRAMES["angry"]))
        self.assertFalse(set("cewb") & set("".join(art.FRAMES["back"])))


class Claude(unittest.TestCase):
    def test_reply_mood(self):
        self.assertEqual(claude.reply_mood("All tests pass, the bug is fixed."), "good")
        self.assertEqual(claude.reply_mood("It still fails with an error: traceback..."), "bad")
        self.assertEqual(claude.reply_mood("Done. Should I also update the docs?"), "question")
        self.assertEqual(claude.reply_mood(""), "done")

    def test_hook_writes_an_event(self):
        events = os.path.join(cfg.PAL_DIR, "events.jsonl")
        if os.path.exists(events):
            os.remove(events)
        payload = {"hook_event_name": "PostToolUse", "session_id": "s1", "tool_name": "Edit",
                   "tool_input": {"file_path": "C:/secret/project/app.py", "content": "do not log me"}}
        env = dict(os.environ, USERPROFILE=HOME, HOME=HOME)
        subprocess.run([sys.executable, os.path.join(ROOT, "pingu", "claude_hook.py")],
                       input=json.dumps(payload).encode(), env=env, check=True, timeout=30)
        with open(events, encoding="utf-8") as f:
            note = json.loads(f.readline())
        self.assertEqual((note["event"], note["tool_name"], note["file"]), ("PostToolUse", "Edit", "app.py"))
        self.assertNotIn("do not log me", json.dumps(note))      # file contents never stored


class ClaudeAccounts(unittest.TestCase):
    """Two Claude accounts kept apart with CLAUDE_CONFIG_DIR: both must get the hooks."""
    OTHER = {"hooks": [{"type": "command", "command": "notify.ps1"}]}

    def setUp(self):
        self.dirs = [os.path.join(HOME, n) for n in (".claude", ".claude-work", ".claude-personal")]
        for d in self.dirs:
            shutil.rmtree(d, ignore_errors=True)
            os.makedirs(os.path.join(d, "projects"))
        old = "C:/py/pythonw.exe C:/Users/me/PENGUI~1/PENGUI~1.PY Stop"      # written by older versions
        self.write(self.dirs[1], {"model": "opus", "hooks": {"Stop": [self.OTHER] + [
            {"hooks": [{"type": "command", "command": old}]}] * 4}})
        if os.path.exists(claude_connect.KNOWN_DIRS_FILE):
            os.remove(claude_connect.KNOWN_DIRS_FILE)

    def tearDown(self):
        for d in self.dirs:
            shutil.rmtree(d, ignore_errors=True)

    def write(self, d, settings):
        with open(os.path.join(d, "settings.json"), "w", encoding="utf-8") as f:
            json.dump(settings, f)

    def read(self, d):
        return claude_connect.load_settings(os.path.join(d, "settings.json"))

    def test_finds_every_account(self):
        found = {os.path.basename(d) for d in claude_connect.config_dirs()}
        self.assertLessEqual({".claude", ".claude-work", ".claude-personal"}, found)

    def test_recognises_old_short_path_hooks(self):
        self.assertTrue(claude_connect.connected(self.read(self.dirs[1])))
        self.assertFalse(claude_connect.connected(self.read(self.dirs[2])))

    def test_connect_all_then_sync_then_disconnect(self):
        self.assertEqual(claude_connect.connect_all(), {})
        for d in self.dirs:
            s = self.read(d)
            self.assertTrue(claude_connect.up_to_date(s), d)
            for ev in claude_connect.EVENTS:
                self.assertEqual(sum(claude_connect.is_ours(g) for g in s["hooks"][ev]), 1, (d, ev))
        work = self.read(self.dirs[1])
        self.assertEqual(work["model"], "opus")                 # the rest of your settings stays
        self.assertIn(self.OTHER, work["hooks"]["Stop"])         # and so do your other hooks
        self.assertEqual(claude_connect.sync(), [])              # nothing to do
        self.write(self.dirs[2], {})                             # an account lost its hooks
        self.assertEqual([os.path.basename(d) for d in claude_connect.sync()], [".claude-personal"])
        self.assertTrue(claude_connect.up_to_date(self.read(self.dirs[2])))
        self.assertEqual(claude_connect.disconnect_all(), {})
        for d in self.dirs:
            self.assertFalse(claude_connect.connected(self.read(d)), d)
        self.assertEqual(self.read(self.dirs[1])["hooks"]["Stop"], [self.OTHER])

    def test_sync_leaves_unconnected_people_alone(self):
        self.write(self.dirs[1], {"model": "opus"})
        self.assertEqual(claude_connect.sync(), [])
        self.assertFalse(os.path.exists(os.path.join(self.dirs[0], "settings.json")))


if __name__ == "__main__":
    unittest.main()
