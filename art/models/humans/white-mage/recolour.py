"""The Red and the Black Mage are the White Mage in a robe of another colour (T607), as in WBC2, whose three mages share body and moves.
Takes the rigged White Mage, dyes the wool of the robe on his picture and leaves the rest, and writes him under the new name.

    blender -b --factory-startup --python-exit-code 1 -P recolour.py -- <white-mage.blend> <red-mage|black-mage> <out dir>

Out: what kit/rig.py leaves (<unit>.blend, <unit>.glb, SK_<Name>.fbx) and <unit>-color.png. Hair is neutral, skin is pink, leather and
trousers are dark: the wool is what is light and warm."""
import os
import sys

import bpy
import numpy as np

SRC, UNIT, OUT = sys.argv[sys.argv.index("--") + 1:][:3]
NAME, DYE, GAIN = {"red-mage": ("RedMage", (122, 36, 32), 1.05), "black-mage": ("BlackMage", (43, 42, 44), 1.25)}[UNIT]
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=SRC)


def step(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def head(w, h):
    """Where the picture shows head, beard and hair: the edge between hair and skin has the colour of wool."""
    me, out = bpy.data.objects["WhiteMage"].data, np.zeros((h, w), bool)
    co = np.array([v.co for v in me.vertices])
    uv = me.uv_layers[0].uv
    for f in me.polygons:
        x, y, z = co[list(f.vertices)].T
        if z.min() > 1.42 or z.min() > 1.22 and ((abs(x) < .11) & (y < -.06)).all() or z.min() > 1.24 and ((abs(x) < .16) & (y > .03)).all():
            q = np.array([uv[i].vector for i in f.loop_indices]) * (w, h)
            for i in range(1, len(q) - 1):
                a, b, c = q[0], q[i], q[i + 1]
                x0, y0 = np.floor(np.minimum(np.minimum(a, b), c) - 3).astype(int)
                x1, y1 = np.ceil(np.maximum(np.maximum(a, b), c) + 3).astype(int)
                gx, gy = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
                inside = np.ones(gx.shape, bool)
                side = np.sign((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])) or 1
                for m, n in ((a, b), (b, c), (c, a)):
                    inside &= side * ((n[0] - m[0]) * (gy - m[1]) - (n[1] - m[1]) * (gx - m[0])) > -2.5 * np.hypot(*(n - m))
                ok = inside & (gx >= 0) & (gx < w) & (gy >= 0) & (gy < h)
                out[gy[ok].astype(int), gx[ok].astype(int)] = True
    return out.ravel()


for img in [i for i in bpy.data.images if i.name.startswith("white_mage_")]:
    img.name = img.name.replace("white_mage", UNIT.replace("-", "_"))
    if not img.name.endswith("_color"):
        continue
    w, h = img.size
    img.colorspace_settings.name = "Non-Color"  # the values as they are in the file
    px = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(px)
    px = px.reshape(-1, 4)
    r, g, b = px[:, 0], px[:, 1], px[:, 2]
    light = .3 * r + .59 * g + .11 * b
    top = np.maximum(px[:, :3].max(1), .01)
    wool = step(light, .36, .50) * step((r - b) / top, .09, .17) * (1 - step((r - g) / top, .17, .25))
    wool[head(w, h)] = 0
    usual = np.average(light, weights=wool)
    fold = (light / usual) ** 1.25 * GAIN
    dyed = np.array(DYE, np.float32) / 255 * fold[:, None]
    px[:, :3] = np.clip(px[:, :3] * (1 - wool[:, None]) + dyed * wool[:, None], 0, 1)
    img.pixels.foreach_set(px.ravel())
    img.update()
    img.filepath_raw, img.file_format = os.path.join(OUT, f"{UNIT}-color.png"), "PNG"
    img.save()
    new, name = bpy.data.images.load(img.filepath_raw), img.name  # a packed picture would come back as it was
    img.user_remap(new)
    bpy.data.images.remove(img)
    new.name = name
    new.pack()
    print("DYED", round(float(wool.mean()), 3), "of the picture, usual light", round(float(usual), 3))
body = bpy.data.objects["WhiteMage"]
body.name = body.data.name = NAME
body.data.materials[0].name = f"M_{NAME}"
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, UNIT + ".blend"), compress=True)
bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, UNIT + ".glb"), export_format="GLB", export_animations=False)
bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, f"SK_{NAME}.fbx"), use_selection=True, object_types={"ARMATURE", "MESH"}, add_leaf_bones=False,
                         use_armature_deform_only=False, mesh_smooth_type="FACE", bake_anim=False, path_mode="COPY", embed_textures=True)
