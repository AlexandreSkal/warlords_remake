"""Frames of the work of a building, seen by the camera of the match (T607).

    blender -b --factory-startup --python-exit-code 1 -P film.py -- <going-up.npz or upgrade.npz> <folder of the pictures> <out dir> [frames] [from] [to] [turn of the camera in degrees] [how close, .84]

Then ffmpeg makes the film. from, to: only some of the frames, so that several can work at once."""
import json
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import show
import work

a = sys.argv[sys.argv.index("--") + 1:]
file, tex, out = Path(a[0]), Path(a[1]), Path(a[2])
count = int(a[3]) if len(a) > 3 else 150
first, last = (int(a[4]), int(a[5])) if len(a) > 5 else (0, count)
turn = float(a[6]) if len(a) > 6 else 0
close = float(a[7]) if len(a) > 7 else .84
out.mkdir(parents=True, exist_ok=True)
d = dict(np.load(file))
crane = work.saved_crane(json.loads(Path(str(file).replace("-going-up.npz", ".json").replace("-upgrade.npz", ".json")).read_text()))
sc, mat = show.stage(), show.material(tex)
sc.eevee.taa_render_samples = 12
show.ground()
p = np.concatenate([show.moment(d, crane, t)[0][..., :3].reshape(-1, 3) for t in (.15, .8)])      # the stock in front too
low, high = p.min(0), p.max(0)
high[2] = max(high[2], crane.HEAD, show.moment(d, crane, 1)[0][..., 2].max())
show.camera(sc, low, high, 38, turn, 1120, 800, close=close)
for i in range(first, last):
    t = min(1, i / (count - 16))  # it stands finished at the end
    ob = show.mesh(*show.moment(d, crane, t if t < 1 else 1.5), mat)
    sc.render.filepath = str(out / f"{i:04d}.jpg")
    sc.render.image_settings.file_format, sc.render.image_settings.quality = "JPEG", 92
    bpy.ops.render.render(write_still=True)
    me = ob.data
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(me)
