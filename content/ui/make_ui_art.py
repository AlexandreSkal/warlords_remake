#!/usr/bin/env python3
"""Draws the Classic UI art (T120): ornate gold and brown frames, round
command buttons, gems, card slots, resource and command icons, and a hero
portrait, in the style of WBC2 but our own. No WBC2 bitmap is read.

Run from anywhere: python3 content/ui/make_ui_art.py
Writes content/ui/art/*.png, which the Unreal game loads. The output is deterministic.
"""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

OUT = Path(__file__).resolve().parent / "art"
SS = 4  # Supersampling: draw large, scale down for smooth edges

GOLD_LIGHT = (255, 226, 140)
GOLD = (222, 168, 72)
GOLD_DARK = (128, 82, 26)
BROWN = (120, 52, 18)
BROWN_DARK = (58, 24, 8)
EMBER = (196, 92, 28)
INK = (52, 22, 6)


def canvas(w, h):
    return Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))


def save(image, name):
    w, h = image.size[0] // SS, image.size[1] // SS
    image.resize((w, h), Image.LANCZOS).save(OUT / name, optimize=True)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(len(a)))


def vertical_gradient(w, h, top, bottom):
    image = Image.new("RGBA", (w, h))
    draw = ImageDraw.Draw(image)
    for y in range(h):
        draw.line([(0, y), (w, y)], fill=lerp(top, bottom, y / max(1, h - 1)) + (255,))
    return image


def radial(size, inner, outer, centre=(0.5, 0.5)):
    image = Image.new("RGBA", (size, size))
    px = image.load()
    cx, cy = size * centre[0], size * centre[1]
    for y in range(size):
        for x in range(size):
            t = min(1.0, math.hypot(x - cx, y - cy) / (size * 0.62))
            px[x, y] = lerp(inner, outer, t) + (255,)
    return image


def mottle(image, amount, seed):
    """Leather-like noise over the opaque pixels."""
    rng = random.Random(seed)
    noise = Image.new("L", (image.size[0] // 8 + 1, image.size[1] // 8 + 1))
    noise.putdata([rng.randint(0, 255) for _ in range(noise.size[0] * noise.size[1])])
    noise = noise.resize(image.size, Image.BICUBIC).filter(ImageFilter.GaussianBlur(SS * 2))
    dark = Image.new("RGBA", image.size, (0, 0, 0, 255))
    mask = noise.point(lambda v: int(v * amount))
    shaded = Image.composite(dark, image, mask)
    shaded.putalpha(image.getchannel("A"))
    return shaded


def gold_ring(draw, box, width, radius):
    """A bevelled gold rim: dark outside, light ridge, dark inside."""
    x0, y0, x1, y1 = box
    steps = [(GOLD_DARK, 0), (GOLD, 0.2), (GOLD_LIGHT, 0.45), (GOLD, 0.7), (GOLD_DARK, 0.9)]
    for colour, t in steps:
        inset = int(width * t)
        draw.rounded_rectangle((x0 + inset, y0 + inset, x1 - inset, y1 - inset), radius=max(1, radius - inset),
                               outline=colour, width=max(1, int(width * 0.3)))


def frame():
    """Ornate 9-patch frame: gold rim, brown leather body, corner studs (margins 32)."""
    size = 128
    image = canvas(size, size)
    body = vertical_gradient(size * SS, size * SS, (150, 66, 22), (96, 40, 12))
    mask = Image.new("L", image.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((2 * SS, 2 * SS, (size - 2) * SS, (size - 2) * SS), radius=18 * SS, fill=255)
    image.paste(mottle(body, 0.35, 7), (0, 0), mask)
    draw = ImageDraw.Draw(image)
    gold_ring(draw, (2 * SS, 2 * SS, (size - 2) * SS, (size - 2) * SS), 12 * SS, 18 * SS)
    # Inner dark groove with a thin gold line, like the WBC2 panel edge.
    draw.rounded_rectangle((20 * SS, 20 * SS, (size - 20) * SS, (size - 20) * SS), radius=8 * SS,
                           outline=BROWN_DARK, width=3 * SS)
    draw.rounded_rectangle((23 * SS, 23 * SS, (size - 23) * SS, (size - 23) * SS), radius=6 * SS,
                           outline=GOLD_DARK, width=SS)
    for cx, cy in [(10, 10), (size - 10, 10), (10, size - 10), (size - 10, size - 10)]:
        stud(draw, cx * SS, cy * SS, 7 * SS)
    save(image, "frame.png")


def stud(draw, cx, cy, r):
    draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=GOLD_DARK)
    draw.ellipse((cx - r * 0.75, cy - r * 0.75, cx + r * 0.6, cy + r * 0.6), fill=GOLD)
    draw.ellipse((cx - r * 0.5, cy - r * 0.5, cx, cy), fill=GOLD_LIGHT)


def panel():
    """Black inset panel with a thin bronze rim (margins 10)."""
    size = 48
    image = canvas(size, size)
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((0, 0, size * SS - 1, size * SS - 1), radius=8 * SS, fill=(10, 6, 4, 245))
    draw.rounded_rectangle((SS, SS, (size - 1) * SS, (size - 1) * SS), radius=7 * SS, outline=GOLD_DARK, width=2 * SS)
    draw.rounded_rectangle((3 * SS, 3 * SS, (size - 3) * SS, (size - 3) * SS), radius=5 * SS, outline=(70, 40, 14), width=SS)
    save(image, "panel.png")


def counter():
    """Top bar slot for a counter or the message bar (margins 12)."""
    w, h = 64, 40
    image = canvas(w, h)
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((0, 0, w * SS - 1, h * SS - 1), radius=8 * SS, fill=(22, 12, 6, 225))
    draw.rounded_rectangle((SS, SS, (w - 1) * SS, (h - 1) * SS), radius=7 * SS, outline=GOLD_DARK, width=2 * SS)
    draw.line((10 * SS, 3 * SS, (w - 10) * SS, 3 * SS), fill=(160, 110, 40, 160), width=SS)
    save(image, "counter.png")


def round_button(name, fill_in, fill_out, rim_light):
    size = 96
    image = canvas(size, size)
    s = size * SS
    disc = radial(s, fill_in, fill_out, (0.4, 0.35))
    mask = Image.new("L", (s, s), 0)
    ImageDraw.Draw(mask).ellipse((10 * SS, 10 * SS, s - 10 * SS, s - 10 * SS), fill=255)
    image.paste(disc, (0, 0), mask)
    draw = ImageDraw.Draw(image)
    # Gold rim, bevelled.
    for inset, colour, width in [(1, GOLD_DARK, 6), (3, GOLD, 4), (5, rim_light, 2), (8, GOLD_DARK, 2)]:
        draw.ellipse((inset * SS, inset * SS, s - inset * SS, s - inset * SS), outline=colour, width=width * SS)
    # Four small studs on the rim, as on WBC2's button grid joints.
    for angle in (45, 135, 225, 315):
        cx = s / 2 + math.cos(math.radians(angle)) * (s / 2 - 5 * SS)
        cy = s / 2 + math.sin(math.radians(angle)) * (s / 2 - 5 * SS)
        stud(draw, cx, cy, 4 * SS)
    # Highlight.
    glare = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    ImageDraw.Draw(glare).ellipse((26 * SS, 16 * SS, 60 * SS, 36 * SS), fill=(255, 255, 255, 46))
    image.alpha_composite(glare.filter(ImageFilter.GaussianBlur(3 * SS)))
    save(image, name)


def gem(name, light, mid, dark):
    size = 48
    image = canvas(size, size)
    s = size * SS
    draw = ImageDraw.Draw(image)
    draw.ellipse((SS, SS, s - SS, s - SS), fill=GOLD_DARK)
    draw.ellipse((3 * SS, 3 * SS, s - 3 * SS, s - 3 * SS), fill=GOLD)
    body = radial(s, light, dark, (0.38, 0.32))
    mask = Image.new("L", (s, s), 0)
    ImageDraw.Draw(mask).ellipse((7 * SS, 7 * SS, s - 7 * SS, s - 7 * SS), fill=255)
    image.paste(body, (0, 0), mask)
    # Facets.
    c = s / 2
    for angle in range(0, 360, 60):
        x = c + math.cos(math.radians(angle)) * (s / 2 - 8 * SS)
        y = c + math.sin(math.radians(angle)) * (s / 2 - 8 * SS)
        draw.line((c, c, x, y), fill=mid + (90,), width=SS)
    draw.ellipse((14 * SS, 12 * SS, 22 * SS, 19 * SS), fill=(255, 255, 255, 200))
    save(image, name)


def card(name, rim):
    size = 96
    image = canvas(size, size)
    s = size * SS
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, s - 1, s - 1), fill=(8, 6, 6, 250))
    draw.rectangle((SS, SS, s - SS, s - SS), outline=rim, width=3 * SS)
    draw.rectangle((5 * SS, 5 * SS, s - 5 * SS, s - 5 * SS), outline=(60, 34, 12), width=SS)
    for cx, cy in [(6, 6), (90, 6), (6, 90), (90, 90)]:
        stud(draw, cx * SS, cy * SS, 4 * SS)
    save(image, name)


def close_button():
    size = 64
    image = canvas(size, size)
    s = size * SS
    draw = ImageDraw.Draw(image)
    draw.ellipse((SS, SS, s - SS, s - SS), fill=GOLD_DARK)
    draw.ellipse((4 * SS, 4 * SS, s - 4 * SS, s - 4 * SS), fill=GOLD)
    draw.ellipse((8 * SS, 8 * SS, s - 8 * SS, s - 8 * SS), fill=(24, 10, 6))
    for a, b in [((20, 20), (44, 44)), ((44, 20), (20, 44))]:
        draw.line((a[0] * SS, a[1] * SS, b[0] * SS, b[1] * SS), fill=(214, 34, 26), width=6 * SS)
    save(image, "close.png")


def topbar():
    """Background strip of the top bar (margins 16)."""
    w, h = 64, 48
    image = vertical_gradient(w * SS, h * SS, (70, 30, 10), (34, 14, 4))
    image = mottle(image, 0.3, 11)
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, (h - 6) * SS, w * SS, h * SS), fill=GOLD_DARK)
    draw.line((0, (h - 4) * SS, w * SS, (h - 4) * SS), fill=GOLD_LIGHT, width=SS)
    save(image, "topbar.png")


def hero_portrait():
    """A helmeted knight's head on a dusk background, our own drawing."""
    w, h = 192, 256
    image = vertical_gradient(w * SS, h * SS, (52, 70, 104), (16, 20, 34))
    draw = ImageDraw.Draw(image)
    S = SS
    # Shoulders in blue with gold trim.
    draw.pieslice((10 * S, 170 * S, 182 * S, 330 * S), 180, 360, fill=(34, 58, 120))
    draw.arc((10 * S, 170 * S, 182 * S, 330 * S), 180, 360, fill=GOLD, width=4 * S)
    # Neck and face.
    draw.rectangle((78 * S, 140 * S, 114 * S, 190 * S), fill=(196, 140, 104))
    draw.ellipse((56 * S, 66 * S, 136 * S, 176 * S), fill=(222, 170, 128))
    # Beard.
    draw.chord((58 * S, 110 * S, 134 * S, 192 * S), 0, 180, fill=(208, 176, 112))
    # Eyes and brows.
    for x in (78, 104):
        draw.ellipse(((x - 5) * S, 112 * S, (x + 5) * S, 119 * S), fill=(40, 60, 90))
        draw.line(((x - 9) * S, 104 * S, (x + 8) * S, 102 * S), fill=(150, 110, 60), width=3 * S)
    # Helmet: dome, nasal guard, gold band and crest.
    draw.chord((48 * S, 30 * S, 144 * S, 136 * S), 180, 360, fill=(170, 176, 186))
    draw.rectangle((48 * S, 80 * S, 144 * S, 92 * S), fill=GOLD)
    draw.rectangle((92 * S, 80 * S, 100 * S, 128 * S), fill=(150, 156, 166))
    draw.polygon([(96 * S, 6 * S), (108 * S, 34 * S), (84 * S, 34 * S)], fill=(190, 40, 30))
    draw.arc((48 * S, 30 * S, 144 * S, 136 * S), 190, 260, fill=(240, 244, 250), width=4 * S)
    save(image, "hero.png")


def icon(name, painter):
    size = 48
    image = canvas(size, size)
    painter(ImageDraw.Draw(image), SS)
    save(image, "icon_" + name + ".png")


def coin(d, S):
    for i, y in enumerate((30, 24, 18)):
        d.ellipse((8 * S, y * S, 36 * S, (y + 12) * S), fill=GOLD_DARK)
        d.ellipse((8 * S, (y - 2) * S, 36 * S, (y + 10) * S), fill=GOLD if i < 2 else GOLD_LIGHT)
    d.ellipse((24 * S, 8 * S, 42 * S, 26 * S), fill=GOLD_DARK)
    d.ellipse((25 * S, 9 * S, 41 * S, 25 * S), fill=GOLD_LIGHT)


def ingot(d, S):
    d.polygon([(6 * S, 34 * S), (14 * S, 20 * S), (40 * S, 20 * S), (44 * S, 34 * S)], fill=(150, 160, 176))
    d.polygon([(14 * S, 20 * S), (18 * S, 12 * S), (38 * S, 12 * S), (40 * S, 20 * S)], fill=(206, 214, 226))
    d.polygon([(6 * S, 34 * S), (44 * S, 34 * S), (44 * S, 38 * S), (6 * S, 38 * S)], fill=(96, 104, 120))


def rock(d, S):
    d.polygon([(4 * S, 40 * S), (10 * S, 18 * S), (24 * S, 8 * S), (38 * S, 14 * S), (44 * S, 40 * S)], fill=(126, 120, 110))
    d.polygon([(10 * S, 18 * S), (24 * S, 8 * S), (26 * S, 24 * S), (14 * S, 30 * S)], fill=(176, 170, 160))
    d.line((26 * S, 24 * S, 38 * S, 30 * S), fill=(80, 76, 70), width=2 * S)


def crystal(d, S):
    d.polygon([(24 * S, 4 * S), (38 * S, 18 * S), (24 * S, 44 * S), (10 * S, 18 * S)], fill=(120, 190, 255))
    d.polygon([(24 * S, 4 * S), (30 * S, 18 * S), (24 * S, 44 * S), (18 * S, 18 * S)], fill=(200, 236, 255))
    d.line((10 * S, 18 * S, 38 * S, 18 * S), fill=(70, 120, 200), width=S)


def army(d, S):
    d.polygon([(10 * S, 8 * S), (38 * S, 8 * S), (38 * S, 26 * S), (24 * S, 42 * S), (10 * S, 26 * S)], fill=(40, 70, 150))
    d.line([(10 * S, 8 * S), (38 * S, 8 * S), (38 * S, 26 * S), (24 * S, 42 * S), (10 * S, 26 * S), (10 * S, 8 * S)],
           fill=GOLD, width=3 * S)
    d.line((24 * S, 12 * S, 24 * S, 34 * S), fill=GOLD_LIGHT, width=3 * S)
    d.line((15 * S, 20 * S, 33 * S, 20 * S), fill=GOLD_LIGHT, width=3 * S)


def swords(d, S):
    for a, b in [((10, 38), (38, 10)), ((38, 38), (10, 10))]:
        d.line((a[0] * S, a[1] * S, b[0] * S, b[1] * S), fill=INK, width=4 * S)
    for x0, y0, x1, y1 in [(6, 30, 18, 42), (30, 30, 42, 42)]:
        d.line((x0 * S, y0 * S, x1 * S, y1 * S), fill=INK, width=3 * S)


def shield(d, S):
    d.polygon([(12 * S, 8 * S), (36 * S, 8 * S), (36 * S, 26 * S), (24 * S, 42 * S), (12 * S, 26 * S)], fill=INK)
    d.polygon([(17 * S, 13 * S), (31 * S, 13 * S), (31 * S, 25 * S), (24 * S, 34 * S), (17 * S, 25 * S)], fill=EMBER)


def patrol(d, S):
    d.arc((8 * S, 8 * S, 40 * S, 40 * S), 200, 340, fill=INK, width=4 * S)
    d.arc((8 * S, 8 * S, 40 * S, 40 * S), 20, 160, fill=INK, width=4 * S)
    d.polygon([(36 * S, 10 * S), (42 * S, 20 * S), (32 * S, 20 * S)], fill=INK)
    d.polygon([(12 * S, 38 * S), (6 * S, 28 * S), (16 * S, 28 * S)], fill=INK)


def formation(d, S):
    for x in (12, 24, 36):
        for y in (16, 32):
            d.ellipse(((x - 4) * S, (y - 4) * S, (x + 4) * S, (y + 4) * S), fill=INK)


def castle(d, S):
    d.rectangle((10 * S, 20 * S, 38 * S, 40 * S), fill=INK)
    for x in (10, 18, 26, 34):
        d.rectangle((x * S, 14 * S, (x + 4) * S, 20 * S), fill=INK)
    d.rectangle((20 * S, 28 * S, 28 * S, 40 * S), fill=EMBER)


def wall(d, S):
    for row, y in enumerate((14, 24, 34)):
        for x in range(4 + (row % 2) * 6, 44, 12):
            d.rectangle((x * S, y * S, (x + 10) * S, (y + 8) * S), fill=INK)


def hammer(d, S):
    d.line((14 * S, 40 * S, 30 * S, 18 * S), fill=INK, width=5 * S)
    d.polygon([(22 * S, 8 * S), (40 * S, 20 * S), (34 * S, 28 * S), (16 * S, 16 * S)], fill=INK)


def flag(d, S):
    d.line((14 * S, 6 * S, 14 * S, 42 * S), fill=INK, width=4 * S)
    d.polygon([(16 * S, 8 * S), (40 * S, 14 * S), (16 * S, 24 * S)], fill=EMBER)
    d.line([(16 * S, 8 * S), (40 * S, 14 * S), (16 * S, 24 * S)], fill=INK, width=2 * S)


def star(d, S):
    points = []
    for i in range(10):
        r = 18 if i % 2 == 0 else 8
        a = math.radians(-90 + i * 36)
        points.append(((24 + r * math.cos(a)) * S, (24 + r * math.sin(a)) * S))
    d.polygon(points, fill=INK)


def helmet(d, S):
    d.chord((10 * S, 8 * S, 38 * S, 40 * S), 180, 360, fill=INK)
    d.rectangle((10 * S, 24 * S, 38 * S, 40 * S), fill=INK)
    d.rectangle((16 * S, 26 * S, 32 * S, 30 * S), fill=EMBER)
    d.rectangle((22 * S, 30 * S, 26 * S, 40 * S), fill=EMBER)


def arrow_up(d, S):
    d.polygon([(24 * S, 6 * S), (40 * S, 24 * S), (30 * S, 24 * S), (30 * S, 42 * S), (18 * S, 42 * S),
               (18 * S, 24 * S), (8 * S, 24 * S)], fill=INK)


def lock(d, S):
    d.arc((14 * S, 6 * S, 34 * S, 28 * S), 180, 360, fill=INK, width=4 * S)
    d.line((14 * S, 17 * S, 14 * S, 22 * S), fill=INK, width=4 * S)
    d.line((34 * S, 17 * S, 34 * S, 22 * S), fill=INK, width=4 * S)
    d.rectangle((10 * S, 20 * S, 38 * S, 42 * S), fill=INK)
    d.ellipse((21 * S, 26 * S, 27 * S, 32 * S), fill=EMBER)


def door(d, S):
    d.rectangle((8 * S, 8 * S, 26 * S, 42 * S), outline=INK, width=4 * S)
    d.line((22 * S, 25 * S, 42 * S, 25 * S), fill=INK, width=4 * S)
    d.polygon([(42 * S, 25 * S), (34 * S, 17 * S), (34 * S, 33 * S)], fill=INK)


def pick(d, S):
    d.line((14 * S, 42 * S, 30 * S, 14 * S), fill=INK, width=4 * S)
    d.arc((8 * S, 4 * S, 44 * S, 30 * S), 190, 350, fill=INK, width=5 * S)


def skull(d, S):
    d.ellipse((10 * S, 6 * S, 38 * S, 32 * S), fill=INK)
    d.rectangle((16 * S, 28 * S, 32 * S, 40 * S), fill=INK)
    for x in (17, 31):
        d.ellipse(((x - 4) * S, 14 * S, (x + 4) * S, 22 * S), fill=EMBER)


def scales(d, S):
    d.line((24 * S, 8 * S, 24 * S, 40 * S), fill=INK, width=3 * S)
    d.line((8 * S, 14 * S, 40 * S, 14 * S), fill=INK, width=3 * S)
    for x in (12, 36):
        d.chord(((x - 8) * S, 18 * S, (x + 8) * S, 34 * S), 0, 180, fill=INK)
    d.rectangle((16 * S, 38 * S, 32 * S, 42 * S), fill=INK)


def turn(d, S):
    d.arc((8 * S, 8 * S, 40 * S, 40 * S), 30, 320, fill=INK, width=5 * S)
    d.polygon([(40 * S, 4 * S), (42 * S, 20 * S), (28 * S, 14 * S)], fill=INK)


def cross(d, S):
    d.line((12 * S, 12 * S, 36 * S, 36 * S), fill=INK, width=6 * S)
    d.line((36 * S, 12 * S, 12 * S, 36 * S), fill=INK, width=6 * S)


def coins_cycle(d, S):
    d.ellipse((6 * S, 10 * S, 24 * S, 28 * S), fill=INK)
    d.ellipse((24 * S, 20 * S, 42 * S, 38 * S), fill=INK)
    d.line((14 * S, 34 * S, 24 * S, 42 * S), fill=INK, width=3 * S)
    d.line((34 * S, 14 * S, 24 * S, 6 * S), fill=INK, width=3 * S)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    frame()
    panel()
    counter()
    round_button("button.png", (236, 150, 60), (150, 62, 18), GOLD_LIGHT)
    round_button("button_hover.png", (255, 190, 96), (184, 84, 26), (255, 246, 200))
    round_button("button_pressed.png", (170, 90, 30), (96, 36, 10), GOLD)
    round_button("button_disabled.png", (110, 96, 84), (60, 50, 44), (150, 140, 120))
    gem("gem_blue.png", (170, 210, 255), (60, 110, 220), (12, 28, 100))
    gem("gem_red.png", (255, 170, 160), (210, 40, 30), (90, 6, 6))
    card("card.png", GOLD_DARK)
    card("card_hover.png", GOLD_LIGHT)
    close_button()
    topbar()
    hero_portrait()
    for name, painter in [("gold", coin), ("metal", ingot), ("stone", rock), ("crystal", crystal), ("army", army),
                          ("attack", swords), ("guard", shield), ("patrol", patrol), ("formation", formation),
                          ("build", castle), ("walls", wall), ("repair", hammer), ("convert", flag),
                          ("spells", star), ("produce", helmet), ("upgrade", arrow_up), ("lock", lock),
                          ("unload", door), ("mine", pick), ("destroy", skull), ("trade", scales), ("turn", turn),
                          ("cancel", cross), ("pair", coins_cycle)]:
        icon(name, painter)


if __name__ == "__main__":
    main()
