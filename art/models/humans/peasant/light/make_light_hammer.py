"""Build the light pick hammer of the Human Peasant from the high detail model (T297).

blender -b -P make_light_hammer.py -- <hammer high.glb> <out dir>

Few, planned faces with sizes read from slices of model/hammer v001 (length 1), then its
detail is baked with the bake.py of the Dwarf Infantry (T165). Axes: front +X, up +Z, the
point of the head to +Y. Writes hammer-light.glb, hammer-light.blend and prints STATS.
"""
import math, os, sys
import bpy, bmesh
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../dwarves/dwarf-infantry/light'))
from bake import bake_from_high, export, load_high

src, out = sys.argv[sys.argv.index('--') + 1:][:2]
os.makedirs(out, exist_ok=True)
high = load_high(src); bm = bmesh.new(); V = lambda p: bm.verts.new(tuple(p)); Y = -.054      # the handle stands beside the middle of the box


def loft(rows, caps=(True, True)):
    """Closed rings joined in order."""
    rows = [[V(p) for p in r] for r in rows]
    for a, b in zip(rows, rows[1:]):
        for i in range(len(a)): j = (i + 1) % len(a); bm.faces.new((a[i], a[j], b[j], b[i]))
    if caps[0]: bm.faces.new(rows[0][::-1])
    if caps[1]: bm.faces.new(rows[-1])


ring = lambda z, r: [(1.04 * r * math.cos(t), Y + 1.04 * r * math.sin(t), z) for t in (math.pi / 4 * (i + .5) for i in range(8))]      # eight sides cut the circle: a little wider
loft([ring(z, r) for z, r in ((-.5, .044), (-.488, .056), (-.455, .0633), (-.38, .0585), (-.28, .0552), (.335, .0547))], (True, False))      # open end hidden in the iron
loft([ring(z, r) for z, r in ((.455, .0475), (.492, .0475), (.5, .0435))], (False, True))


def section(y, x, lo, hi, c):
    """Rectangle with cut corners across the head."""
    return [(x, y, lo + c), (x, y, hi - c), (x - c, y, hi), (c - x, y, hi), (-x, y, hi - c), (-x, y, lo + c), (c - x, y, lo), (x - c, y, lo)]


loft([section(*q) for q in ((-.2827, .053, .352, .439, .008), (-.274, .0606, .3445, .4465, .010), (-.142, .0615, .3445, .4515, .010), (-.120, .0690, .326, .469, .012), (.004, .0690, .326, .469, .012),
                            (.028, .0620, .343, .465, .011), (.055, .0545, .3535, .455, .009), (.130, .0410, .3555, .4350, .007), (.200, .0295, .3445, .4075, .006), (.255, .0180, .3300, .3740, .004), (.2827, .0070, .3310, .3440, .002))])
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
me = bpy.data.meshes.new('hammer_light'); bm.to_mesh(me); bm.free()
low = bpy.data.objects.new('hammer_light', me); bpy.context.scene.collection.objects.link(low)
bake_from_high(high, low, out, 1024, .012, .028, angle=40)
export(low, high, out, 'hammer-light')
