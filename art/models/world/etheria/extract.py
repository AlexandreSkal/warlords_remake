# /// script
# dependencies = ["numpy", "scipy", "pillow"]
# ///
"""Read the terrain of Etheria out of the WBC2 campaign map: uv run extract.py <reverse-engineering/extracted> <out folder>

Lays the picture flat (plane.py) and writes maps.npz: water, rivers, forest, mountains, relief and colour of the ground,
all 1536x1536 with north up. What the frame of the screen hides (the two southern corners) is our own guess: GUESSED.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

sys.path.insert(0, str(Path(__file__).parent))
import plane

N = 1536
# Behind the frame, in pixels of the flat map: where the coast is likely to go on.
GUESSED = {"land": [[(0, 1100), (90, 1230), (215, 1330), (222, 1365), (203, 1392), (150, 1425), (110, 1440), (60, 1480), (0, 1500)],
                    [(1536, 1100), (1430, 1240), (1325, 1330), (1290, 1370), (1312, 1415), (1350, 1450), (1372, 1500), (1420, 1536), (1536, 1536)]],
           "sea": [[(203, 1392), (150, 1425), (110, 1440), (60, 1480), (0, 1500), (0, 1536), (1420, 1536), (1372, 1500), (1350, 1450), (1312, 1415),
                    (1190, 1480), (330, 1480)]]}

# Traced by eye on the flat map (flat.png): boxes around the woods, and the chains with their height (1 is the highest).
WOODS = [(515, 165, 597, 228), (622, 116, 708, 192), (976, 188, 1030, 288), (1132, 163, 1262, 287), (772, 350, 820, 406),
         (650, 435, 792, 510), (810, 455, 880, 540), (508, 555, 558, 602), (245, 783, 302, 890), (133, 920, 184, 970),
         (166, 1040, 208, 1082), (551, 813, 627, 882), (870, 760, 942, 806), (885, 797, 1240, 1018), (1008, 1122, 1290, 1297),
         (798, 1260, 902, 1332)]
SARTEKS_MAZE = [(1138, 205), (1165, 176), (1200, 167), (1228, 184), (1257, 200), (1248, 240), (1212, 268), (1195, 286), (1150, 270)]
MOUNTAINS = [
    (1.0, [(190, 560), (330, 520), (400, 500), (395, 440), (430, 400), (430, 220), (540, 215), (532, 290), (520, 390), (560, 420),
           (640, 450), (650, 480), (605, 540), (520, 560), (400, 580), (370, 615), (290, 660), (220, 690), (250, 740), (245, 790),
           (240, 850), (290, 910), (315, 980), (345, 1060), (345, 1150), (350, 1190), (320, 1230), (250, 1320), (205, 1350),
           (160, 1330), (150, 1200), (150, 1100), (190, 1060), (210, 980), (170, 900), (140, 860), (140, 750), (200, 690), (200, 600)]),
    (0.95, [(635, 420), (660, 390), (760, 375), (830, 415), (900, 430), (910, 380), (920, 320), (895, 210), (960, 180), (978, 210),
            (970, 260), (985, 330), (975, 370), (1000, 420), (1008, 460), (1060, 465), (1100, 460), (1150, 480), (1270, 480),
            (1300, 440), (1360, 360), (1385, 380), (1395, 520), (1330, 550), (1260, 520), (1230, 560), (1250, 600), (1190, 640),
            (1080, 600), (1010, 570), (1000, 610), (960, 660), (920, 650), (905, 580), (980, 560), (1000, 530), (920, 520),
            (870, 450), (780, 440), (640, 445)]),
    (0.55, [(738, 180), (790, 135), (805, 160), (800, 215), (745, 222)]), (0.6, [(845, 185), (880, 122), (910, 180)]),
    (0.35, [(620, 212), (700, 212), (690, 240), (625, 235)]),
    (1.0, [(1030, 770), (1110, 720), (1140, 680), (1230, 640), (1330, 640), (1380, 690), (1370, 740), (1310, 720), (1230, 700),
           (1220, 740), (1300, 830), (1240, 850), (1280, 900), (1380, 910), (1280, 930), (1270, 960), (1385, 980), (1310, 1010),
           (1360, 1050), (1340, 1080), (1380, 1130), (1320, 1150), (1370, 1190), (1300, 1220), (1330, 1260), (1385, 1310),
           (1300, 1330), (1278, 1270), (1290, 1180), (1262, 1140), (1240, 1000), (1190, 990), (1100, 1040), (1080, 1060),
           (1000, 1090), (985, 1010), (1060, 1000), (1130, 985), (1215, 955), (1230, 900), (1170, 840), (1150, 795), (1080, 785)]),
    (0.6, [(955, 1225), (1020, 1220), (1030, 1280), (1055, 1320), (1020, 1340), (990, 1310), (950, 1365), (930, 1340), (980, 1280)]),
    (0.4, [(650, 835), (700, 830), (718, 905), (655, 915)]), (0.4, [(555, 892), (630, 885), (590, 935), (540, 950)]),
    (0.75, [(598, 930), (620, 918), (640, 940), (634, 968), (600, 972)]),
]


def blur(a, s):
    return nd.gaussian_filter(a.astype(np.float32), s)


def polygon(points):
    image = Image.new("L", (N, N))
    for shape in points:
        ImageDraw.Draw(image).polygon(shape, fill=255)
    return np.asarray(image) > 0


def drop_small(mask, size):
    label, count = nd.label(mask)
    return np.isin(label, np.flatnonzero(np.r_[0, nd.sum(mask, label, range(1, count + 1))] >= size)) & mask


def flat(picture, order=3):
    v, u = (np.mgrid[0:N, 0:N] + 0.5) / N
    x, y = plane.to_pixel(u, v)
    return np.stack([nd.map_coordinates(picture[..., c].astype(np.float32), [y, x], order=order, mode="nearest")
                     for c in range(picture.shape[2])], -1)


def main(reference, out):
    picture = np.asarray(Image.open(reference / "xcr/English/Text/Camp_BG_off.bmp").convert("RGB"))
    regions = np.asarray(Image.open(reference / "campaign/regions.png").convert("RGB"))[..., :1]
    ground = flat(picture).clip(1, 255)
    province = flat(regions, 0)[..., 0].astype(np.uint8)
    red, green, blue = np.moveaxis(ground, -1, 0)
    light = ground.mean(-1)
    rows, _ = np.mgrid[0:N, 0:N]
    hidden = polygon(GUESSED["land"]) | polygon(GUESSED["sea"])
    guessed_land = polygon(GUESSED["land"])

    # Water is the only thing nearly as blue as it is green. In the dark north the provinces say what is land.
    wet = blur(blue / green, 0.8) > 0.80
    north = rows < 215
    wet = np.where(rows < 100, province == 255, wet)
    dark_north = north & (province == 255) & (light < 45)
    wet = drop_small(wet | dark_north, 60)
    wet[:1350, :150] = False
    wet[:1350, 1440:] = False
    columns = np.mgrid[0:N, 0:N][1]                                          # the northern coast goes on past the paper
    wet |= (rows < 48) & (rows < (columns - 70) * 0.23) & (rows < (N - columns) * 0.38)
    wet[1400:, 1235:1312] = True
    wet = np.where(hidden, ~guessed_land, wet)
    wet = ~drop_small(~wet, 45)
    # The map draws a black line around the land: half of it goes to the sea.
    sea_like = nd.binary_opening(wet, iterations=9)
    label, _ = nd.label(nd.binary_dilation(sea_like, iterations=11) & wet)
    sizes = np.bincount(label.ravel()); sizes[0] = 0
    sea = np.isin(label, np.flatnonzero(sizes > 40000))
    sea = nd.binary_dilation(sea, iterations=1)
    sea[1120:1245, 465:640] |= wet[1120:1245, 465:640]          # between the islands of the Dragon's Maze
    sea[1110:1145, 985:1025] |= wet[1110:1145, 985:1025]
    # Rivers are thinner than the grain of the picture: darker than both banks, and nearly as blue.
    thin = (light < blur(light, 8) * 0.80) & (blur(blue / green, 1) > 0.66) & (nd.distance_transform_edt(~sea) > 9)
    thin[:, :380] = thin[:, 1345:] = thin[:130] = False
    wet |= nd.binary_closing(thin, iterations=3)
    inland = wet & ~sea
    lakes = drop_small(nd.binary_dilation(nd.binary_opening(inland, iterations=5), iterations=6) & inland, 200)
    rivers = drop_small(inland & ~lakes, 60)
    land = ~(sea | lakes | rivers)

    # Woods: olive and dark inside the places traced by eye.
    boxes = np.zeros((N, N), bool)
    for x0, y0, x1, y1 in WOODS:
        boxes[y0:y1, x0:x1] = True
    olive = (blur(red / green, 3) > 0.80) & (blur(light, 4) < 72)
    forest = nd.binary_closing(olive & boxes & ~(sea | lakes), iterations=5) & boxes & ~(sea | lakes)
    forest[163:287, 1132:1262] &= polygon([SARTEKS_MAZE])[163:287, 1132:1262]   # the plain around it is as dark as the trees
    forest[797:862, 940:1010] = False                                       # the bare isles of the Bay of Storms
    forest = drop_small(nd.binary_opening(forest, iterations=3), 250)

    # Mountains: chains traced by eye; the shading of the picture then says where the ridges are.
    clean = land & ~nd.binary_dilation(forest, iterations=7) & (nd.distance_transform_edt(land) > 6) & ~hidden
    band = blur(light, 2.2) - blur(light, 12)
    mountain = np.zeros((N, N), np.float32)
    for height, shape in MOUNTAINS:
        mountain = np.maximum(mountain, polygon([shape]) * height)
    mountain = blur(mountain, 9) * ~sea

    # The relief was drawn as if lit from one side; adding the light up along that side gives the shape back.
    shade = np.where(clean, band / (blur(light, 16) + 10), 0)
    fy, fx = np.fft.fftfreq(N)[:, None], np.fft.fftfreq(N)[None, :]
    slope = 2j * np.pi * (fx * 0.55 - fy * 0.83)
    relief = np.fft.ifft2(np.fft.fft2(shade) * np.conj(slope) / (np.abs(slope) ** 2 + 0.0016)).real
    relief = relief / (np.abs(relief[mountain > 0.5]).std() * 3)

    # Colour of the ground without its shadows: only land, spread under the water, trees and frame.
    use = (clean & (light > 28)).astype(np.float32)
    colour = np.stack([blur(ground[..., c] * use, 12) for c in range(3)], -1) / (blur(use, 12)[..., None] + 1e-4)
    known = blur(use, 12) > 0.05
    near = nd.distance_transform_edt(~known, return_distances=False, return_indices=True)
    colour = colour[near[0], near[1]]
    colour = np.stack([blur(colour[..., c], 6) for c in range(3)], -1)

    np.savez_compressed(out / "maps.npz", sea=sea, lakes=lakes, rivers=rivers, forest=forest, mountain=mountain.astype(np.float32),
                        relief=relief.astype(np.float32), colour=colour.astype(np.float32), province=province, hidden=hidden)
    show = ground * 0.35
    for mask, tint in ((sea, (20, 60, 160)), (lakes, (0, 200, 255)), (rivers, (255, 40, 255)), (forest, (0, 160, 0))):
        show[mask] = show[mask] * 0.6 + np.array(tint) * 0.6
    show += mountain[..., None] * np.array([190, 60, 0]) * 0.8
    Image.fromarray(show.clip(0, 255).astype(np.uint8)).save(out / "masks.png")
    Image.fromarray(ground.astype(np.uint8)).save(out / "flat.png")
    Image.fromarray(colour.clip(0, 255).astype(np.uint8)).save(out / "colour.png")
    Image.fromarray(((relief * 0.25 + 0.5).clip(0, 1) * 255).astype(np.uint8)).save(out / "relief.png")
    print({name: round(float(mask.mean()), 4) for name, mask in
           dict(sea=sea, lakes=lakes, rivers=rivers, forest=forest, mountain=mountain > 0.5).items()})


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
