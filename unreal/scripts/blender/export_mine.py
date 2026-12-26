"""Write a mine for Unreal (T381): the finished one and its return by itself, piece by piece.

    blender -b --factory-startup --python-exit-code 1 -P export_mine.py -- <OreMine> <ore-mine> <work> <light.glb> <pictures> <WarlordsSpike/SourceArt/OreMine> [level-2|level-3]

With a level at the end (T410) the return is that of coming_back_level_<n>.py if there is one (T447), or else coming_back_level.py,
and the numbers those of unreal-<level>.json; <OreMine> is then OreMine2 or OreMine3, the name the match looks for.
<ore-mine> is the folder in art/models/common with coming_back.py; <work> holds pieces.npz and the tones
(tones-N.npy or tones.npz) of its run_coming_back.sh; <light.glb> is the approved light model; <pictures> has
mine_{color,normal,orm}.png, and mine_glow.png when something in it glows.

SM_<Name>.fbx is the light model. SM_<Name>Site.fbx holds every piece of the return at its finished place. Pieces fly, turn
and change shape, too much for the texture coordinates that move the Citadel, so their places are a table read by the
material, T_<Name>Move.exr: one column for each piece (texture coordinate 1) and
  row 0           its middle x, y, z                         centimetres of Unreal
  row 1           start, end, away from, away until          shares of the work: exact, so nothing shows in between
  rows 2 to 2+N   how far it is from its finished place; how much of the shade of the three stages (0 to 2)
  then N + 1 more its turn x, y, z, w; the length of these four is its size (loose stones swell and shrink)
What changes shape has a column for each corner. Vertex colour: the shade in stage 1, 2 and 3.
The art looks to -Y, the rules want the front at +X: Unreal x, y, z = art -y, -x, z.
"""
import importlib.util
import json
import math
import os
import shutil
import sys

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
NAME, MODEL, WORK, LIGHT, PICTURES, OUT, *LEVEL = sys.argv[sys.argv.index("--") + 1:]
ART = os.path.join(HERE, "..", "..", "..", "art", "models", "common", MODEL)
SPEC = json.load(open(os.path.join(ART, f"unreal-{LEVEL[0]}.json" if LEVEL else "unreal.json")))
STEPS = 256
os.makedirs(OUT, exist_ok=True)
own = f"coming_back_{LEVEL[0].replace('-', '_')}.py" if LEVEL else "coming_back.py"
spec = importlib.util.spec_from_file_location("mine_return", os.path.join(ART, own if os.path.exists(os.path.join(ART, own)) else "coming_back_level.py"))
back = importlib.util.module_from_spec(spec)
sys.path.insert(0, ART)
spec.loader.exec_module(back)
mine = back.Return(os.path.join(WORK, "pieces.npz"))
rules = getattr(back, "one", back)  # a level of its own builds on the return of level 1

MIDDLE = np.array([*SPEC.get("middle", (0, 0)), 0.0])  # the spot of the art on the middle of the plot
faced = lambda p: np.stack([-p[..., 1], p[..., 0], p[..., 2]], -1)  # for the FBX; Unreal turns its y round
unreal = lambda p: np.stack([-p[..., 1], -p[..., 0], p[..., 2]], -1) * 100
unreal_turn = lambda q: np.stack([q[..., 2], q[..., 1], -q[..., 3], q[..., 0]], -1)  # x, y, z, w; the swap is a mirror

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.unit_settings.scale_length = 0.01


def tables():
    """The table of places, and the column of every corner."""
    hours = np.linspace(0, 1, STEPS + 1)
    alone = np.zeros(len(mine.parts), bool)  # parts that change shape: a column for each corner
    alone[[mine.owner[k] for k in mine.skin_rows]] = True
    for skin in getattr(mine, "skins", ()):
        alone[mine.owner[skin.rows[0]]] = True
    uneven = (np.ptp(mine.as_, axis=1) > 1e-6) | (np.ptp(mine.bs, axis=1) > 1e-6)
    alone[mine.seg_part[uneven]] = True
    free = np.where(alone[mine.owner])[0]
    column = mine.owner.copy()
    column[free] = len(mine.parts) + np.arange(len(free))
    of = np.r_[np.arange(len(mine.parts)), mine.owner[free]]  # the part of each column
    pivot = np.r_[[p.pivot for p in mine.parts], mine.co[free]]
    move, turn = np.zeros((STEPS + 1, len(of), 4), np.float32), np.zeros((STEPS + 1, len(of), 4), np.float32)
    belongs = mine.owner[free]

    def pose(w):
        """Middle, turn and size of every part, and the corners of those that change shape, as if nothing were away."""
        c, q, size = mine.pose(w)
        size = np.where(alone, 1, np.maximum(size[:, 0], .001))
        co = mine.at(w)[free]
        co[~mine.there(w)[belongs], 2] += rules.DEEP
        return c, q, size, co

    def held(whens):
        """The pose of each part at an hour of its own."""
        out = [a.copy() for a in pose(1.0)]
        for w in np.unique(whens[whens < 1]):
            use = whens == w
            for mine_, now, mask in zip(out, pose(w), (use, use, use, use[belongs])):
                mine_[mask] = now[mask]
        return out
    # Before a piece comes, while it is away and after it went it waits where it comes out or went in.
    before, after, away = held(mine.start), held(np.maximum(mine.end - 1e-6, mine.start)), held(mine.gap[:, 1] + 1e-6)
    # The first row of its absence still has it where it left, or it would slide off in the step before (T466).
    left = held(mine.gap[:, 0] - 1e-6)
    for i, p in enumerate(hours):
        now = pose(p)
        gone = (mine.gap[:, 0] <= p) & (p < mine.gap[:, 1])
        fresh = gone & (p - 1 / STEPS < mine.gap[:, 0]) & (p + 1 / STEPS <= mine.gap[:, 1])
        for use, other in ((p < mine.start, before), (p >= mine.end, after), (gone, away), (fresh, left)):
            for a, b, mask in zip(now, other, (use, use, use, use[belongs])):
                a[mask] = b[mask]
        c, q, size, co = now
        move[i, :, :3] = unreal(np.r_[c, co] - pivot)
        blend = mine.blend(p)
        total = blend.sum(1)
        move[i, :, 3] = np.where(total > 0, blend @ (0, 1, 2) / np.maximum(total, 1e-9), 0)[of]
        q = unreal_turn(q)[of]
        if i:  # the short way from row to row
            q *= np.where((q * turn[i - 1]).sum(1) < 0, -1, 1)[:, None]
        turn[i] = q * size[of, None]
    head = np.zeros((2, len(of), 4), np.float32)
    head[0, :, :3] = unreal(pivot - MIDDLE)
    head[1] = np.stack([mine.start, mine.end, mine.gap[:, 0], mine.gap[:, 1]], 1)[of]
    return np.concatenate([head, move, turn]), column


def shades():
    """Shade of every corner in the three stages; where a piece is away, that of the nearest stage that has it."""
    one = os.path.join(WORK, "tones.npz")
    t = np.load(one)["tone"] if os.path.exists(one) else np.stack([np.load(os.path.join(WORK, f"tones-{n}.npy")) for n in (1, 2, 3)], 1)
    dark = np.isin(mine.names, ("core", "dark", "vat-dark"))[mine.owner[mine.corner]]
    known = np.isfinite(t)
    for n, order in ((0, (1, 2)), (1, (0, 2)), (2, (1, 0))):
        for o in order:
            t[:, n] = np.where(np.isfinite(t[:, n]), t[:, n], np.where(known[:, o], t[:, o], np.nan))
    t = np.where(np.isfinite(t), t, .95)
    t[dark] = 0
    return t


def slots(me):
    for n in ("mine", "team"):
        me.materials.append(bpy.data.materials.get(n) or bpy.data.materials.new(n))


def harden(me):
    """Hard edges over 38 degrees; on rock that is `soft` in the light model too, only over 62."""
    soft = getattr(mine, "soft", None)
    if soft is None and hasattr(mine, "normal"):  # the return knows those of the light model
        me.normals_split_custom_set(faced(mine.normal).tolist())
        return
    if soft is None:
        me.set_sharp_from_angle(angle=math.radians(38))
        return
    normal, edge = np.empty(len(me.polygons) * 3), np.empty(len(me.loops), int)
    me.polygons.foreach_get("normal", normal)
    me.loops.foreach_get("edge_index", edge)
    order = np.argsort(edge, kind="stable")
    face, edge, normal = np.repeat(np.arange(len(me.polygons)), mine.sizes)[order], edge[order], normal.reshape(-1, 3)
    two = np.where(edge[1:] == edge[:-1])[0]
    f, g = face[two], face[two + 1]
    sharp = np.zeros(len(me.edges), bool)
    sharp[edge[two]] = (normal[f] * normal[g]).sum(1) < np.cos(np.radians(np.where(soft[f], 62, 38)))
    me.attributes.new("sharp_edge", "BOOLEAN", "EDGE").data.foreach_set("value", sharp)


def site(column, width):
    me = bpy.data.meshes.new(f"SM_{NAME}Site")
    first = np.cumsum(mine.sizes) - mine.sizes
    # Every corner stays itself: neighbours may part on the way.
    me.from_pydata((faced(mine.co - MIDDLE) * 100).tolist(), [], [mine.corner[a:a + n].tolist() for a, n in zip(first, mine.sizes)])
    me.uv_layers.new(name="UVMap").uv.foreach_set("vector", mine.uv.astype(np.float32).ravel())
    uv = np.zeros((len(mine.corner), 2), np.float32)
    uv[:, 0] = (column[mine.corner] + .5) / width
    me.uv_layers.new(name="Column").uv.foreach_set("vector", uv.ravel())
    tone = np.ones((len(mine.corner), 4), np.float32)
    tone[:, :3] = shades()
    me.color_attributes.new("Tone", "BYTE_COLOR", "CORNER").data.foreach_set("color", tone.ravel())
    slots(me)
    me.polygons.foreach_set("material_index", mine.team.astype(np.int32))
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    harden(me)
    return link(me)


def light():
    units = bpy.context.scene.unit_settings
    units.scale_length = 1  # the import measures in the units of the scene
    bpy.ops.import_scene.gltf(filepath=LIGHT)
    units.scale_length = 0.01
    old = next(o for o in bpy.context.scene.objects if o.type == "MESH")
    me = old.data
    co, no = np.zeros(3 * len(me.vertices)), np.array([n.vector[:] for n in me.corner_normals])
    me.vertices.foreach_get("co", co)
    assert abs(np.ptp(co.reshape(-1, 3), axis=0) - np.ptp(mine.at(1)[mine.there(1)[mine.owner]], axis=0)).max() < .05, "the light model is not the mine of the return"
    turn = old.matrix_world.copy()
    assert all(abs(turn[i][j] - (i == j)) < 1e-6 for i in range(3) for j in range(4)), "the light model is turned"
    me.vertices.foreach_set("co", (faced(co.reshape(-1, 3) - MIDDLE) * 100).ravel())
    me.normals_split_custom_set(faced(no).tolist())
    names = [m.name.split(".")[0] for m in me.materials]
    assert sorted(names) == ["mine", "team"], names
    me.name = f"SM_{NAME}"
    print("EXPORT light corners", len(me.vertices), "colours", [a.name for a in me.color_attributes])
    out = bpy.data.objects.new(me.name, me)
    bpy.context.scene.collection.objects.link(out)
    bpy.data.objects.remove(old)
    return out


def link(me):
    o = bpy.data.objects.new(me.name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def hulls(name):
    """Simple shapes, metres of the art: units walk round them and the mouse finds them.
    foot and top: x, y, half width, half depth, height, for blocks; round ones have a radius; `turn` in degrees."""
    out = []
    for i, one in enumerate(SPEC["shapes"]):
        x, y = one["at"]
        if "radius" in one:
            ring = [(math.sin(a), -math.cos(a)) for a in np.linspace(0, 2 * math.pi, 13)[:-1]]
            foot, head = (one["radius"],) * 2, (one.get("top", one["radius"]),) * 2
        else:
            ring = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
            foot, head = one["half"], one.get("top", one["half"])
        n = len(ring)
        c, s = math.cos(math.radians(one.get("turn", 0))), math.sin(math.radians(one.get("turn", 0)))
        co = np.array([(x + u * r[0] * c - v * r[1] * s, y + u * r[0] * s + v * r[1] * c, z) for r, z in ((foot, 0), (head, one["height"])) for u, v in ring])
        me = bpy.data.meshes.new("hull")
        me.from_pydata((faced(co - MIDDLE) * 100).tolist(), [], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)])
        me.name = f"UCX_{name}_{i:02d}"
        out.append(link(me))
    return out


def flames(name):
    """Three upright cards for each fire; the shader turns them to the camera. Texture coordinates: the corner; the hour
    of the card, 0 to 1, and its height; its width (both m). The foot is told from the three."""
    co, uv, hour, wide = [], [], [], []
    for i, one in enumerate(SPEC["fires"]):
        foot = np.array(one["at"], float) - MIDDLE
        for k, (dx, dy, size) in enumerate(((0, 0, 1), (-.45, .25, .68), (.42, -.3, .75))):
            w, h = one["wide"] * size, one["high"] * size
            at = foot + (dx * one["wide"] / 2, dy * one["wide"] / 2, 0)
            for u, v in ((0, 0), (1, 0), (1, 1), (0, 1)):
                co.append(at + ((u - .5) * w, 0, v * h))
                uv.append((u, v))
                hour.append(((i * .37 + k * .29) % 1, 1 - h))  # the import turns the second number round
                wide.append((w, 0))
    me = bpy.data.meshes.new(name)
    me.from_pydata((faced(np.array(co)) * 100).tolist(), [], np.arange(len(co)).reshape(-1, 4).tolist())
    for layer, values in (("UVMap", uv), ("Hour", hour), ("Wide", wide)):
        me.uv_layers.new(name=layer).uv.foreach_set("vector", np.array(values, np.float32).ravel())
    me.materials.append(bpy.data.materials.new("fire"))
    return link(me)


def write(name, objects):
    for o, n in zip(objects, [name] + [f"UCX_{name}_{i:02d}" for i in range(len(objects) - 1)]):
        o.name = n
    bpy.ops.object.select_all(action="DESELECT")
    for o in objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, name + ".fbx"), use_selection=True, object_types={"MESH"}, apply_unit_scale=True, apply_scale_options="FBX_SCALE_NONE",
                             mesh_smooth_type="FACE", use_tspace=False, colors_type="LINEAR", path_mode="STRIP", bake_anim=False)
    for o in objects:
        bpy.data.objects.remove(o)


table, column = tables()
rows, width = table.shape[:2]
assert width <= 16384, f"a texture is at most 16384 wide, not {width}"
image = bpy.data.images.new("Move", width, rows, alpha=True, float_buffer=True, is_data=True)
image.pixels.foreach_set(table[::-1].astype(np.float32).ravel())  # Blender keeps the lowest row first
s = bpy.context.scene.render.image_settings
s.file_format, s.color_mode, s.color_depth, s.exr_codec = "OPEN_EXR", "RGBA", "32", "ZIP"
bpy.context.scene.view_settings.view_transform = "Raw"
image.file_format = "OPEN_EXR"
image.save_render(os.path.join(OUT, f"T_{NAME}Move.exr"))
np.save(os.path.join(WORK, "unreal-table.npy"), table)
np.save(os.path.join(WORK, "unreal-column.npy"), column)

write(f"SM_{NAME}", [light(), *hulls(f"SM_{NAME}")])
write(f"SM_{NAME}Site", [site(column, width), *hulls(f"SM_{NAME}Site")])
if SPEC.get("fires"):
    write(f"SM_{NAME}Fire", [flames(f"SM_{NAME}Fire")])
for kind in ("color", "normal", "orm", "glow"):
    if kind == "glow" and not os.path.exists(os.path.join(PICTURES, "mine_glow.png")):
        continue
    shutil.copy(os.path.join(PICTURES, f"mine_{kind}.png"), os.path.join(OUT, f"T_{NAME}_{kind}.png"))
lights = [{**one, "position": unreal(np.array(one["at"], float) - MIDDLE).tolist()} for one in SPEC["lights"]]
json.dump({"steps": STEPS, "columns": width, "rows": rows, "pieces": len(mine.parts), "ruin": rules.STAGES[1], "lights": lights, "dull": SPEC.get("dull"), "fires": bool(SPEC.get("fires")), "returnSeconds": SPEC["returnSeconds"],
           "siteTriangles": int((mine.sizes - 2).sum())}, open(os.path.join(OUT, "building.json"), "w"), indent=1)
print("EXPORT", width, "columns", rows, "rows, largest", float(abs(table).max()), "finite", bool(np.isfinite(table).all()))
