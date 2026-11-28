"""Small windows: settings (also the first-run welcome) and notes."""

import datetime
import json
import subprocess
import tkinter as tk
import traceback

from . import config as cfg
from .app import PROJECT_DIR, relaunch_args
from .art import PINK
from .bubble import Bubble
from .claude_connect import run_connect_dialog
from .prayer import CITIES, METHODS
from .winapi import release_instance


class DialogsMixin:
    def small_window(self, title):
        win = tk.Toplevel(self.root)
        win.title(title)
        win.attributes("-topmost", True)
        win.configure(bg=Bubble.FILL, padx=14, pady=12)
        win.resizable(False, False)
        x = int(min(max(self.x - 120, self.area[0] + 10), self.area[2] - 400))
        y = int(max(self.area[1] + 10, self.y - 280))
        win.geometry("+%d+%d" % (x, y))
        return win

    def save_notes(self):
        try:
            with open(cfg.NOTES_FILE, "w", encoding="utf-8") as f:
                json.dump(self.notes, f, ensure_ascii=False)
        except Exception:
            pass

    def open_notes(self):
        if self.notes_win is not None and self.notes_win.winfo_exists():
            self.notes_win.lift()
            return
        win = self.notes_win = self.small_window("Notes for %s" % cfg.PET_NAME)
        bg, fg, font = Bubble.FILL, Bubble.TEXT, ("Segoe UI", 10)
        tk.Label(win, text="write a note, %s will remind you later" % cfg.PET_NAME, bg=bg, fg=fg,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w")
        row = tk.Frame(win, bg=bg)
        row.pack(fill="x", pady=(8, 6))
        entry = tk.Entry(row, width=38, font=font)
        entry.pack(side="left", fill="x", expand=True)
        lb = tk.Listbox(win, height=6, width=48, font=font, activestyle="none",
                        selectbackground=PINK, highlightthickness=0)

        def refresh():
            lb.delete(0, "end")
            for n in self.notes:
                lb.insert("end", n["text"])

        def add(_=None):
            text = " ".join(entry.get().split())[:80]
            if not text:
                return
            self.notes.append({"text": text, "added": datetime.date.today().isoformat()})
            self.save_notes()
            entry.delete(0, "end")
            refresh()
            self.react("happy")
            self.say("note_saved", force=True)

        def remove():
            for i in reversed(lb.curselection()):
                del self.notes[i]
            self.save_notes()
            refresh()

        tk.Button(row, text="Add", command=add, font=font).pack(side="left", padx=(6, 0))
        lb.pack(fill="both")
        bottom = tk.Frame(win, bg=bg)
        bottom.pack(fill="x", pady=(8, 0))
        tk.Button(bottom, text="Remove selected", command=remove, font=font).pack(side="left")
        tk.Button(bottom, text="Done", command=win.destroy, font=font).pack(side="right")
        entry.bind("<Return>", add)
        refresh()
        win.after(50, entry.focus_force)

    # ---------------- settings (also the welcome window on first run) ----------------
    def open_settings(self, welcome=False):
        if self.settings_win is not None and self.settings_win.winfo_exists():
            self.settings_win.lift()
            return
        c = cfg.current()
        win = self.settings_win = self.small_window("Welcome to %s!" % c["pet_name"] if welcome else "Settings")
        bg, fg = Bubble.FILL, Bubble.TEXT
        font, bold = ("Segoe UI", 10), ("Segoe UI", 10, "bold")
        row = [0]

        def put(widget, label=None, **grid):
            grid.setdefault("pady", 2)
            if label:
                tk.Label(win, text=label, bg=bg, fg=fg, font=font).grid(row=row[0], column=0, sticky="w", pady=2)
                widget.grid(row=row[0], column=1, sticky="w", **grid)
            else:
                widget.grid(row=row[0], column=0, columnspan=2, sticky="w", **grid)
            row[0] += 1
            return widget

        def heading(text, top=10):
            put(tk.Label(win, text=text, bg=bg, fg=fg, font=("Segoe UI", 11, "bold")), pady=(top, 2))

        def entry(value, width=24):
            e = tk.Entry(win, width=width, font=font)
            e.insert(0, value)
            return e

        def check(text, value):
            var = tk.BooleanVar(value=value)
            put(tk.Checkbutton(win, text=text, variable=var, bg=bg, fg=fg, font=font,
                               activebackground=bg, selectcolor="white"))
            return var

        if welcome:
            put(tk.Label(win, text="Hi! I'm %s, your new desktop penguin." % c["pet_name"], bg=bg, fg=fg,
                         font=("Segoe UI", 12, "bold")))
            put(tk.Label(win, text="Tell me a little about you. You can change this any time:\n"
                                   "right-click me > Settings.", bg=bg, fg=fg, font=font, justify="left"))
        heading("You", top=4)
        name = put(entry("" if welcome and c["name"] == "friend" else c["name"]), "Your name")
        pet = put(entry(c["pet_name"]), "Penguin's name")
        bday = put(entry(c["birthday"], 8), "Birthday (MM-DD)")

        heading("%s" % c["pet_name"])
        sizes = {"Tiny": 2, "Normal": 3, "Big": 4}
        size = tk.StringVar(value={v: k for k, v in sizes.items()}.get(c["pixel_size"], "Normal"))
        put(tk.OptionMenu(win, size, *sizes), "Size")
        eyes = check("Eyes follow my mouse", c["eyes_follow"])
        typing = check("Sway along when I type, nudge me when I don't", c["typing_buddy"])
        angry = check("Can get (cutely) angry with me", c["can_get_angry"])

        heading("Prayer times")
        pray = check("Remind me to pray", c["prayer_reminders"])
        custom = "Custom location"
        city_names = [x[0] for x in CITIES] + [custom]
        city = tk.StringVar(value=c["prayer_city"] if c["prayer_city"] in city_names else custom)
        city_menu = put(tk.OptionMenu(win, city, *city_names), "City")
        lat = put(entry("%.4f" % c["prayer_lat"], 10), "Latitude")
        lng = put(entry("%.4f" % c["prayer_lng"], 10), "Longitude")
        method_names = {v[0]: k for k, v in METHODS.items()}
        method = tk.StringVar(value=METHODS.get(c["prayer_method"], METHODS["mwl"])[0])
        method_menu = put(tk.OptionMenu(win, method, *method_names), "Method")
        hanafi = check("Hanafi Asr (later Asr time)", c["asr_hanafi"])
        prayer_widgets = [city_menu, lat, lng, method_menu]

        def pick_city(*_):
            for n, la, lo, meth, han in CITIES:
                if n == city.get():
                    for widget, value in ((lat, la), (lng, lo)):
                        widget.delete(0, "end")
                        widget.insert(0, "%.4f" % value)
                    method.set(METHODS[meth][0])
                    hanafi.set(han)

        def toggle_prayer(*_):
            for widget in prayer_widgets:
                widget.configure(state="normal" if pray.get() else "disabled")

        city.trace_add("write", pick_city)
        pray.trace_add("write", toggle_prayer)
        toggle_prayer()
        msg = put(tk.Label(win, text="", bg=bg, fg="#eb5a91", font=font))

        def values():
            text = bday.get().strip().replace("/", "-")
            if text:
                try:
                    text = datetime.datetime.strptime("2000-" + text, "%Y-%m-%d").strftime("%m-%d")
                except ValueError:
                    raise ValueError("birthday should look like 03-14")
            try:
                la, lo = float(lat.get()), float(lng.get())
            except ValueError:
                raise ValueError("latitude and longitude should be numbers")
            if not (-90 <= la <= 90 and -180 <= lo <= 180):
                raise ValueError("that location is off the map")
            return {"name": name.get().strip() or "friend", "pet_name": pet.get().strip() or "Pingu",
                    "birthday": text, "pixel_size": sizes[size.get()], "eyes_follow": eyes.get(),
                    "typing_buddy": typing.get(), "can_get_angry": angry.get(),
                    "prayer_reminders": pray.get(), "prayer_city": "" if city.get() == custom else city.get(),
                    "prayer_lat": la, "prayer_lng": lo, "prayer_method": method_names[method.get()],
                    "asr_hanafi": hanafi.get()}

        def save(_=None):
            try:
                new = values()
            except ValueError as err:
                msg.config(text=str(err))
                return
            cfg.save(new)
            win.destroy()
            self.say("settings_saved", force=True)
            self.root.after(900, self.restart)

        def close():
            if welcome:
                cfg.save({})                        # don't ask again next time
            win.destroy()

        buttons = put(tk.Frame(win, bg=bg), pady=(10, 0))
        tk.Button(buttons, text="Let's go!" if welcome else "Save", command=save, font=bold).pack(side="left")
        tk.Button(buttons, text="Not now" if welcome else "Cancel", command=close,
                  font=font).pack(side="left", padx=(8, 0))
        win.protocol("WM_DELETE_WINDOW", close)
        win.bind("<Return>", save)
        win.after(50, name.focus_force)

    def restart(self):
        """Start a fresh Pingu (to pick up new settings) and close this one."""
        release_instance()
        try:
            subprocess.Popen(relaunch_args(), cwd=PROJECT_DIR)
        except OSError:
            traceback.print_exc()
        self.root.destroy()

    def connect_claude(self):
        run_connect_dialog(parent=self.root)
