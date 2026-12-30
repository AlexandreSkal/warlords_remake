# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "pillow", "scipy"]
# ///
"""The war map of Etheria (T644): the drawn map fitted to the provinces, and the castle and the troop of each race cut out.

    uv run art/models/world/etheria/war.py ~/Projects/warlords-media/world/etheria/war

The folder holds the three pictures from Tripo Studio: warmap.png, castles.png (on magenta) and troops.png (transparent).
Writes content/world/etheria/war/: map.jpg, castle-<race>.webp and troop-<race>.webp.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.interpolate import RBFInterpolator

content = Path(__file__).resolve().parents[4] / "content/world/etheria"
races = ["dark-dwarves", "barbarians", "dwarves", "high-elves", "fey", "minotaurs", "orcs", "humans",
         "dark-elves", "undead", "daemons", "wood-elves"]          # the order in both sheets, four in a row

# Where the picture drew a place, and where the provinces have it.
drawn_true = """
170,250 205,250|190,180 225,180|200,150 253,148|248,98 268,130|300,75 330,110|348,85 365,118|430,103 440,135|500,120 500,152
550,82 575,152|605,60 620,147|650,62 655,130|700,65 695,104|750,68 745,100|830,72 835,110|890,75 893,124|915,70 915,108
950,63 945,124|1000,65 962,133|1060,128 1040,155|1120,116 1118,142|1180,130 1170,152|1242,147 1236,170|1208,85 1202,112
1235,72 1220,101|1280,72 1258,103|1297,110 1280,138|1335,160 1318,165|1350,205 1332,205|1385,260 1360,260|1395,320 1385,325
150,290 194,290|130,350 180,350|140,400 165,400|130,450 158,450|125,500 150,500|105,540 128,540|95,580 120,580|80,620 108,620
80,680 102,680|60,730 82,730|50,800 65,800|45,850 58,850|40,900 47,900|25,960 32,960
290,560 298,560|290,600 300,600|295,640 315,640|300,680 312,680|288,720 302,720|298,755 300,758
288,478 302,490|330,472 340,485|372,480 382,487|370,508 382,518|302,527 318,537|350,540 350,547|415,545 430,552|445,570 460,580
470,630 477,637|340,680 352,683|320,610 325,620|345,580 350,585|400,655 405,665
295,450 310,463|350,445 355,460|390,430 395,440|440,395 440,408|400,800 410,805|355,850 363,850|370,885 385,900|355,960 360,970
300,990 300,1008|415,787 423,785|220,1005 232,1008|195,1038 195,1040|412,742 420,740
250,400 250,400|400,300 400,300|600,300 600,300|750,330 750,330|900,300 900,300|1100,300 1100,300|1250,300 1250,300|540,400 540,400
600,480 600,480|740,470 740,470|900,440 900,440|480,600 480,600|700,680 700,680|560,750 560,750|650,770 650,770|1050,500 1050,500
1430,430 1430,430|1450,620 1450,620|1510,820 1510,820|1480,1060 1480,1060|1240,930 1240,930|1200,990 1200,990|920,980 920,980
780,800 780,800|1050,770 1050,770|850,1040 850,1040|390,1090 390,1090|620,890 620,890|420,910 420,910|1100,600 1100,600|200,800 200,800
"""


def fit(picture):
    high, wide = picture.shape[:2]
    pairs = [[tuple(map(float, at.split(","))) for at in pair.split()] for pair in drawn_true.replace("\n", "|").split("|") if pair]
    pairs += [[(x, y)] * 2 for x in np.linspace(0, wide - 1, 9) for y in (0, high - 1)]
    pairs += [[(x, y)] * 2 for y in np.linspace(0, high - 1, 9)[1:-1] for x in (0, wide - 1)]
    drawn, true = (np.array([pair[i] for pair in pairs]) for i in (0, 1))
    back = RBFInterpolator(true, drawn - true, kernel="linear", smoothing=1.0)
    ys, xs = np.mgrid[0:high, 0:wide]
    few = np.stack([xs[::8, ::8], ys[::8, ::8]], -1).reshape(-1, 2)
    moved = back(few).reshape(*xs[::8, ::8].shape, 2)
    moved = np.stack([nd.zoom(nd.gaussian_filter(moved[..., i], 1.2), 8, order=1)[:high, :wide] for i in (0, 1)], -1)
    return np.stack([nd.map_coordinates(picture[..., c], [ys + moved[..., 1], xs + moved[..., 0]], order=3, mode="nearest")
                     for c in range(3)], -1)


def noise(shape, size, rng):
    field = nd.gaussian_filter(rng.standard_normal(shape), size)
    return field / field.std()


def outer_coast(picture, land):
    """The picture ends its land elsewhere in the north and west: that sea is drawn again from the provinces, as rings of ink."""
    high, wide = land.shape
    rng = np.random.default_rng(644)
    ys, xs = np.mgrid[0:high, 0:wide]
    away, within = nd.distance_transform_edt(~land), nd.distance_transform_edt(land)
    part = (ys < 185) | ((xs < 235) & (ys < 1000)) | ((xs > 1230) & (ys < 330))
    part = nd.gaussian_filter(part.astype(float), 8)
    table = nd.gaussian_filter(picture.max(-1), 3) < 95
    table = nd.binary_opening(table, iterations=6) & (away > 12)
    # Paper as it is farther out, without what the picture drew near the coast.
    clean = (~land & (away > 62) & ~table & (nd.distance_transform_edt(~table) > 8)).astype(float)
    paper = np.stack([nd.gaussian_filter(picture[..., c] * clean, 45) for c in range(3)], -1) / (nd.gaussian_filter(clean, 45)[..., None] + 1e-4)
    paper *= (1 + 0.035 * noise(land.shape, 9, rng) + 0.03 * noise(land.shape, 1.2, rng))[..., None]
    wash = np.exp(-(away / 17) ** 2) * (0.8 + 0.1 * noise(land.shape, 6, rng))
    sea = paper * (1 - wash[..., None]) + np.array([112, 126, 122]) * wash[..., None]
    wave = away + 1.3 * noise(land.shape, 7, rng)
    broken = nd.gaussian_filter(rng.standard_normal(land.shape), 5)
    broken = np.clip(broken / broken.std() + 1.1, 0, 1)
    for ring, ink in ((7, 0.5), (13, 0.42), (20, 0.34), (28, 0.24), (37, 0.15)):
        line = np.exp(-((wave - ring) / 0.8) ** 2) * ink * broken
        sea = sea * (1 - line[..., None]) + np.array([58, 50, 40]) * line[..., None]
    cover = part * ~land * np.clip((66 - away) / 14, 0, 1) * ~table
    picture = picture * (1 - cover[..., None]) + sea * cover[..., None]
    # Land that the picture had as sea takes the colour of the land beside it.
    blue = land & (part > 0.5) & (within < 30) & (nd.gaussian_filter(picture[..., 0] - picture[..., 2], 2) < 12) & (picture.mean(-1) < 150)
    blue = nd.binary_dilation(nd.binary_opening(blue, iterations=2), iterations=5) & land
    good = (land & ~blue).astype(float)
    near = np.stack([nd.gaussian_filter(picture[..., c] * good, 12) for c in range(3)], -1) / (nd.gaussian_filter(good, 12)[..., None] + 1e-4)
    soft = (nd.gaussian_filter(blue.astype(float), 2) * land)[..., None]
    picture = picture * (1 - soft) + near * (1 + 0.05 * noise(land.shape, 1.5, rng))[..., None] * soft
    coast = np.exp(-((np.where(land, within, away) - 0.5) / 1.3) ** 2) * part * 0.85
    return picture * (1 - coast[..., None]) + np.array([40, 32, 24]) * coast[..., None]


def cells(sheet):
    """Each figure whole, also where it reaches into the cell beside it: the parts that touch, given to the nearest cell."""
    alpha = sheet[..., 3] > 40
    parts, count = nd.label(alpha, structure=np.ones((3, 3)))
    sizes = nd.sum(alpha, parts, range(1, count + 1))
    middles = nd.center_of_mass(alpha, parts, range(1, count + 1))
    owner = np.full(count + 1, -1)
    for i, ((y, x), size) in enumerate(zip(middles, sizes), 1):
        if size > 12:
            owner[i] = min(2, int(y // (sheet.shape[0] / 3))) * 4 + min(3, int(x // (sheet.shape[1] / 4)))
    for number, race in enumerate(races):
        mine = nd.binary_dilation(owner[parts] == number, iterations=2)
        cut = sheet.copy()
        cut[..., 3] = np.where(mine, cut[..., 3], 0)
        ys, xs = np.nonzero(cut[..., 3] > 8)
        yield race, Image.fromarray(cut[ys.min():ys.max() + 1, xs.min():xs.max() + 1])


def without_magenta(picture):
    red, green, blue = (picture[..., i].astype(float) for i in range(3))
    spill = np.clip(np.minimum(red, blue) - green, 0, 255)
    alpha = np.clip((225 - spill) / 110, 0, 1)
    ground = nd.binary_dilation(alpha < 0.02, iterations=3) | (spill > 105)          # pink paint of a figure has less and stays
    alpha = np.where(ground, alpha, 1)
    safe = np.maximum(alpha, 0.05)[..., None]
    colour = np.clip((picture - np.array([255, 0, 255]) * (1 - alpha[..., None])) / safe, 0, 255)
    extra = np.clip(np.minimum(colour[..., 0], colour[..., 2]) - colour[..., 1], 0, 255) * ground
    colour[..., 0] -= extra
    colour[..., 2] -= extra
    return np.dstack([colour, alpha * 255]).round().astype(np.uint8)


def main(folder):
    out = content / "war"
    out.mkdir(exist_ok=True)
    picture = np.asarray(Image.open(folder / "warmap.png").convert("RGB")).astype(float)
    regions = Image.open(content / "regions.png").convert("RGB").getchannel(0).resize(picture.shape[1::-1], Image.NEAREST)
    fitted = outer_coast(fit(picture), nd.binary_opening(np.asarray(regions) != 255))
    Image.fromarray(fitted.clip(0, 255).astype(np.uint8)).save(out / "map.jpg", quality=92)
    for kind, sheet in (("castle", without_magenta(np.asarray(Image.open(folder / "castles.png").convert("RGB")))),
                        ("troop", np.asarray(Image.open(folder / "troops.png").convert("RGBA")))):
        for race, cut in cells(sheet):
            cut.thumbnail((300, 300), Image.LANCZOS)
            cut.save(out / f"{kind}-{race}.webp", quality=88, method=4)


if __name__ == "__main__":
    main(Path(sys.argv[1]).expanduser())
