#!/usr/bin/env python3
"""Makes the panels of a civilization (T554) from its approved design (content/art/<race>/hud-panels):
the pictures of art/concepts/ui/hud/assets/panels/<race>/ with the shades of panels-<race>.css already on them.

Run from anywhere: python3 content/ui/make_panel_art.py dwarves
Writes content/ui/art/panels/<race>/: the panels and rims at twice the size they have on a screen of 1920x1080, the
buttons and other boxes at that size. Each takes the place of the
plain picture of the same name while a player of that race plays; what is missing stays plain. The output is deterministic.
"""
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
X, Y = 0, 1

# A shade: where it runs, and its stops (part of the way, colour, opacity)
SHADES = {
    "slab": [(Y, [(0, "141110", .55), (.3, "141110", .45), (1, "141110", .65)])],
    "menu": [(Y, [(0, "141110", .74), (1, "141110", .80)])],  # words lie right on it, not in a well
    "top": [(Y, [(0, "141110", .55), (1, "141110", .69)])],
    "hero_plate": [(X, [(.42, "0f0d0c", .86), (.72, "0f0d0c", .50)])],
    "army": [(X, [(.45, "0f0d0c", .85), (.78, "0f0d0c", .55)])],
    "well": [(X, [(.45, "0f0d0c", .88), (.75, "0f0d0c", .50)])],
    "frieze": [(Y, [(.5, "0d0b0a", .25), (1, "0d0b0a", .70)])],
    "sheet": [(Y, [(.6, "0d0b0a", 0), (1, "0d0b0a", .50)]), (X, [(.30, "120f0e", .76), (.46, "120f0e", .35), (.90, "120f0e", .35), (1, "120f0e", .50)])],
}
# The colours of its metal and leather: line, bright line, buttons (middle, edge), chosen (middle, edge), behind a face (middle, edge)
METAL = {"dwarves": dict(line="6b552f", card="7a6236", bright="d9ab55", button=("2b2620", "0f0d0c"), hover=("453b2c", "1a1613"),
                         on=("6b4f20", "2a1e0c"), face=("6a6052", "1a1613")),
         "humans": dict(line="7d6a42", card="8d784c", bright="e6c47c", button=("2a2e36", "0e1014"), hover=("414a5a", "171a20"),
                        on=("7a5f2a", "2e230f"), face=("7d7869", "1c1c1c")),
         "orcs": dict(line="6a5236", card="806544", bright="e0bd84", button=("31251b", "120d0a"), hover=("4d3a28", "1d150f"),
                      on=("74451f", "2a160b"), face=("6b5b49", "1a1411"))}

# The hero of a civilization, from the front of its approved concept; without one, the Dwarf stands in
HERO = {"humans": "content/art/humans/human-hero/concept/character/v001/character-front.png",
        "orcs": "content/art/orcs/orc-hero/concept/character/v001/character-front.png"}
# Where he stands in that picture when something beside him, as a banner, makes it wider: the middle of his body, and the
# left, top and side of the square with his face, as parts of the width of the picture. GAPS: white that he closes in, by pixel.
STANDS = {"orcs": (.440, (.312, .112, .248))}
GAPS = {"orcs": ((1272, 642), (678, 912), (960, 1794, 200), (576, 1806, 200), (780, 1842, 200), (540, 1872, 200))}  # 200: with the shadow on the floor
PAINT = {"orcs": ((1200, 230, 1540, 640), (820, 460, 990, 540), (720, 540, 1090, 1330), (1090, 640, 1240, 800))}  # white that is paint, ring, tusks and the shine of the plates; what is as white elsewhere is paper seen through mail, ears and cloth
SHADE = {"orcs": ((985, 1790, 1001, 1790, 1002, 1833, 1036, 1857, 1058, 1859, 1066, 1880, 1067, 1902, 1077, 1914, 1085, 1935, 985, 1935), (1280, 1885, 1312, 1885, 1313, 1912, 1320, 1935, 1280, 1935))}  # shapes: the shadow of the floor left beside a boot and the pole
# How bright the stone stays under the words: that of the Humans is pale, and the poles of the Orcs lie under small letters
LIGHT = {"humans": .80, "orcs": .85}


def rgb(code):
    return tuple(int(code[i:i + 2], 16) for i in (0, 2, 4))


def shaded(image, shades):
    """The picture with its shades, as the browser lays them on."""
    image = image.convert("RGBA")
    for way, stops in shades:
        long = image.size[way]
        line = Image.new("RGBA", (long, 1) if way == X else (1, long))
        pixels = []
        for i in range(long):
            t = (i + .5) / long
            before = max([s for s in stops if s[0] <= t], default=stops[0], key=lambda s: s[0])
            after = min([s for s in stops if s[0] >= t], default=stops[-1], key=lambda s: s[0])
            part = 0 if after[0] <= before[0] else (t - before[0]) / (after[0] - before[0])
            pixels.append(rgb(before[1]) + (round(255 * (before[2] + (after[2] - before[2]) * part)),))
        line.putdata(pixels)
        image.alpha_composite(line.resize(image.size, Image.NEAREST))
    return image.convert("RGB")


def radial(w, h, inner, outer, centre=(.5, .4), reach=.62):
    a, b = rgb(inner), rgb(outer)
    image = Image.new("RGBA", (w, h))
    image.putdata([tuple(round(p + (q - p) * min(1, (((x + .5) / w - centre[0]) ** 2 + ((y + .5) / h - centre[1]) ** 2) ** .5 / reach)) for p, q in zip(a, b)) + (255,)
                   for y in range(h) for x in range(w)])
    return image


def lined(image, *lines):
    """Lines around a box, from its edge inwards: (colour or None, pixels)."""
    draw, at = ImageDraw.Draw(image), 0
    for colour, wide in lines:
        if colour:
            draw.rectangle((at, at, image.width - 1 - at, image.height - 1 - at), outline=rgb(colour) + (255,), width=wide)
        at += wide
    return image


def figure(path, middle=None, whole=False, gaps=(), paint=(), shade=()):
    """A figure cut from the white it is drawn on; middle: the part of the width that comes to the middle; whole: as large as the picture."""
    picture = Image.open(path).convert("RGB")
    marked, (w, h) = picture.copy(), picture.size
    for corner in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1), (w // 2, h - 12), *gaps):
        ImageDraw.floodfill(marked, corner[:2], (255, 0, 255), thresh=corner[2] if len(corner) > 2 else 60)
    if paint:
        paper = ImageChops.darker(ImageChops.darker(*picture.split()[:2]), picture.split()[2]).point(lambda v: 255 if v > 238 else 0)
        for box in paint:
            paper.paste(0, box)
        marked.paste((255, 0, 255), mask=paper)
    for shape in shade:
        ImageDraw.Draw(marked).polygon(shape, fill=(255, 0, 255))
    mask = ImageChops.difference(marked, Image.new("RGB", marked.size, (255, 0, 255))).convert("L").point(lambda v: 255 if v else 0)
    picture.putalpha(mask.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.8)))
    if whole:
        return picture
    left, top, right, bottom = mask.getbbox()
    if middle:
        half = max(middle * w - left, right - middle * w)
        left, right = round(middle * w - half), round(middle * w + half)  # beyond the picture it is empty
    return picture.crop((left, top, right, bottom))


def main(race):
    cut = ROOT / "art/concepts/ui/hud/assets/panels" / race
    out = Path(__file__).resolve().parent / "art/panels" / race
    out.mkdir(parents=True, exist_ok=True)
    metal = METAL[race]
    def source(name):
        image = Image.open(cut / name)
        return image.point(lambda v: round(v * LIGHT[race])) if race in LIGHT and name.endswith(".jpg") else image

    jpg = lambda image, name: image.save(out / f"{name}.jpg", quality=93, subsampling=0, optimize=True)  # noqa: E731
    png = lambda image, name: image.save(out / f"{name}.png", optimize=True)  # noqa: E731

    slab = source("slab.jpg")
    jpg(shaded(slab, SHADES["slab"]), "slab")
    jpg(shaded(slab, SHADES["menu"]), "menu")
    jpg(shaded(slab.crop((0, 240, slab.width, 324)), SHADES["top"]), "top")  # 42 high
    jpg(shaded(source("hero.jpg"), SHADES["hero_plate"]), "hero_plate")
    jpg(shaded(source("army.jpg"), SHADES["army"]), "army")
    well = shaded(source("well.jpg"), SHADES["well"]).convert("RGBA")
    jpg(lined(well, (metal["line"], 2)).convert("RGB"), "well")
    frieze = shaded(source("frieze.jpg"), SHADES["frieze"])
    ImageDraw.Draw(frieze).rectangle((0, frieze.height - 4, frieze.width, frieze.height), fill=rgb(metal["line"]))
    jpg(frieze, "frieze")
    jpg(shaded(source("game-sheet.jpg"), SHADES["sheet"]), "sheet")  # narrower than in the design, for the game has no bag (T543)

    frame = source("frame.png").convert("RGBA")
    png(frame.resize((240, 240), Image.LANCZOS), "rim")  # its corners are 30 on the screen
    png(frame.resize((144, 144), Image.LANCZOS), "rim_top")  # and 18 around the bars at the top
    png(source("plaque.png").convert("RGBA").resize((300, 46), Image.LANCZOS), "tab_on")

    w, h = 62, 56  # an order
    png(lined(Image.new("RGBA", (48, 48), (13, 11, 10, 199)), (metal["line"], 1)), "panel")
    png(lined(radial(w, h, *metal["button"]), ("000000", 1), (metal["line"], 1), ("000000", 1)), "command")
    png(lined(radial(w, h, *metal["hover"]), ("000000", 1), (metal["bright"], 1), ("000000", 1)), "command_hover")
    png(lined(radial(w, h, *reversed(metal["button"])), ("000000", 1), (metal["bright"], 1), ("000000", 1)), "command_pressed")
    png(lined(radial(w, h, *metal["on"]), (metal["bright"], 2)), "command_on")
    png(lined(Image.new("RGBA", (w, h), (13, 11, 10, 115)), ("000000", 1)), "command_none")
    png(lined(radial(w, h, *metal["button"]), (metal["line"], 1)), "counter")
    png(lined(Image.new("RGBA", (48, 48)), ("000000", 1), (metal["card"], 1)), "card")
    png(lined(Image.new("RGBA", (48, 48)), (metal["bright"], 2)), "card_hover")
    behind = radial(256, 256, *metal["face"], centre=(.5, .3), reach=.62)
    png(behind, "card_back")
    if race in HERO:
        whole = figure(ROOT / HERO[race], STANDS.get(race, (None,))[0], gaps=GAPS.get(race, ()), paint=PAINT.get(race, ()), shade=SHADE.get(race, ()))
        whole.resize((round(whole.width * 1240 / whole.height), 1240), Image.LANCZOS).save(out / "body.png", optimize=True)
        side = round(whole.width * .72)
        bust = whole.crop(((whole.width - side) // 2, 0, (whole.width - side) // 2 + side, side))
        if race in STANDS:
            bust = figure(ROOT / HERO[race], whole=True, gaps=GAPS.get(race, ()), paint=PAINT.get(race, ()), shade=SHADE.get(race, ()))
            x, y, side = (round(v * bust.width) for v in STANDS[race][1])
            bust = bust.crop((x, y, x + side, y + side))
        bust = bust.resize((244, 244), Image.LANCZOS)
        behind.alpha_composite(bust, (6, 12))
    else:
        behind.alpha_composite(Image.open(ROOT / "art/concepts/ui/hud/assets/dwarf-lord.png").convert("RGBA").resize((256, 256), Image.LANCZOS))
    png(behind, "hero")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "dwarves")
