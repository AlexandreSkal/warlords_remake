"""Battle picture of option A made from pictures we have (T241).

Usage: python3 battle-scene.py <sheet.png of VA02> <out.png>   (from the repository root)

No image generator had quota. The battle pictures of our units share one ground,
so the median of several gives it empty; it covers the minotaurs of their scene,
and the daemons of the sheet go on it at their size, with shadows along the same sun.
Needs Pillow and ImageMagick.
"""
import subprocess
import sys
import tempfile
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter

ART = "content/art/"
SCENE = ART + "minotaurs/minotaur/concept/option-b/v001/in-game.png"
OTHERS = [ART + f"{u}/concept/option-{o}/v001/in-game.png" for u in
          ("minotaurs/minotaur", "dwarves/dwarf-berserker", "dwarves/dwarf-lord") for o in "abc"]
# Around the four minotaurs, their clubs and shadows.
OLD = [[(530, 265), (690, 265), (720, 480), (850, 560), (800, 625), (540, 550)],
       [(840, 245), (1035, 245), (1045, 345), (1085, 375), (1078, 412), (1055, 440), (1065, 462), (1000, 470), (830, 415)],
       [(760, 425), (1020, 425), (1025, 490), (1005, 570), (1065, 610), (1160, 640), (1130, 680), (980, 650), (800, 620), (755, 540)],
       [(370, 510), (550, 510), (640, 660), (760, 755), (680, 790), (560, 740), (370, 745)]]
MAN = 213             # pixels of 2.60 m here: the dwarves (1.40 m) are about 115
SUN = (1.45, 0.50)    # how far a shadow goes right and down for each pixel of height


def cutout(sheet, cell):
    w = sheet.width // 3
    part = sheet.crop((cell * w, 0, (cell + 1) * w, sheet.height))
    r, g, b = part.split()
    low = ImageChops.darker(ImageChops.darker(r, g), b)
    part.putalpha(low.point(lambda v: 255 if v < 170 else max(0, int((222 - v) * 255 / 52))))
    return part


def daemon(sheet, cell, body, turn=0):
    """Returns the figure and where its feet are."""
    # In the sheet the body is `body` pixels tall with the feet 63 above the edge.
    part = cutout(sheet, cell)
    scale = MAN / body
    feet = (part.width / 2, part.height - 63)
    part = part.rotate(turn, Image.BICUBIC, center=feet) if turn else part
    small = part.convert("RGBa").resize(
        (int(part.width * scale), int(part.height * scale)), Image.LANCZOS).convert("RGBA")
    alpha = small.getchannel("A").point(lambda v: max(0, min(255, int((v - 60) * 1.4))))
    colour = ImageEnhance.Color(small.convert("RGB")).enhance(1.12)
    dark = ImageEnhance.Brightness(colour).enhance(0.5)
    light = ImageChops.multiply(ImageEnhance.Brightness(colour).enhance(1.0),
                                Image.new("RGB", small.size, (255, 240, 222)))
    # Low sun from the upper left: bright on that side, dark on the other and below.
    side = Image.linear_gradient("L").rotate(90).resize(small.size)
    down = Image.linear_gradient("L").resize(small.size)
    shade = ImageChops.add(side, down, 2).point(lambda v: int(max(0, min(255, 285 - v * 1.25))))
    # The edge towards the sun catches the light.
    rim = ImageChops.subtract(alpha, ImageChops.offset(alpha, 2, 2)).filter(ImageFilter.GaussianBlur(0.7))
    out = Image.composite(light, dark, shade)
    out = Image.composite(Image.new("RGB", small.size, (214, 160, 112)), out, rim.point(lambda v: v // 5))
    out.putalpha(alpha)
    return out, (feet[0] * scale, feet[1] * scale)


def shadow(size, figure, feet, at, strength):
    """The silhouette laid on the ground, away from the sun."""
    a = figure.getchannel("A")
    # Ground point (X, Y) from the feet comes from height Y / SUN[1].
    k = SUN[0] / SUN[1]
    m = a.transform(size, Image.AFFINE,
                    (1, -k, feet[0] - at[0] + k * at[1], 0, -1 / SUN[1], feet[1] + at[1] / SUN[1]),
                    Image.BICUBIC)
    return m.filter(ImageFilter.GaussianBlur(2.2)).point(lambda v: int(v * strength))


scene = Image.open(SCENE).convert("RGB")
with tempfile.TemporaryDirectory() as tmp:
    subprocess.run(["magick", *OTHERS, "-resize", f"{scene.width}x{scene.height}!",
                    "-evaluate-sequence", "median", tmp + "/ground.png"], check=True)
    ground = Image.open(tmp + "/ground.png").convert("RGB")
hole = Image.new("L", scene.size, 0)
for points in OLD:
    ImageDraw.Draw(hole).polygon(points, fill=255)
scene = Image.composite(ground, scene, hole.filter(ImageFilter.GaussianBlur(5)))
if len(sys.argv) > 3:
    scene.save(sys.argv[3])

sheet = Image.open(sys.argv[1]).convert("RGB")
# Sheet cell, body height there, where the feet are, height over the ground, tilt.
for cell, body, at, up, turn in [(1, 700, (1130, 420), 95, -7), (1, 700, (735, 480), 0, 0),
                                 (2, 727, (520, 715), 0, 0)]:
    figure, feet = daemon(sheet, cell, body, turn)
    fall = (int(at[0] + up * SUN[0]), int(at[1] + up * SUN[1]))
    mask = shadow(scene.size, figure, feet, fall, 0.55 if up else 0.72)
    scene.paste(Image.new("RGB", scene.size, (7, 7, 9)), (0, 0), mask)
    scene.paste(figure, (int(at[0] - feet[0]), int(at[1] - up - feet[1])), figure)
scene.save(sys.argv[2], optimize=True)
