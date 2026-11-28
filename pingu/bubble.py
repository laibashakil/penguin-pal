"""The speech bubble: its own little see-through window that follows Pingu."""

import tkinter as tk
import tkinter.font as tkfont

from .art import KEY
from .winapi import make_transparent_window


class Bubble:
    FILL, LINE, TEXT = "#fff0f7", "#6b3a5e", "#6b3a5e"

    def __init__(self, root, unit):
        self.u = max(2, unit - 1)
        self.win = make_transparent_window(root, "Penguin Pal bubble")
        self.canvas = tk.Canvas(self.win, bg=KEY, highlightthickness=0, bd=0)
        self.canvas.pack()
        self.font = tkfont.Font(family="Segoe UI", size=10, weight="bold")
        self.win.withdraw()
        self.visible = False
        self.ticks = 0
        self.w = self.h = 0

    def show(self, text, ticks=None):
        u, c = self.u, self.canvas
        c.delete("all")
        text = " ".join(text.split())          # always one line, never wraps
        tid = c.create_text(0, 0, text=text, font=self.font, anchor="nw")
        x1, y1, x2, y2 = c.bbox(tid)
        c.delete(tid)
        tw, th = x2 - x1, y2 - y1
        cw = (tw + 10 * u) // u + 3
        ch = (th + 5 * u) // u + 3
        cells = {}
        for j in range(ch):
            for i in range(cw):
                if (i in (0, cw - 1)) and (j in (0, ch - 1)):
                    continue
                cells[(i, j)] = "f"
        mid = cw // 2
        outlined = dict(cells)
        for (i, j) in cells:
            for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if (i + di, j + dj) not in cells:
                    outlined[(i, j)] = "o"
                    break
        # little tail pointing down at the penguin
        for i in (mid - 1, mid, mid + 1):
            outlined[(i, ch - 1)] = "f"
        outlined[(mid - 2, ch)] = "o"
        for i in (mid - 1, mid, mid + 1):
            outlined[(i, ch)] = "f"
        outlined[(mid + 2, ch)] = "o"
        outlined[(mid - 1, ch + 1)] = "o"; outlined[(mid, ch + 1)] = "f"; outlined[(mid + 1, ch + 1)] = "o"
        outlined[(mid, ch + 2)] = "o"
        self.w, self.h = cw * u, (ch + 3) * u
        c.config(width=self.w, height=self.h)
        for (i, j), k in outlined.items():
            c.create_rectangle(i * u, j * u, i * u + u, j * u + u,
                               fill=self.LINE if k == "o" else self.FILL, outline="")
        c.create_text(self.w // 2, (ch * u) // 2, text=text, font=self.font, fill=self.TEXT)
        self.ticks = ticks or (75 + len(text) * 3)
        if not self.visible:
            self.win.deiconify()
            self.visible = True
        self.win.lift()

    def hide(self):
        if self.visible:
            self.win.withdraw()
            self.visible = False

    def follow(self, cx, head_y, area):
        if not self.visible:
            return
        self.ticks -= 1
        if self.ticks <= 0:
            self.hide()
            return
        x = int(min(max(cx - self.w / 2, area[0]), area[2] - self.w))
        y = int(max(head_y - self.h, area[1]))
        self.win.geometry("%dx%d+%d+%d" % (self.w, self.h, x, y))
