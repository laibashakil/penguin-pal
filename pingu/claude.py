"""Claude Code integration: reads the notes the hook leaves and reacts to them."""

import datetime
import json
import os
import random
import re
import time
import traceback

from . import config as cfg


GOOD_WORDS = re.compile(r"\b(done|fixed|works|working now|passes|passing|passed|success(ful(ly)?)?|"
                        r"complete[d]?|implemented|added|created|updated|resolved|all set|ready)\b|✅|🎉")


BAD_WORDS = re.compile(r"\b(error|errors|failed|failing|fails|couldn'?t|could not|unable|broken|"
                       r"exception|traceback|not working|still|blocked|crash(ed|es)?)\b|❌")


def reply_mood(text):
    text = (text or "").strip()
    if not text:
        return "done"
    lines = [l for l in text.splitlines() if l.strip()]
    if lines and lines[-1].strip().rstrip("*_` ").endswith("?"):
        return "question"
    tail = text[-1500:].lower()
    good, bad = len(GOOD_WORDS.findall(tail)), len(BAD_WORDS.findall(tail))
    if bad > good:
        return "bad"
    if good > 0:
        return "good"
    return "done"


class ClaudeMixin:
    def init_claude(self):
        self.cc_sessions = {}        # session_id -> time the current task started
        self.cc_last_event = 0
        self.cc_last_edit_say = 0
        self.cc_last_wait_say = 0
        self.events_pos = self.start_events()

    def start_events(self):
        try:
            os.makedirs(cfg.PAL_DIR, exist_ok=True)
            return os.path.getsize(cfg.EVENTS_FILE) if os.path.exists(cfg.EVENTS_FILE) else 0
        except Exception:
            return 0

    def poll_events(self):
        try:
            if not os.path.exists(cfg.EVENTS_FILE):
                return
            size = os.path.getsize(cfg.EVENTS_FILE)
            if size < self.events_pos:
                self.events_pos = 0
            if size == self.events_pos:
                if size > 200000:                  # keep the notes file small
                    open(cfg.EVENTS_FILE, "w").close()
                    self.events_pos = 0
                return
            with open(cfg.EVENTS_FILE, "rb") as f:
                f.seek(self.events_pos)
                chunk = f.read()
            end = chunk.rfind(b"\n")
            if end < 0:
                return
            self.events_pos += end + 1
            for line in chunk[:end].decode("utf-8", "replace").splitlines():
                try:
                    ev = json.loads(line)
                except ValueError:
                    continue
                if time.time() - ev.get("t", time.time()) < 120:
                    self.handle_event(ev)
        except Exception:
            traceback.print_exc()

    def bump_stats(self):
        today = datetime.date.today().isoformat()
        if self.stats.get("date") != today:
            self.stats["date"], self.stats["today"] = today, 0
        self.stats["today"] = self.stats.get("today", 0) + 1
        self.stats["total"] = self.stats.get("total", 0) + 1
        self.save_stats()
        return self.stats["today"]

    def tasks_today(self):
        if self.stats.get("date") != datetime.date.today().isoformat():
            return 0
        return self.stats.get("today", 0)

    def handle_event(self, ev):
        name = ev.get("event", "")
        sid = ev.get("session_id") or "?"
        now = time.time()
        self.cc_last_event = now
        busy = self.mode in ("dragged", "falling", "jump", "feeding")

        def mood(m):
            if not busy:
                self.set_mode(m)

        if name == "SessionStart":
            if ev.get("source") in (None, "startup"):
                mood("wave")
                self.say("cc_hello", force=True)

        elif name == "UserPromptSubmit":
            self.cc_sessions[sid] = now
            mood("cowork")
            self.say("cc_start", force=True)

        elif name == "PostToolUse":
            self.cc_sessions.setdefault(sid, now)
            if self.mode in ("idle", "walk", "sleep"):
                mood("cowork")
            tool = ev.get("tool_name", "")
            if tool in ("Edit", "Write", "MultiEdit", "NotebookEdit"):
                for _ in range(3):
                    self.add_spark(random.uniform(10, 30))
                if ev.get("file") and now - self.cc_last_edit_say > 45 and random.random() < 0.5:
                    self.cc_last_edit_say = now
                    self.say("cc_edit", file=ev["file"])
            elif tool == "Bash" and now - self.cc_last_edit_say > 45 and random.random() < 0.15:
                self.cc_last_edit_say = now
                self.say("cc_bash")

        elif name == "PostToolUseFailure":
            if random.random() < 0.5:
                self.say("cc_oops")

        elif name == "Stop":
            started = self.cc_sessions.pop(sid, None)
            n = self.bump_stats()
            result = reply_mood(ev.get("reply", ""))
            minutes = int((now - started) / 60) if started else 0
            if result == "good":
                mood("celebrate")
                self.say("cc_good", force=True)
            elif result == "bad":
                mood("sad")
                self.say("cc_bad", force=True)
            elif result == "question":
                mood("wave")
                self.say("cc_question", force=True, ticks=200)
            else:
                mood("happy")
                self.say("cc_done", force=True)
            if self.note_claude_result(result == "bad"):
                pass                               # 3 bad ones in a row: shaking its fist at the laptop
            elif minutes >= 3 and result != "question" and random.random() < 0.5:
                self.say("cc_slow", force=True, min=minutes)
            if n in (5, 10, 20, 30, 50, 75, 100, 150, 200):
                mood("celebrate")
                self.say("cc_milestone", force=True, n=n)

        elif name == "Notification":
            kind = ev.get("notification_type", "")
            msg = ev.get("message", "").lower()
            if kind == "permission_prompt" or "permission" in msg:
                mood("alert")
                self.say("cc_permission", force=True, ticks=240)
            elif kind == "idle_prompt" or "waiting for your input" in msg:
                if now - self.cc_last_wait_say > 300:
                    self.cc_last_wait_say = now
                    mood("wave")
                    self.say("cc_waiting", force=True)

        elif name == "StopFailure":
            self.cc_sessions.pop(sid, None)
            mood("sad")
            blob = json.dumps(ev).lower()
            limit = any(w in blob for w in ("rate", "limit", "quota", "overloaded"))
            self.say("cc_limit" if limit else "cc_error", force=True)
            if not limit:
                self.note_claude_result(True)

        elif name == "SessionEnd":
            self.cc_sessions.pop(sid, None)
