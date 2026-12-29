"""Give the cloth of the standard its own bones, so that it waves (T588): rig/body v002.

blender -b --factory-startup --python-exit-code 1 -P banner.py -- <dir with dwarf-hero.blend and grip.json of rig.py> <out dir>
Six bones under `weapon_l`, all with its axes (+Y up the pole, +Z out of the front of the banner): `banner_01` and
`banner_02` in the middle of the cloth, upper and lower, move out and in; `banner_l` and `banner_r` turn about the
pole's direction and swing the free sides; `tail_01` and `tail_02` are the loose end under the knot. The cloth stays
fixed to both bars and to the knot. Without keys nothing moves, so clips made for v001 still fit.
"""
import json, math, os, shutil, sys
import bpy
import numpy as np
from mathutils import Matrix, Vector

HOLD, TOP, KNOT, TAIL = .84, 2.15, 1.36, (1.31, .90)              # heights on the pole: the hand, the bars, the knot, both ends of the loose end
PLACE = {'banner_01': (0, -.05, 1.90), 'banner_02': (0, -.05, 1.63), 'banner_l': (.13, -.03, 1.88), 'banner_r': (-.13, -.03, 1.88), 'tail_01': (.038, -.020, 1.31), 'tail_02': (.066, -.025, 1.11)}      # own metres of the piece: x to his left, front -y


def frame(grip, hold=HOLD):
    """Matrix from the piece's own metres (upright on 0, front -Y) to the place in the hand."""
    g = grip['standard']; up, front = Vector(g['front']), Vector(g['edge']); x = up.cross(front)
    return Matrix.Translation(g['at']) @ Matrix((x, -front, up)).transposed().to_4x4() @ Matrix.Translation((0, 0, -hold))


def add_cloth(rig, o, grip, piece=3, hold=HOLD):
    """Add the six bones to the rig and weight the cloth of the standard to them; piece: its number in the attribute `part`; hold: height of the hand on the pole. Also used by the other hero bodies (T606)."""
    me = o.data; M = frame(grip, hold); g = grip['standard']
    bpy.ops.object.select_all(action='DESELECT'); rig.select_set(True); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
    for name, at in PLACE.items():
        e = rig.data.edit_bones.new(name); e.head = M @ Vector(at); e.tail = e.head + Vector(g['front']) * .08; e.align_roll(Vector(g['edge'])); e.parent = rig.data.edit_bones['tail_01' if name == 'tail_02' else 'weapon_l']; e.use_connect = False
    bpy.ops.object.mode_set(mode='OBJECT')
    # loose shapes of the standard, by their boxes
    part = [d.value for d in me.attributes['part'].data]; near = {i: set() for i, k in enumerate(part) if k == piece}; own = {i: M.inverted() @ me.vertices[i].co for i in near}
    for e in me.edges:
        a, b = e.vertices
        if a in near and b in near: near[a].add(b); near[b].add(a)
    left, shapes = set(near), []
    while left:
        todo = [left.pop()]; s = list(todo)
        while todo:
            for j in near[todo.pop()] & left: left.remove(j); todo.append(j); s.append(j)
        shapes.append(s)
    span = lambda s, k: (min(own[i][k] for i in s), max(own[i][k] for i in s))
    banner = [s for s in shapes if np.ptp(span(s, 0)) > .8 and span(s, 2)[0] < 1.45]; tail = [s for s in shapes if .3 < np.ptp(span(s, 2)) < .6 and span(s, 2)[1] < 1.4]
    assert len(banner) == len(tail) == 1, (len(banner), len(tail))
    ramp = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(min(max((x - a) / (b - a), 0), 1)); groups = {n: o.vertex_groups.new(name=n) for n in PLACE}; base = o.vertex_groups['weapon_l']
    def put(i, w):
        w = {k: v for k, v in w.items() if v > .01}; rest = max(1 - sum(w.values()), 0); base.remove([i])
        for k, v in w.items(): groups[k].add([i], v, 'REPLACE')
        if rest > .001: base.add([i], rest, 'REPLACE')
    for i in banner[0]:
        x, _, z = own[i]; t = (TOP - z) / (TOP - KNOT); wide = .475 + (.050 - .475) * min(max(t, 0), 1); u = min(abs(x) / wide, 1)
        mid = 1 - ramp(u, .25, .95); up = ramp(t, -.02, .30) * (1 - ramp(t, .30, .66)); low = ramp(t, .30, .66) * (1 - ramp(t, .68, .98)); side = (1 - mid) * ramp(t, .02, .38) * (1 - ramp(t, .55, .97))
        put(i, {'banner_01': mid * up, 'banner_02': mid * low, 'banner_l' if x > 0 else 'banner_r': side})
    for i in tail[0]:
        t = (TAIL[0] - own[i].z) / (TAIL[0] - TAIL[1]); a, b = ramp(t, -.02, .16), ramp(t, .36, .64); put(i, {'tail_01': a * (1 - b), 'tail_02': a * b})
    return len(banner[0]), len(tail[0])


def main():
    src, out = sys.argv[sys.argv.index('--') + 1:][:2]; os.makedirs(out, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=os.path.join(src, 'dwarf-hero.blend')); grip = json.load(open(os.path.join(src, 'grip.json')))
    rig, o = bpy.data.objects['Armature'], bpy.data.objects['DwarfHero']; cloth, loose = add_cloth(rig, o, grip)
    if os.path.abspath(src) != os.path.abspath(out): shutil.copy(os.path.join(src, 'grip.json'), out)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'dwarf-hero.blend'), compress=True); bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'dwarf-hero.glb'), export_format='GLB', export_animations=False, export_tangents=True)
    bpy.ops.export_scene.fbx(filepath=os.path.join(out, 'SK_DwarfHero.fbx'), use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False,
                             use_armature_deform_only=False, mesh_smooth_type='FACE', bake_anim=False, path_mode='COPY', embed_textures=True)
    print('BANNER', cloth, 'vertices, loose end', loose, ',', len(rig.data.bones), 'bones')


if __name__ == '__main__': main()
