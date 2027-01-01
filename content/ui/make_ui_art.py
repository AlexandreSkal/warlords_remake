#!/usr/bin/env python3
"""Draws the art of the match HUD (T543), after the design the owner approved (content/art/ui/match-hud, VE02):
iron plates with cut corners and a brass line, square buttons, cards, tabs, icons, and the hero, who wears the
picture of the Dwarf Lord as in the match. Our own drawing; no WBC2 bitmap is read.

Run from anywhere: python3 content/ui/make_ui_art.py
Writes content/ui/art/*.png, which the Unreal game loads. The output is deterministic.
"""
import math
from pathlib import Path

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent / "art"
CUT = Path(__file__).resolve().parents[2] / "art/concepts/ui/hud/assets"  # pictures cut out of approved art
SS = 4  # Supersampling: draw large, scale down for smooth edges

GOLD_LIGHT = (255, 226, 140)
GOLD = (222, 168, 72)
GOLD_DARK = (128, 82, 26)
PALE = (232, 224, 204)
BRASS = (201, 154, 74)
LINE = (224, 180, 92)
WELL = (12, 13, 15)


def rgb(code):
    return tuple(int(code[i:i + 2], 16) for i in (0, 2, 4))


def canvas(w, h):
    return Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))


def save(image, name):
    w, h = image.size[0] // SS, image.size[1] // SS
    image.resize((w, h), Image.LANCZOS).save(OUT / name, optimize=True)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(len(a)))


def gradient(w, h, stops):
    """Down the picture; stops: (part of the height, colour with or without opacity)."""
    image = Image.new("RGBA", (w, h))
    draw = ImageDraw.Draw(image)
    for y in range(h):
        t = y / max(1, h - 1)
        for (t0, a), (t1, b) in zip(stops, stops[1:]):
            if t0 <= t <= t1:
                colour = lerp(a, b, (t - t0) / (t1 - t0))
                draw.line([(0, y), (w, y)], fill=colour if len(colour) == 4 else colour + (255,))
                break
    return image


def radial(size, inner, outer, centre, reach):
    small = Image.new("RGBA", (size, size))
    small.putdata([lerp(inner, outer, min(1.0, math.hypot(x / size - centre[0], y / size - centre[1]) / reach)) + (255,)
                   for y in range(size) for x in range(size)])
    return small


def chamfer(w, h, cut, inset=0, bottom=True):
    """A box with cut corners."""
    a, b, x1, y1 = inset, inset + cut, w - inset, h - inset
    points = [(a, b), (b, a), (x1 - cut, a), (x1, b)]
    points += [(x1, y1 - cut), (x1 - cut, y1), (b, y1), (a, y1 - cut)] if bottom else [(x1, y1), (a, y1)]
    return [(x * SS, y * SS) for x, y in points]


def shape(size, points, fill):
    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).polygon(points, fill=255)
    image = Image.new("RGBA", size, (0, 0, 0, 0))
    image.paste(fill, (0, 0), mask)
    return image


def frame():
    """The iron plate behind every part of the screen (margins 16)."""
    size = 64
    s = size * SS
    image = shape((s, s), chamfer(size, size, 12), gradient(s, s, [(0, rgb("b08a45")), (.4, rgb("7d6030")), (1, rgb("5b4727"))]))
    image.alpha_composite(shape((s, s), chamfer(size, size, 11, 2),
                                gradient(s, s, [(0, rgb("292c30")), (.35, rgb("1c1e21")), (1, rgb("151619"))])))
    save(image, "frame.png")


def tabs():
    """The dark strip at the top of a page, inside its plate (margins 14)."""
    size = 48
    save(shape((size * SS, size * SS), chamfer(size, size, 11, 0, False), Image.new("RGBA", (size * SS, size * SS), WELL + (255,))), "tabs.png")
    image = canvas(32, 32)
    ImageDraw.Draw(image).rectangle((0, 0, 32 * SS, 32 * SS), fill=rgb("292c30"))
    ImageDraw.Draw(image).rectangle((0, 0, 32 * SS, 2 * SS), fill=LINE)
    save(image, "tab_on.png")


def box(name, w, h, fill, line, width=1, light=None):
    """A square-cornered box with a line around it."""
    image = fill if isinstance(fill, Image.Image) else Image.new("RGBA", (w * SS, h * SS), fill)
    draw = ImageDraw.Draw(image)
    if light:
        draw.rectangle((SS, SS, (w - 1) * SS, 2 * SS), fill=light)
    draw.rectangle((0, 0, w * SS - 1, h * SS - 1), outline=line, width=width * SS)
    save(image, name + ".png")


def boxes():
    """Wells, buttons and cards (margins 6)."""
    w = h = 48
    slab = lambda top, bottom: gradient(w * SS, h * SS, [(0, rgb(top)), (1, rgb(bottom))])  # noqa: E731
    box("panel", w, h, WELL + (255,), (0, 0, 0))
    box("command", w, h, slab("34383d", "202327"), rgb("4d4537"), light=(82, 85, 88))
    box("command_hover", w, h, slab("484d53", "2c3035"), rgb("a8823a"), light=(100, 104, 108))
    box("command_pressed", w, h, slab("202327", "34383d"), rgb("a8823a"))
    box("command_on", w, h, slab("5a4421", "33270f"), LINE, 2)
    box("command_none", w, h, WELL + (128,), rgb("2b2a27"))
    box("counter", w, h, slab("2e3237", "1d2024"), rgb("6d5630"), light=(66, 69, 73))
    box("card", w, h, (0, 0, 0, 0), rgb("57482c"))
    box("card_hover", w, h, (0, 0, 0, 0), LINE, 2)
    radial(128, rgb("56616d"), rgb("1b2026"), (.5, .3), .75).save(OUT / "card_back.png", optimize=True)
    gradient(8, 64, [(0, (8, 9, 11, 0)), (.45, (8, 9, 11, 232)), (1, (8, 9, 11, 232))]).save(OUT / "fade.png", optimize=True)


def toast():
    """Behind the news: dark in the middle, nothing at its ends."""
    image = Image.new("RGBA", (256, 8))
    image.putdata([WELL + (int(208 * min(1, x / 46, (255 - x) / 46)),) for _ in range(8) for x in range(256)])
    image.save(OUT / "toast.png", optimize=True)


def level():
    image = canvas(32, 40)
    ImageDraw.Draw(image).polygon([(x * SS, y * SS) for x, y in ((0, 0), (32, 0), (32, 30), (16, 40), (0, 30))], fill=rgb("2f5fa8"))
    save(image, "level.png")


def hero():
    """The bust in the corner and the figure of the hero sheet."""
    bust = radial(256, rgb("56616d"), rgb("1b2026"), (.5, .3), .75)
    bust.alpha_composite(Image.open(CUT / "dwarf-lord.png").convert("RGBA").resize((256, 256), Image.LANCZOS))
    bust.save(OUT / "hero.png", optimize=True)
    body = Image.open(CUT / "body.png").convert("RGBA")
    body.resize((round(body.width * 620 / body.height), 620), Image.LANCZOS).save(OUT / "body.png", optimize=True)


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
        d.line((a[0] * S, a[1] * S, b[0] * S, b[1] * S), fill=PALE, width=4 * S)
    for x0, y0, x1, y1 in [(6, 30, 18, 42), (30, 30, 42, 42)]:
        d.line((x0 * S, y0 * S, x1 * S, y1 * S), fill=PALE, width=3 * S)


def shield(d, S):
    d.polygon([(12 * S, 8 * S), (36 * S, 8 * S), (36 * S, 26 * S), (24 * S, 42 * S), (12 * S, 26 * S)], fill=PALE)
    d.polygon([(17 * S, 13 * S), (31 * S, 13 * S), (31 * S, 25 * S), (24 * S, 34 * S), (17 * S, 25 * S)], fill=BRASS)


def patrol(d, S):
    d.arc((8 * S, 8 * S, 40 * S, 40 * S), 200, 340, fill=PALE, width=4 * S)
    d.arc((8 * S, 8 * S, 40 * S, 40 * S), 20, 160, fill=PALE, width=4 * S)
    d.polygon([(36 * S, 10 * S), (42 * S, 20 * S), (32 * S, 20 * S)], fill=PALE)
    d.polygon([(12 * S, 38 * S), (6 * S, 28 * S), (16 * S, 28 * S)], fill=PALE)


def formation(d, S):
    for x in (12, 24, 36):
        for y in (16, 32):
            d.ellipse(((x - 4) * S, (y - 4) * S, (x + 4) * S, (y + 4) * S), fill=PALE)


# What each formation looks like from above, its front at the top: fighters gold, those behind them pale.
FORMS = {
    "Block": ([(x, y) for y in (30, 46) for x in (24, 40, 56, 72)], [(x, 62) for x in (24, 40, 56, 72)]),
    "Line": ([(x, 40) for x in range(13, 90, 14)], [(x, 56) for x in range(13, 90, 14)]),
    "WideLine": ([(x, 42) for x in range(6, 95, 12)], [(x, 58) for x in (36, 48, 60)]),
    "Column": ([(x, y) for y in (12, 27, 42) for x in (40, 56)], [(x, y) for y in (57, 72, 87) for x in (40, 56)]),
    "SingleFile": ([(48, y) for y in (10, 25, 40)], [(48, y) for y in (55, 70, 85)]),
    "Wedge": ([(48, 20), (34, 36), (48, 36), (62, 36)], [(x, 52) for x in (20, 34, 48, 62, 76)]),
    "Skirmish": ([(x, 26) for x in (14, 40, 66)] + [(x, 48) for x in (28, 54, 80)], [(x, 70) for x in (14, 40, 66)]),
    "DefensiveCircle": ([(48 + 34 * math.sin(i * math.pi / 5), 48 - 34 * math.cos(i * math.pi / 5)) for i in range(10)],
                        [(41, 48), (55, 48)]),
    "TwoFlanks": ([(x, y) for y in (30, 45, 60) for x in (10, 24, 72, 86)], [(41, 56), (55, 56)]),
}


def forms():
    for name, (front, behind) in FORMS.items():
        image = canvas(96, 96)
        d = ImageDraw.Draw(image)
        for spots, colour in ((front, GOLD_LIGHT), (behind, PALE)):
            for x, y in spots:
                d.ellipse(((x - 5) * SS, (y - 5) * SS, (x + 5) * SS, (y + 5) * SS), fill=colour)
        save(image, "icon_form-" + name + ".png")


def castle(d, S):
    d.rectangle((10 * S, 20 * S, 38 * S, 40 * S), fill=PALE)
    for x in (10, 18, 26, 34):
        d.rectangle((x * S, 14 * S, (x + 4) * S, 20 * S), fill=PALE)
    d.rectangle((20 * S, 28 * S, 28 * S, 40 * S), fill=BRASS)


def wall(d, S):
    for row, y in enumerate((14, 24, 34)):
        for x in range(4 + (row % 2) * 6, 44, 12):
            d.rectangle((x * S, y * S, (x + 10) * S, (y + 8) * S), fill=PALE)


def hammer(d, S):
    d.line((14 * S, 40 * S, 30 * S, 18 * S), fill=PALE, width=5 * S)
    d.polygon([(22 * S, 8 * S), (40 * S, 20 * S), (34 * S, 28 * S), (16 * S, 16 * S)], fill=PALE)


def flag(d, S):
    d.line((14 * S, 6 * S, 14 * S, 42 * S), fill=PALE, width=4 * S)
    d.polygon([(16 * S, 8 * S), (40 * S, 14 * S), (16 * S, 24 * S)], fill=BRASS)
    d.line([(16 * S, 8 * S), (40 * S, 14 * S), (16 * S, 24 * S)], fill=PALE, width=2 * S)


def star(d, S):
    points = []
    for i in range(10):
        r = 18 if i % 2 == 0 else 8
        a = math.radians(-90 + i * 36)
        points.append(((24 + r * math.cos(a)) * S, (24 + r * math.sin(a)) * S))
    d.polygon(points, fill=PALE)


def helmet(d, S):
    d.chord((10 * S, 8 * S, 38 * S, 40 * S), 180, 360, fill=PALE)
    d.rectangle((10 * S, 24 * S, 38 * S, 40 * S), fill=PALE)
    d.rectangle((16 * S, 26 * S, 32 * S, 30 * S), fill=BRASS)
    d.rectangle((22 * S, 30 * S, 26 * S, 40 * S), fill=BRASS)


def arrow_up(d, S):
    d.polygon([(24 * S, 6 * S), (40 * S, 24 * S), (30 * S, 24 * S), (30 * S, 42 * S), (18 * S, 42 * S),
               (18 * S, 24 * S), (8 * S, 24 * S)], fill=PALE)


def lock(d, S):
    d.arc((14 * S, 6 * S, 34 * S, 28 * S), 180, 360, fill=PALE, width=4 * S)
    d.line((14 * S, 17 * S, 14 * S, 22 * S), fill=PALE, width=4 * S)
    d.line((34 * S, 17 * S, 34 * S, 22 * S), fill=PALE, width=4 * S)
    d.rectangle((10 * S, 20 * S, 38 * S, 42 * S), fill=PALE)
    d.ellipse((21 * S, 26 * S, 27 * S, 32 * S), fill=BRASS)


def chest(d, S):
    d.pieslice((8 * S, 8 * S, 40 * S, 36 * S), 180, 360, fill=PALE)
    d.rectangle((8 * S, 25 * S, 40 * S, 41 * S), fill=PALE)
    d.rectangle((20 * S, 20 * S, 28 * S, 31 * S), fill=BRASS)


def door(d, S):
    d.rectangle((8 * S, 8 * S, 26 * S, 42 * S), outline=PALE, width=4 * S)
    d.line((22 * S, 25 * S, 42 * S, 25 * S), fill=PALE, width=4 * S)
    d.polygon([(42 * S, 25 * S), (34 * S, 17 * S), (34 * S, 33 * S)], fill=PALE)


def pick(d, S):
    d.line((14 * S, 42 * S, 30 * S, 14 * S), fill=PALE, width=4 * S)
    d.arc((8 * S, 4 * S, 44 * S, 30 * S), 190, 350, fill=PALE, width=5 * S)


def skull(d, S):
    d.ellipse((10 * S, 6 * S, 38 * S, 32 * S), fill=PALE)
    d.rectangle((16 * S, 28 * S, 32 * S, 40 * S), fill=PALE)
    for x in (17, 31):
        d.ellipse(((x - 4) * S, 14 * S, (x + 4) * S, 22 * S), fill=BRASS)


def scales(d, S):
    d.line((24 * S, 8 * S, 24 * S, 40 * S), fill=PALE, width=3 * S)
    d.line((8 * S, 14 * S, 40 * S, 14 * S), fill=PALE, width=3 * S)
    for x in (12, 36):
        d.chord(((x - 8) * S, 18 * S, (x + 8) * S, 34 * S), 0, 180, fill=PALE)
    d.rectangle((16 * S, 38 * S, 32 * S, 42 * S), fill=PALE)


def turn(d, S):
    d.arc((8 * S, 8 * S, 40 * S, 40 * S), 30, 320, fill=PALE, width=5 * S)
    d.polygon([(40 * S, 4 * S), (42 * S, 20 * S), (28 * S, 14 * S)], fill=PALE)


def cross(d, S):
    d.line((12 * S, 12 * S, 36 * S, 36 * S), fill=PALE, width=6 * S)
    d.line((36 * S, 12 * S, 12 * S, 36 * S), fill=PALE, width=6 * S)


def aggressive(d, S):
    d.polygon([(24 * S, 4 * S), (42 * S, 24 * S), (24 * S, 44 * S), (6 * S, 24 * S)], fill=(120, 26, 18))
    d.polygon([(24 * S, 10 * S), (36 * S, 24 * S), (24 * S, 38 * S), (12 * S, 24 * S)], fill=(238, 84, 60))


def defensive(d, S):
    d.polygon([(24 * S, 4 * S), (42 * S, 24 * S), (24 * S, 44 * S), (6 * S, 24 * S)], fill=(22, 50, 110))
    d.polygon([(24 * S, 10 * S), (36 * S, 24 * S), (24 * S, 38 * S), (12 * S, 24 * S)], fill=(94, 156, 240))


def attitudes(d, S):
    for x, y in ((24, 12), (12, 32), (36, 32)):
        d.polygon([(x * S, (y - 9) * S), ((x + 9) * S, y * S), (x * S, (y + 9) * S), ((x - 9) * S, y * S)], fill=PALE)


def person(d, S):
    d.ellipse((16 * S, 6 * S, 32 * S, 22 * S), fill=PALE)
    d.pieslice((8 * S, 24 * S, 40 * S, 58 * S), 180, 360, fill=PALE)


def ring(d, S):
    """How far the hero converts: him in the middle of it."""
    d.ellipse((4 * S, 10 * S, 44 * S, 42 * S), outline=GOLD_LIGHT, width=3 * S)
    d.ellipse((20 * S, 11 * S, 28 * S, 19 * S), fill=PALE)
    d.pieslice((15 * S, 20 * S, 33 * S, 42 * S), 180, 360, fill=PALE)


def sun(d, S):
    d.ellipse((15 * S, 15 * S, 33 * S, 33 * S), fill=GOLD_LIGHT)
    for i in range(8):
        a = math.radians(i * 45)
        d.line([((24 + r * math.cos(a)) * S, (24 + r * math.sin(a)) * S) for r in (13, 20)], fill=GOLD_LIGHT, width=3 * S)


def moon(d, S):
    d.ellipse((8 * S, 8 * S, 40 * S, 40 * S), fill=(190, 210, 240))
    d.ellipse((17 * S, 4 * S, 45 * S, 32 * S), fill=(0, 0, 0, 0))


def coins_cycle(d, S):
    d.ellipse((6 * S, 10 * S, 24 * S, 28 * S), fill=PALE)
    d.ellipse((24 * S, 20 * S, 42 * S, 38 * S), fill=PALE)
    d.line((14 * S, 34 * S, 24 * S, 42 * S), fill=PALE, width=3 * S)
    d.line((34 * S, 14 * S, 24 * S, 6 * S), fill=PALE, width=3 * S)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    frame()
    tabs()
    boxes()
    toast()
    level()
    hero()
    for name, painter in [("gold", coin), ("metal", ingot), ("stone", rock), ("crystal", crystal), ("army", army),
                          ("attack", swords), ("guard", shield), ("patrol", patrol), ("formation", formation),
                          ("build", castle), ("walls", wall), ("repair", hammer), ("convert", flag),
                          ("spells", star), ("produce", helmet), ("upgrade", arrow_up), ("lock", lock),
                          ("unload", door), ("mine", pick), ("destroy", skull), ("trade", scales), ("turn", turn),
                          ("cancel", cross), ("pair", coins_cycle), ("aggressive", aggressive), ("defensive", defensive),
                          ("attitudes", attitudes), ("sheet", person), ("items", chest), ("radius", ring), ("day", sun), ("night", moon)]:
        icon(name, painter)
    forms()


if __name__ == "__main__":
    main()
