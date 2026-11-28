"""Render the README images from Pingu's real pixel art.

    pip install pillow        # only needed for this script, not for Pingu
    python tools/make_assets.py

Writes docs/images/hero.gif, moods.png and gifts.png.
"""
import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from pingu import art  # noqa: E402

OUT = os.path.join(ROOT, "docs", "images")
BG = (253, 246, 251)
TEXT = (107, 58, 94)
BUBBLE = (255, 240, 247)


def hexrgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def font(size, bold=True):
    for name in (("segoeuib.ttf", "arialbd.ttf") if bold else ("segoeui.ttf", "arial.ttf")):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def render(frame, overlays=(), hop=0, shake=0, flip=False, scale=6):
    """One penguin tile: frame + little pictures, as an RGBA image."""
    img = Image.new("RGBA", (art.GRID_W, art.GRID_H), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(art.FRAMES[frame]):
        row = row[::-1] if flip else row
        for x, ch in enumerate(row):
            yy, xx = y + art.OFF_Y - hop, x + art.OFF_X + shake
            if ch != "." and 0 <= yy < art.GRID_H and 0 <= xx < art.GRID_W:
                px[xx, yy] = hexrgb(art.PALETTE[ch]) + (255,)
    for pic, x0, y0, colors in overlays:
        for j, row in enumerate(pic):
            for i, ch in enumerate(row):
                if ch != "." and 0 <= y0 + j < art.GRID_H and 0 <= x0 + i < art.GRID_W:
                    c = colors.get(ch) if colors else art.PARTICLE_COLORS[ch]
                    px[x0 + i, y0 + j] = hexrgb(c) + (255,)
    return img.resize((art.GRID_W * scale, art.GRID_H * scale), Image.NEAREST)


def spark(x, y, color, big=True):
    return ([".s.", "sws", ".s."] if big else ["w"], x - 1, y - 1, {"s": color, "w": "#ffffff"})


def bubble(draw, text, cx, bottom):
    f = font(22)
    w = draw.textlength(text, font=f)
    x0, x1 = cx - w / 2 - 18, cx + w / 2 + 18
    y0, y1 = bottom - 52, bottom - 8
    draw.rounded_rectangle((x0, y0, x1, y1), radius=10, fill=BUBBLE, outline=TEXT, width=3)
    draw.polygon([(cx - 10, y1 - 2), (cx + 10, y1 - 2), (cx, y1 + 12)], fill=BUBBLE)
    draw.line([(cx - 10, y1), (cx, y1 + 12), (cx + 10, y1)], fill=TEXT, width=3)
    draw.text((cx, (y0 + y1) / 2), text, fill=TEXT, font=f, anchor="mm")


def hero():
    random.seed(7)
    W, H = 560, 380
    scenes = []
    G = art.GRID_W

    def scene(text, n, make):
        scenes.append((text, [make(i) for i in range(n)]))

    scene("hi! i'm Pingu!", 14, lambda i: render("wave1" if (i // 3) % 2 else "wave2"))
    trail = []

    def walk(i):
        trail.append([random.randint(2, 10), 37 + random.randint(-2, 1), random.choice(art.SPARK_COLORS), 7])
        for t in trail:
            t[1] -= 0.4
            t[3] -= 1
        trail[:] = [t for t in trail if t[3] > 0]
        return render("walk1" if (i // 3) % 2 else "walk2", [spark(int(x), int(y), c, life > 3) for x, y, c, life in trail])
    scene("*waddle waddle*", 14, walk)
    hearts = []

    def pet(i):
        if i % 3 == 0:
            hearts.append([random.randint(6, G - 10), 22.0])
        for h in hearts:
            h[1] -= 1.2
        return render("happy", [(art.HEART, int(x), int(y), None) for x, y in hearts if y > 0],
                      hop=int(abs(math.sin(i / 2)) * 2))
    scene("head pats!! <3", 16, pet)
    scene("hehehe stop!!", 16, lambda i: render("happy" if (i // 2) % 2 else "blink", hop=int(abs(math.sin(i)) * 2),
                                                shake=1 if i % 2 else -1,
                                                overlays=[spark(random.randint(4, G - 4), random.randint(8, 30),
                                                                random.choice(art.SPARK_COLORS)) for _ in range(2)]))
    steam = []

    def angry(i):
        if i % 2 == 0:
            side = random.choice((-1, 1))
            steam.append([20 + side * random.randint(8, 11), 16.0, side * 0.3])
        for s in steam:
            s[1] -= 0.8
            s[0] += s[2]
        pics = [(["ss", "ss"], int(x), int(y), {"s": art.STEAM}) for x, y, _ in steam if y > 2]
        pics.append((art.ANGER_MARK, art.OFF_X + 23, art.OFF_Y + 4 - (i // 3) % 2, None))
        return render("angry", pics, hop=(i // 3) % 2, shake=1 if (i // 3) % 2 else -1)
    scene("STOP POKING ME!!", 16, angry)
    scene("hmph.", 10, lambda i: render("back"))
    scene("...ok fine. i forgive you <3", 14, lambda i: render("happy", [(art.HEART, 8 + i, 18 - i, None),
                                                                        (art.HEART, 26 - i // 2, 20 - i, None)]))

    def eat(i):
        if i < 8:
            return render("talk", [(art.STRAWBERRY, G // 2 - 3, i * 2, None)])
        return render("eat" if (i // 2) % 2 else "happy")
    scene("nom nom nom", 16, eat)
    scene("goodnight <3", 14, lambda i: render("sleep1" if (i // 6) % 2 else "sleep2",
                                               [(art.BLANKET, art.OFF_X + 4, art.OFF_Y + 27, None)]))

    frames = []
    for text, tiles in scenes:
        for tile in tiles:
            canvas = Image.new("RGB", (W, H), BG)
            canvas.paste(tile, ((W - tile.width) // 2, H - tile.height + 6), tile)
            bubble(ImageDraw.Draw(canvas), text, W // 2, H - tile.height + 6 + 40)
            frames.append(canvas.convert("P", palette=Image.ADAPTIVE, colors=64))
    path = os.path.join(OUT, "hero.gif")
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=110, loop=0, optimize=True)
    return path


def sheet(name, tiles, cols):
    """A grid of labelled tiles."""
    tw, th, label_h, pad = art.GRID_W * 4, art.GRID_H * 4, 34, 18
    rows = (len(tiles) + cols - 1) // cols
    W = cols * (tw + pad) + pad
    H = rows * (th + label_h + pad) + pad
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    f = font(18, bold=False)
    for k, (label, tile) in enumerate(tiles):
        x = pad + (k % cols) * (tw + pad)
        y = pad + (k // cols) * (th + label_h + pad)
        d.rounded_rectangle((x - 6, y - 6, x + tw + 6, y + th + label_h), radius=14, fill=(255, 255, 255))
        img.paste(tile, (x, y), tile)
        d.text((x + tw / 2, y + th + label_h / 2 - 4), label, fill=TEXT, font=f, anchor="mm")
    path = os.path.join(OUT, name)
    img.save(path, optimize=True)
    return path


def moods():
    G = art.GRID_W
    shifted = art.shift_eyes(art.FRAMES["idle"], 1, -1)
    art.FRAMES["_look"] = shifted
    hat = (art.HAT, art.OFF_X + art.BOW_CENTER["happy"] - 3, art.OFF_Y, None)
    tiles = [
        ("hello", render("wave1", scale=4)),
        ("looking at you", render("_look", scale=4)),
        ("petted", render("happy", [(art.HEART, 6, 10, None), (art.HEART, 26, 14, None)], scale=4)),
        ("cuddling", render("blink", [(art.HEART, 28, 8, None)], scale=4)),
        ("lonely", render("sad", scale=4)),
        ("angry", render("angry", [(art.ANGER_MARK, art.OFF_X + 23, art.OFF_Y + 4, None)], scale=4)),
        ("sulking", render("back", scale=4)),
        ("coding with Claude", render("type1", [(art.LAPTOP, art.OFF_X + 8, art.OFF_Y + 24, None)], scale=4)),
        ("good morning", render("yawn", scale=4)),
        ("asleep", render("sleep1", [(art.BLANKET, art.OFF_X + 4, art.OFF_Y + 27, None)], scale=4)),
        ("birthday", render("happy", [hat], scale=4)),
        ("typing buddy", render("happy", [(art.NOTE, 4, 14, None), (art.NOTE, G - 9, 10, None)], scale=4)),
    ]
    del art.FRAMES["_look"]
    return sheet("moods.png", tiles, 6)


def gifts():
    tiles = []
    for name, pic, _, _ in art.GIFTS:
        tiles.append((name, render("happy", [(pic, art.OFF_X + 16 - len(pic[0]) // 2, art.OFF_Y + 22, None)], scale=4)))
    return sheet("gifts.png", tiles, 8)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for p in (hero(), moods(), gifts()):
        print("wrote", os.path.relpath(p, ROOT), "%.0f KB" % (os.path.getsize(p) / 1024))
