"""Pomodoro timer: its own draggable pill on the screen, so the penguin stays free."""

import math
import time
import tkinter as tk
import tkinter.font as tkfont

from . import config as cfg
from .art import KEY
from .winapi import make_transparent_window, work_area


class Pomodoro:
    FOCUS_BG, BREAK_BG, PAUSE_BG = "#ff8cb4", "#a8f0c8", "#d8c6ff"
    LINE = "#6b3a5e"

    def __init__(self, pen):
        self.pen = pen
        self.win = make_transparent_window(pen.root, "Penguin Pal timer")
        self.font = tkfont.Font(family="Segoe UI", size=11, weight="bold")
        self.W = self.font.measure("focus #88  88:88") + 34
        self.H = self.font.metrics("linespace") + 14
        self.canvas = tk.Canvas(self.win, width=self.W, height=self.H, bg=KEY, highlightthickness=0, bd=0)
        self.canvas.pack()
        self.win.withdraw()
        self.running = False
        self.phase = "focus"
        self.end = 0.0
        self.paused_left = None       # seconds left when paused (None = not paused)
        self.count = 0                # focus blocks finished this run
        self.pos = None
        self.canvas.bind("<ButtonPress-1>", self.on_down)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_up)
        self.canvas.bind("<Button-3>", self.on_menu)
        self.menu = tk.Menu(self.win, tearoff=0)
        self.menu.add_command(label="Pause / resume", command=self.toggle_pause)
        self.menu.add_command(label="Skip to next", command=self.switch)
        self.menu.add_command(label="Stop pomodoro", command=pen.stop_pomo)

    # --- control ---
    def start(self):
        self.running = True
        self.phase = "focus"
        self.count = 0
        self.paused_left = None
        self.end = time.time() + cfg.POMO_FOCUS_MIN * 60
        if self.pos is None:
            l, t, r, b = work_area(self.pen.root)
            self.pos = (r - self.W - 16, b - self.H - 12)
        self.win.geometry("%dx%d+%d+%d" % (self.W, self.H, self.pos[0], self.pos[1]))
        self.win.deiconify()
        self.draw()
        self.win.after(250, self.tick)

    def stop(self):
        self.running = False
        self.win.withdraw()

    def in_focus(self):
        return self.running and self.phase == "focus" and self.paused_left is None

    def left(self):
        if self.paused_left is not None:
            return self.paused_left
        return max(0.0, self.end - time.time())

    def toggle_pause(self):
        if not self.running:
            return
        if self.paused_left is None:
            self.paused_left = self.left()
        else:
            self.end = time.time() + self.paused_left
            self.paused_left = None
        self.draw()

    def switch(self):
        if not self.running:
            return
        if self.phase == "focus":
            self.count += 1
            self.phase, minutes = "break", cfg.POMO_BREAK_MIN
        else:
            self.phase, minutes = "focus", cfg.POMO_FOCUS_MIN
        self.paused_left = None
        self.end = time.time() + minutes * 60
        self.draw()
        self.pen.on_pomo(self.phase)

    def tick(self):
        if not self.running:
            return
        try:
            if self.paused_left is None and time.time() >= self.end:
                self.switch()
            self.draw()
            self.win.attributes("-topmost", True)
        except tk.TclError:
            return
        self.win.after(250, self.tick)

    # --- drawing: a rounded pill ---
    def pill(self, x1, y1, x2, y2, color):
        c, r = self.canvas, (y2 - y1) / 2
        c.create_oval(x1, y1, x1 + 2 * r, y2, fill=color, outline="")
        c.create_oval(x2 - 2 * r, y1, x2, y2, fill=color, outline="")
        c.create_rectangle(x1 + r, y1, x2 - r, y2, fill=color, outline="")

    def draw(self):
        c = self.canvas
        c.delete("all")
        secs = int(math.ceil(self.left()))
        if self.paused_left is not None:
            bg, label = self.PAUSE_BG, "paused"
        elif self.phase == "focus":
            bg, label = self.FOCUS_BG, "focus #%d" % (self.count + 1)
        else:
            bg, label = self.BREAK_BG, "break"
        self.pill(0, 0, self.W, self.H, self.LINE)
        self.pill(3, 3, self.W - 3, self.H - 3, bg)
        c.create_text(self.W / 2, self.H / 2, text="%s  %d:%02d" % (label, secs // 60, secs % 60),
                      font=self.font, fill=self.LINE)

    # --- mouse: click = pause, drag = move, right-click = menu ---
    def on_down(self, e):
        self.press = (e.x_root, e.y_root, self.win.winfo_x(), self.win.winfo_y())
        self.moved = False

    def on_drag(self, e):
        dx, dy = e.x_root - self.press[0], e.y_root - self.press[1]
        if abs(dx) + abs(dy) > 3:
            self.moved = True
        if self.moved:
            self.pos = (self.press[2] + dx, self.press[3] + dy)
            self.win.geometry("+%d+%d" % self.pos)

    def on_up(self, e):
        if not self.moved:
            self.toggle_pause()

    def on_menu(self, e):
        try:
            self.menu.tk_popup(e.x_root, e.y_root)
        finally:
            self.menu.grab_release()
