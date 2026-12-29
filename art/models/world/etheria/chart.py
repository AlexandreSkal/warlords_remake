# /// script
# dependencies = ["numpy", "scipy", "pillow"]
# ///
"""Draw the provinces over a picture of the world from above: uv run chart.py <folder> <picture from above> <campaign.json> <out.jpg>

Old provinces have white borders and names, new ones gold; dashed lines are sea routes.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd

sys.path.insert(0, str(Path(__file__).parent))
from world import load_plan

SIZE = 3072
FONT = Path(__file__).parents[4] / "content/ui/fonts"


def main(folder, picture, campaign, out):
    plan = load_plan()
    province = np.load(folder / "terrain.npz")["province"]
    # The thin lines between the old provinces have no owner: give them to the nearest one, then draw our own.
    image = np.asarray(Image.open(picture).convert("RGB").resize((SIZE, SIZE), Image.LANCZOS), np.float32) * 0.82
    land = province != 255
    edge = np.zeros(province.shape, bool)
    for axis in (0, 1):
        other = np.roll(province, 1, axis)
        edge |= (province != other) & land & np.roll(land, 1, axis)
    new = nd.binary_dilation(edge & (nd.minimum_filter(province, 3) >= 100), iterations=2)
    old = nd.binary_dilation(edge, iterations=2) & ~new
    rim = nd.binary_dilation(edge, iterations=4) & ~new & ~old
    image[rim] *= 0.55
    image[old] = image[old] * 0.25 + np.array([235, 235, 225]) * 0.75
    image[new] = image[new] * 0.20 + np.array([245, 196, 80]) * 0.80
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
        font = ImageFont.truetype(str(font_file), 34 if fresh else 21)
        words = names[number].split()
        text = "\n".join([" ".join(words[:-1]), words[-1]]) if len(names[number]) > 10 and len(words) > 1 else names[number]
        pen.multiline_text((x, y), text, font=font, anchor="mm", align="center", spacing=2, stroke_width=4 if fresh else 3,
                           stroke_fill=(12, 12, 14), fill=(255, 214, 110) if fresh else (245, 245, 240))
    canvas.save(out, quality=90)


if __name__ == "__main__":
    main(*(Path(item).resolve() for item in sys.argv[1:5]))
