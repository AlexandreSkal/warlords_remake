"""Step 3 of the flying pose of option A (T244): the sheet and the battle picture.

Usage: python3 flying-pictures.py <work folder> <out folder> [battle]   (from the repository root)

Renders the poses with pose_daemon.py and puts them on a white sheet, all at one
scale, and on the empty ground of the battle picture (battle-scene.py, T241).
`battle` leaves the sheet as it is.
"""
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image, ImageEnhance

HERE, WORK, OUT = Path(__file__).parent, sys.argv[1], Path(sys.argv[2])
SHEET = [("level", 0), ("level", 180), ("windup", -30), ("strike", -30)]
# Pose, yaw (90 looks at the skeletons), ground point under the hips.
BATTLE = [("strike", 68, (870, 432)), ("windup", 66, (790, 745)), ("level", 48, (415, 790))]
PPM = 104       # pixels per metre there: 2.60 m seen from 38 degrees are 213


def render(pose, yaw, ppm, *more):
    out = f"{WORK}/{pose}{yaw}{''.join(more)}.png"
    log = subprocess.run(["blender", "-b", "-t", "5", "--python-exit-code", "1", "--python", str(HERE / "pose_daemon.py"),
                          "--", WORK, pose, str(yaw), out, str(ppm), *more], capture_output=True, text=True)
    if log.returncode:
        sys.exit(log.stdout[-2000:] + log.stderr[-2000:])
    return Image.open(out)


pool = ThreadPoolExecutor(6)
fighters = list(pool.map(lambda j: render(j[0][0], j[0][1], PPM * j[2], j[1]),
                         [(v, kind, k) for kind, k in (("shadow", 1), ("battle", 2)) for v in BATTLE]))
if "battle" not in sys.argv[3:]:
    views = list(pool.map(lambda v: render(*v, 300), SHEET))
    views = [v.crop(v.getbbox()) for v in views]
    gap = 90
    wide = [max(views[i].width, views[i + 2].width) for i in (0, 1)]
    high = [max(views[i].height, views[i + 1].height) for i in (0, 2)]
    sheet = Image.new("RGB", (sum(wide) + 3 * gap, sum(high) + 3 * gap), "white")
    for i, v in enumerate(views):
        c, r = i % 2, i // 2
        x = gap + c * (wide[0] + gap) + (wide[c] - v.width) // 2
        y = gap + r * (high[0] + gap) + (high[r] - v.height) // 2
        sheet.paste(v, (x, y), v)
    sheet.save(OUT / "sheet.png", optimize=True)

subprocess.run([sys.executable, str(HERE / "battle-scene.py"),
                "content/art/daemons/aade/concept/option-a/v002/sheet.png", f"{WORK}/old.png", f"{WORK}/empty.png"], check=True)
scene = Image.open(f"{WORK}/empty.png").convert("RGBA")
for (_, _, at), f, k in zip(BATTLE * 2, fighters, [1] * 3 + [0.5] * 3):
    # The three shadows first, then the daemons, those behind first.
    f = f.convert("RGBa").resize([round(v * k) for v in f.size], Image.LANCZOS).convert("RGBA")
    if k < 1:       # as strong as the colours of the sheet, against the dark mud
        alpha = f.getchannel("A")
        f = ImageEnhance.Color(f.convert("RGB")).enhance(1.25)
        f.putalpha(alpha)
    layer = Image.new("RGBA", scene.size)
    layer.paste(f, (at[0] - f.width // 2, at[1] - f.height // 2))
    scene.alpha_composite(layer)
scene.convert("RGB").save(OUT / "in-game.png", optimize=True)
