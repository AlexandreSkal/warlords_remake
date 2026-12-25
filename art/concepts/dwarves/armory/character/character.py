"""Final concept of the Dwarf Armory, level 1: option A (VA01) refined (T366).

    blender -b --factory-startup -t 12 -P character.py -- <views: front,high,back,game> <out_dir> <warlords-media> [scale 0..1]

The building is ../solid/armory.py, option a: same outline, sizes, creases and cameras. Only what
VA01 had wrong is replaced here. Numbers in brackets are the parts of ../wbc2-details.md. Every
object keeps the name of its part in o["part"], for the views and the construction stages.
"""
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector, noise

VIEWS, OUT, MEDIA, *rest = sys.argv[sys.argv.index("--") + 1:]
K = float(rest[0]) if rest else 1.0
sys.argv = [sys.argv[0], "--", "a", VIEWS, OUT, MEDIA, str(K)]
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "solid"))
import armory as Y  # noqa: E402

T, M = Y.T, Y.M
DARK = (0.050, 0.026, 0.012)


# ---------------------------------------------------------------- materials
def dome_iron():
    """[1, 4, 9] Polished dark iron, rust in small specks that crowd together in the middle."""
    g = T.Graph("dome iron")
    p, spot = g.attr("position").outputs["Vector"], g.attr("rust").outputs["Fac"]
    cloud, fine, speck = g.noise(p, 1.5, 6, 0.6), g.noise(p, 14, 6, 0.65), g.noise(p, 24, 7, 0.72)
    c = g.mix(g.step(cloud, 0.35, 0.68), (0.090, 0.092, 0.100), (0.200, 0.202, 0.212))
    c = g.mix(g.math("MULTIPLY", g.step(fine, 0.50, 0.70), 0.45), c, (0.050, 0.047, 0.048))
    r = g.math("ADD", g.math("MULTIPLY", spot, 0.20), g.math("ADD", g.math("MULTIPLY", cloud, 0.25), g.math("MULTIPLY", speck, 0.75)))
    rust = g.step(r, 0.590, 0.650)
    c = g.mix(g.math("MULTIPLY", rust, 0.88), c, g.mix(g.step(fine, 0.4, 0.62), (0.130, 0.046, 0.017), (0.330, 0.125, 0.038)))
    rough = g.math("ADD", g.math("MULTIPLY", rust, 0.35), g.math("ADD", 0.33, g.math("MULTIPLY", fine, 0.18)))
    return g.finish(c, rough, fine, 0.008, g.math("SUBTRACT", 0.92, g.math("MULTIPLY", rust, 0.8)))


def blue_blocks():
    """[15] Blue paint on hewn stone, worn off at the corners and in a few chips."""
    g = T.Graph("bluestone")
    p, tone, rim = g.attr("position").outputs["Vector"], g.attr("tone").outputs["Fac"], g.attr("rim").outputs["Fac"]
    big, fine, grain = g.noise(p, 1.6, 5), g.noise(p, 8, 7, 0.66), g.noise(p, 60, 4, 0.7)
    bare = g.mix(g.step(fine, 0.3, 0.7), (0.25, 0.20, 0.14), (0.52, 0.43, 0.31))
    coat = g.mix(g.math("ADD", g.math("MULTIPLY", tone, 0.6), g.math("MULTIPLY", big, 0.4)), (0.017, 0.060, 0.190), (0.040, 0.125, 0.345))
    coat = g.mix(g.math("MULTIPLY", g.step(fine, 0.50, 0.72), 0.45), coat, (0.012, 0.036, 0.105))
    worn = g.math("ADD", fine, g.math("ADD", g.math("MULTIPLY", rim, 0.17), g.math("MULTIPLY", grain, 0.10)))
    c = g.mix(g.step(worn, 0.715, 0.745), coat, bare)
    c = g.mix(g.step(g.crevice(0.14), 0.72, 0.12), c, g.mix(0.8, c, (0.018, 0.014, 0.010)))
    return g.finish(c, 0.88, g.math("ADD", fine, g.math("MULTIPLY", grain, 0.4)), 0.035)


M["wall"] = Y.over(Y.over(T.clay(), "MULTIPLY", (1.42, 1.32, 1.14)), "MIX", DARK, "crease")
M["smooth"] = Y.over(T.clay(), "MULTIPLY", (1.00, 0.92, 0.82))
M["foot"] = Y.over(T.clay(), "MULTIPLY", (1.66, 1.56, 1.36))
M["panel"] = Y.over(Y.over(T.clay(), "MULTIPLY", (1.72, 1.62, 1.42)), "MIX", DARK, "crease")
M["sand"] = Y.over(Y.stone("sand", (0.36, 0.225, 0.118), (0.68, 0.455, 0.255)), "MIX", (0.13, 0.075, 0.036), "crease")
M["bluestone"] = blue_blocks()
M["dome iron"] = dome_iron()

# ---------------------------------------------------------------- shapes
_layers, _dome, _brick = Y.layers, Y.dome, Y.brick


def layers(a, z, v):
    """[7] The creases of VA01, with thin broken beds of clay between them: rock, not folded skin."""
    out, deep = _layers(a, z, v)
    s = z * 10.5 + 3.2 * noise.noise(v * 0.55 + Vector((3, 7, 1))) + 0.9 * noise.noise(v * 2.3)
    bed, f = math.floor(s), s % 1.0
    there = max(0.0, min(1.0, 0.55 + 1.6 * noise.noise(Vector((v.x * 0.8, v.y * 0.8, bed * 3.7)))))
    lip = f ** 0.6 * (1 - max(0.0, f - 0.82) / 0.18)  # each bed juts out at its top edge, like slate
    chip = 0.026 * noise.noise(Vector((v.x * 4.5, v.y * 4.5, bed * 5.3)))
    out += there * (0.050 * (lip - 0.5) + chip)
    side = (math.degrees(a) + 45) % 90 - 45  # no bed may cross the slot of a window [8]
    if abs(z - 4.9) < 0.55 and min(abs(side - w) for w in (-16, -5.3, 5.3, 16)) < 2.4:
        out = min(out, 0.0)
    return out, min(1.0, deep + 0.55 * there * (1 - lip) ** 3)


def dome(m, r, high, big=False):
    keep, M["iron"] = M["iron"], M["dome iron"]
    _dome(m, r, high, big)
    M["iron"] = keep


def brick(mat, size, m, *args, **more):
    """As in armory.py; `rim` is 1 at the edges of the block and 0 inside its faces."""
    o = _brick(mat, size, m, *args, **more)
    back, rim = m.inverted(), []
    for v in o.data.vertices:
        q = back @ v.co
        near = sorted(max(0.0, s / 2 - abs(x)) for x, s in zip(q, size))
        rim.append(max(0.0, 1 - near[1] / 0.055))
    o.data.attributes.new("rim", "FLOAT", "POINT").data.foreach_set("value", rim)
    return o


LIFT = [0.060, -0.035, 0.030, -0.050, 0.055, -0.020, 0.040, -0.045, 0.050, -0.030, 0.035, -0.055, 0.060, -0.025, 0.045, -0.040]


def slabs(a, z, v):
    """[13] Each flat panel stands a little before or behind its neighbour, with an open joint between."""
    s = math.pi / 8
    d = min(a % s, s - a % s) * 4.3
    k = math.exp(-(d / 0.022) ** 2)
    return LIFT[int(a // s) % 16] * min(1, d / 0.04) - 0.085 * k, 0.95 * k


def body():
    T.PART = "skirt"
    Y.turned("skirt", Y.line(4.70, 4.06, 0, 2.16, 48) + [(4.03, 2.22), (3.85, 2.26)], "panel", Matrix(), 0.016, 1536, Y.panels, slabs)
    T.PART = "wall"
    Y.turned("wall", Y.line(3.97, 3.10, 2.05, 8.9, 520), "wall", Matrix(), 0.05, 768, None, layers, 8.8)
    T.PART = "rim"  # [3]
    rough = lambda a, z, v: (0.035 * noise.noise(v * 3.1) + 0.02 * noise.noise(v * 9), 0.0)  # noqa: E731
    Y.turned("rim", [(3.05, 8.70), (3.15, 8.70), (3.22, 8.74), (3.26, 8.80), (3.25, 8.88), (3.20, 8.95), (3.12, 8.98), (2.9, 8.98)], "sand", Matrix(), 0.07, 512, None, rough)
    T.PART = "dome"
    Y.turned("joint", [(3.12, 8.9), (3.0, 8.95), (3.0, 9.03)], "black", Matrix(), 0)  # [2]
    Y.dome(Matrix.Translation((0, 0, 9.02)), 3.06, 0.90, True)  # [1]


def pillar(deg):
    """[9-12] The foot flares and the top leans in more; the outer edge of the foot stays at 5.78 m."""
    a = math.radians(deg)
    p, q, out = T.around(a, 4.42, 0), T.around(a, 3.93, 5.9), T.around(a, 1, 0)
    m = Y.axis(p, q) @ Matrix.Rotation(a, 4, "Z")
    top = (q - p).length
    seam = top * 0.64
    low = [(1.05 + 0.31 * (1 - i / 60) ** 1.5, -0.2 + (seam + 0.15) * i / 60) for i in range(61)]
    grit = lambda a, z, v: (0.016 * noise.noise(v * 5) + 0.012 * noise.noise(v * 12), 0.0)  # noqa: E731
    Y.turned("low", low + [(1.03, seam), (0.96, seam + 0.03)], "foot", m, 0.045, 256, None, grit)
    Y.turned("high", Y.line(1.00, 0.94, seam - 0.05, top, 60), "smooth", m, 0.022, 160, streak=5.9)
    Y.turned("ring", [(0.85, top - 0.08), (0.98, top - 0.08), (1.03, top - 0.02), (1.01, top + 0.06), (0.7, top + 0.08)], "sand", m, 0.035, 160)
    Y.dome(m @ Matrix.Translation((0, 0, top + 0.05)), 0.94, 0.95)
    z = 4.86
    r = 1.00 - 0.06 * (z - seam) / (top - seam)
    Y.window(p.lerp(q, z / top) + out * (r + 0.005), out, r, 1.0, 0.41, (q - p))


def ramp():
    """[18] One pale slab with four soft worn steps, like waves, and solid sides."""
    n, k, y0, length, verts, crease = 120, 40, -4.45, 1.70, [], []
    for i in range(n + 1):
        t = i / n
        s = min(t * 4, 3.9999)
        f = s % 1.0
        drop = max(0.0, (f - 0.66) / 0.34)
        drop = drop * drop * (3 - 2 * drop)
        z = 0.12 + 0.86 * (1 - (0.90 * (math.floor(s) + drop) / 4 + 0.10 * t))
        foot = (max(0.0, 1 - f / 0.16) if s > 0.5 else 0.0) + 0.75 * max(0.0, min(1.0, (f - 0.66) / 0.12))  # dirt on the riser and at its foot
        for j in range(k + 1):
            x = -1.16 + 2.32 * j / k
            v = Vector((x, y0 - length * t, z))
            v.z += 0.025 * noise.noise(v * 2.2) - 0.045 * math.exp(-(x / 0.5) ** 2) - 0.03 * max(0, abs(x) - 1.08) / 0.08
            v.y += 0.05 * noise.noise(Vector((x * 1.7, math.floor(s) * 7, 2))) * min(1, t * 6)
            v.x += 0.02 * noise.noise(v * 2.5)
            verts.append(v)
            crease.append(0.75 * foot * (0.85 + 0.4 * noise.noise(v * 4)))
    w = k + 1
    faces = [(i * w + j, (i + 1) * w + j, (i + 1) * w + j + 1, i * w + j + 1) for i in range(n) for j in range(k)]
    edges = [([i * w for i in range(n + 1)], 1), ([i * w + k for i in range(n + 1)], -1), ([n * w + j for j in range(w)], 1)]
    for edge, turn in edges:
        base = len(verts)
        verts += [Vector((verts[e].x, verts[e].y, 0)) for e in edge]
        crease += [0.35] * len(edge)
        faces += [(edge[i], base + i, base + i + 1, edge[i + 1])[::turn] for i in range(len(edge) - 1)]
    o = Y.mesh("ramp", verts, faces, "sand", tone=[0.8] * len(verts), crease=crease)
    o.data.set_sharp_from_angle(angle=math.radians(50))


Y.layers, Y.dome, Y.brick = layers, dome, brick


def build():
    random.seed(362)
    body()
    for i, deg in enumerate(Y.FACES):
        T.PART = f"turret-{i}"
        Y.turret(deg)
        T.PART = f"windows-{i}"
        Y.rows(deg)
        if deg:
            T.PART = f"buttress-{i}"
            Y.buttress(deg)
    for i, deg in enumerate(Y.CORNERS):
        T.PART = f"pillar-{i}"
        pillar(deg)
    T.PART = "gate"
    Y.gate()
    T.PART = "ramp"
    ramp()
    for s in (-1, 1):
        T.PART = "rack-left" if s < 0 else "rack-right"
        Y.rack(s)
    for o in bpy.data.objects:  # nothing below the ground
        if o.type == "MESH":
            for v in o.data.vertices:
                v.co.z = max(v.co.z, 0.0)


if __name__ == "__main__":
    build()
    points = [v.co for o in bpy.data.objects if o.type == "MESH" for v in o.data.vertices]
    print("size", [(round(min(p[i] for p in points), 2), round(max(p[i] for p in points), 2)) for i in range(3)])
    s, bg, sun, so, cam, co = T.studio(max(20, int(64 * K)))

    def shot(name, pitch, back, target, dist, size):
        p, side = math.radians(pitch), 1 if back else -1
        co.location = Vector(target) + Vector((0, side * dist * math.cos(p), dist * math.sin(p)))
        co.rotation_euler = (Vector(target) - co.location).to_track_quat("-Z", "Y").to_euler()
        s.render.resolution_x, s.render.resolution_y = (int(x * K) for x in size)
        s.render.filepath = f"{OUT}/{name}.png"
        bpy.ops.render.render(write_still=True)

    for view in VIEWS.split(","):  # light and cameras of armory.py
        if view == "game":
            import field
            field.battlefield()
            field.dwarves(MEDIA)
            s.render.film_transparent = False
            bg.inputs["Strength"].default_value, sun.energy, sun.angle = 0.80, 2.6, math.radians(9)
            so.rotation_euler = (math.radians(46), 0, math.radians(-42))
            cam.type, cam.angle = "PERSP", math.radians(54)
            shot("game", 38, False, (0, 4.2, 0), 20.0 / math.tan(math.radians(27)), (2048, 1152))
        else:
            bg.inputs["Strength"].default_value, sun.energy = 0.95, 2.3
            so.rotation_euler = (math.radians(48), 0, math.radians(-28) + (math.pi if view == "back" else 0))
            cam.type, cam.ortho_scale = "ORTHO", 16.2
            shot(view, 0 if view == "front" else 38, view == "back", (0, 0, 5.0), 60, (1280, 1280))
