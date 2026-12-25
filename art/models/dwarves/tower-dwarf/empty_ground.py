"""The drawn battlefield of the approved pictures with nothing on it (T364): python3 empty_ground.py <field.png>

stages/compose.py takes the old tower out of the drawing, but leaves a dark patch where the new one always stands. The
film starts on empty ground, so the trodden earth beside it is laid over that patch, evened out in tone.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "content/art/building-standard.json").exists())
stage = ROOT / "art/concepts/dwarves/tower-dwarf/stages/compose.py"
out = Path(sys.argv[1])
sys.argv = [str(stage), ".", "."]
names = {"__name__": "field", "__file__": str(stage)}
exec(compile(stage.read_text().split('for stage in "123":')[0], str(stage), "exec"), names)
field = names["empty_field"]()
# (where, from how far): left half and right half of the patch, and the shadow behind it
for box, (dx, dy) in (((700, 400, 1010, 700), (-235, 60)), ((820, 420, 1080, 640), (-330, 40)), ((720, 420, 900, 560), (-190, 90))):
    w, h = box[2] - box[0], box[3] - box[1]
    mask = Image.new("L", (w, h))
    ImageDraw.Draw(mask).ellipse((34, 34, w - 35, h - 35), fill=255)
    patch = np.asarray(field.crop((box[0] + dx, box[1] + dy, box[2] + dx, box[3] + dy))).astype(float)
    wide = np.asarray(Image.fromarray(patch.astype("uint8")).filter(ImageFilter.GaussianBlur(45))).astype(float)
    patch = patch - wide * .75 + np.array((72, 62, 50)) * .75
    field.paste(Image.fromarray(patch.clip(0, 255).astype("uint8")), box[:2], mask.filter(ImageFilter.GaussianBlur(22)))
field.save(out)
