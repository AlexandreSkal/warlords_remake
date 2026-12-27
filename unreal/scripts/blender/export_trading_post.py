"""Write the Dwarf Trading Post for Unreal (T497): the finished building and the work that makes it. As export_workshop.py.

    blender -b --factory-startup --python-exit-code 1 -P export_trading_post.py -- <trading-post-light.glb> <trading-post-going-up.npz> <trading-post_*.png of make_light.py> <WarlordsSpike/SourceArt/TradingPost>

SM_TradingPost.fbx is the approved light model, SM_TradingPostSite.fbx every piece of art/models/dwarves/trading-post/going_up.py at
its place, moved by site_move.py there. The texture coordinates are those told in export_tower.py.
The art is in the metres of the game: 17.9 x 16.7 m, two wings round a yard, on the 9 x 8 cells of 2 m of the rules.
"""
import json
import os
import shutil
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "..", "art", "models", "dwarves", "trading-post")]
import building_fbx as fbx
import going_up as up
import site_move

LIGHT, WORK, PICTURES, OUT = sys.argv[sys.argv.index("--") + 1:][:4]
NAME, SIDE = "TradingPost", 7
os.makedirs(OUT, exist_ok=True)


def along(side, a, n, z, top=None):
    """A box along a wing, in its units (up.wing). a, n, z: from and to; top: a and n of its upper face, when it is smaller."""
    ring = lambda a, n, h: [tuple(up.wing(side, x, y, h)) for x, y in ((a[0], n[0]), (a[1], n[0]), (a[1], n[1]), (a[0], n[1]))][::1 if side == "right" else -1]  # noqa: E731
    return ring(a, n, z[0]) + ring(*(top or (a, n)), z[1])


def hulls(name):
    """Walls, roof, chimney and pillars of both wings; turret and door; the wares and the banner of the yard."""
    shapes = []
    for side, end, stack in (("left", 9.9, 6.6), ("right", 11.8, 8.3)):
        shapes.append(along(side, (-2.05, end), (-2.1, 2.1), (0, 3.0)))
        shapes.append(along(side, (-2.4, end + .5), (-2.55, 2.55), (2.95, 5.45), ((-.4, end + .4), (-.45, .45))))
        shapes.append(along(side, (stack - .7, stack + .7), (-.7, .7), (4.6, 6.5), ((stack - .5, stack + .5), (-.5, .5))))
        shapes.append(along(side, (end - .7, end + .6), (-2.65, 2.65), (0, 3.1)))
        shapes += [fbx.round_shape(*up.wing(side, stack + d, n)[:2], (0, .58), (3.0, .5), 8) for d, n in ((-1.0 if side == "left" else 1.05, 2.05), (-1.0 if side == "left" else 1.05, -2.05))]
    shapes += [fbx.round_shape(-1.42, 1.18, (0, .82), (2.85, .68)), fbx.round_shape(-1.42, 1.18, (2.8, 1.08), (4.46, .3))]
    shapes.append(along("right", (2.7, 6.8), (2.0, 2.9), (0, 3.2), ((4.2, 5.3), (2.0, 2.9))))
    shapes += [along("left", (6.6, 9.0), (2.8, 4.8), (0, 1.7)), along("left", (6.9, 9.8), (2.7, 6.9), (0, 1.15))]
    shapes.append([(x, y, z) for z in (0, 1.16) for x, y in ((1.3, -6.3), (2.55, -7.0), (3.65, -5.3), (2.5, -4.5))])  # the cart
    shapes.append([(x, y, z) for z in (0, .6) for x, y in ((.44, -7.6), (1.4, -8.32), (2.6, -6.8), (1.5, -6.0))])  # its shafts
    shapes.append([(x, y, 0) for x, y in ((2.9, -4.55), (4.36, -6.0), (5.85, -4.55), (4.36, -3.1))] + [(4.36 + x, -4.55 + y, 1.9) for x, y in ((-.15, 0), (0, -.15), (.15, 0), (0, .15))])
    shapes += [fbx.round_shape(.5, -4.68, (0, .16), (4.25, .16), 6), fbx.box((.8, -4.86, 2.5), (2.1, -4.54, 4.2))]
    return fbx.hulls(name, shapes, 1)


fbx.fresh()
light, mark = fbx.finished(LIGHT, SIDE)
paint = [bpy.data.materials.new(NAME)]
fbx.write(OUT, f"SM_{NAME}", [fbx.to_object(f"SM_{NAME}", light, 1, paint, extra=(mark,)), *hulls(f"SM_{NAME}")])
works, data = fbx.site(WORK, SIDE)
fbx.write(OUT, f"SM_{NAME}Site", [fbx.to_object(f"SM_{NAME}Site", works, 1, paint, extra=data), *hulls(f"SM_{NAME}Site")])
for kind in ("color", "normal", "orm"):
    shutil.copy(os.path.join(PICTURES, f"trading-post_{kind}.png"), os.path.join(OUT, f"T_{NAME}_{kind}.png"))
# side: as for the tower, measured on the band of the ridge and the banner: their usual brightness is .118, their colour (.041, .122, .323).
info = {"scale": 1, "triangles": len(light), "siteTriangles": len(works), "move": site_move.code().strip().split("\n"), "side": {"kind": SIDE, "worn": .118, "share": .46, "pure": .60}, "flags": False}
json.dump(info, open(os.path.join(OUT, "building.json"), "w"), indent=1)
low, high = light[..., :3].reshape(-1, 3).min(0), light[..., :3].reshape(-1, 3).max(0)
print("EXPORT", json.dumps({"light": len(light), "site": len(works), "side triangles": [int((mark[:, 0, 0] == SIDE).sum()), int((data[3][:, 0, 0] == SIDE).sum())],
                            "shade": [round(float(mark[..., 1].min()), 3), round(float(mark[..., 1].mean()), 3)], "low": low.round(2).tolist(), "high": high.round(2).tolist(), "last start": float(data[0][:, 0].max())}))
