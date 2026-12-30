# /// script
# dependencies = ["numpy", "scipy", "pillow"]
# ///
"""Draw the provinces over a picture of the world from above: uv run chart.py <folder> <picture from above> <campaign.json> <out.jpg>

Old provinces have white names, new ones gold; dashed lines are sea routes. Colours and thick borders are the realms: whose land it is.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd

sys.path.insert(0, str(Path(__file__).parent))
from world import load_plan

COLOURS = {"Undead": (150, 190, 255), "High Elves": (120, 235, 215), "Minotaurs": (235, 130, 40), "Dark Dwarves": (120, 100, 90),
           "Fey": (230, 90, 220), "Barbarians": (240, 200, 60), "Dark Elves": (130, 70, 200), "Wood Elves": (40, 170, 70), "Humans": (70, 120, 240),
           "Orcs": (190, 70, 40), "Dwarves": (170, 150, 190), "Daemons": (225, 25, 25), None: (225, 225, 225)}

SIZE = 3072
FONT = Path(__file__).parents[4] / "content/ui/fonts"

CASTLES = {"Undead": "Bane's Citadel", "High Elves": "Lunarion", "Minotaurs": "Ohtar", "Dark Dwarves": "Khaz-Tor", "Fey": "Firewoods", "Barbarians": "Daros",
           "Dark Elves": "Yrm", "Wood Elves": "Silvermyr", "Humans": "Siria", "Orcs": "Kor", "Dwarves": "Drak-Dum", "Daemons": "Sundered Isle"}


def main(folder, picture, campaign, out):
    plan = load_plan()
    province = np.load(folder / "terrain.npz")["province"]
    image = np.asarray(Image.open(picture).convert("RGB").resize((SIZE, SIZE), Image.LANCZOS), np.float32) * 0.86
    land = province != 255
    realm, tint = np.full(256, -1), np.zeros((256, 3), np.float32)
    for number, item in enumerate(plan["realms"]):
        mine = item["provinces"] + [100 + i for i, place in enumerate(plan["provinces"]) if place["realm"] == item["id"]]
        realm[mine], tint[mine] = number, COLOURS[item["race"]]
    image[land] = image[land] * 0.72 + tint[province[land]] * 0.28

    def borders(area):
        edge = np.zeros(province.shape, bool)
        for axis in (0, 1):
            edge |= (area != np.roll(area, 1, axis)) & land & np.roll(land, 1, axis)
        return edge
    thin, thick = borders(province), borders(realm[province])
    image[nd.binary_dilation(thin, iterations=2)] *= 0.45
    image[nd.binary_dilation(thick, iterations=7)] = (20, 18, 18)
    image[nd.binary_dilation(thick, iterations=3)] = (245, 240, 225)
    canvas = Image.fromarray(image.clip(0, 255).astype(np.uint8))
    pen = ImageDraw.Draw(canvas)
    names = {row["id"]: row["name"] for row in json.loads(campaign.read_text())}
    names |= {100 + i: place["name"] for i, place in enumerate(plan["provinces"])}
    places = {}
    for number in names:
        mine = province == number
        depth = nd.distance_transform_edt(mine[::4, ::4])
        y, x = np.unravel_index(depth.argmax(), depth.shape)
        places[number] = (int(x) * 4, int(y) * 4)
    ids = {name: number for number, name in names.items()}
    for a, b in plan["sea_routes"]:
        start, end = np.array(places[ids[a]]), np.array(places[ids[b]])
        steps = max(2, int(np.hypot(*(end - start)) / 26))
        for i in range(0, steps, 2):
            pen.line([tuple(start + (end - start) * i / steps), tuple(start + (end - start) * (i + 1) / steps)], fill=(240, 240, 240), width=5)
    font_file = next(iter(sorted(FONT.glob("*.ttf")) + sorted(FONT.glob("*.otf"))))
    for number, (x, y) in places.items():
        fresh = number >= 100
        font = ImageFont.truetype(str(font_file), 30)
        words = names[number].split()
        text = "\n".join([" ".join(words[:-1]), words[-1]]) if len(names[number]) > 10 and len(words) > 1 else names[number]
        pen.multiline_text((x, y), text, font=font, anchor="mm", align="center", spacing=2, stroke_width=4,
                           stroke_fill=(12, 12, 14), fill=(255, 214, 110) if fresh else (245, 245, 240))
    for race, castle in CASTLES.items():              # a castle mark in the colour of its race
        x, y = places[ids[castle]]
        pen.rectangle([x - 17, y - 64, x + 17, y - 34], fill=COLOURS[race], outline=(12, 12, 14), width=4)
        for tower in (-17, -4, 9):
            pen.rectangle([x + tower - 2, y - 76, x + tower + 9, y - 58], fill=COLOURS[race], outline=(12, 12, 14), width=3)
    canvas.save(out, quality=90)


if __name__ == "__main__":
    main(*(Path(item).resolve() for item in sys.argv[1:5]))
