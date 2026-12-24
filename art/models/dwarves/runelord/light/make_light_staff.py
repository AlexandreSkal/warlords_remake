"""Build the light staff of the RuneLord from the high detail model (T211).

blender -b -P make_light_staff.py -- <staff high.glb> <out dir>

Few, planned faces with sizes read from slices of model/staff v001 (length 1),
then its detail is baked with the bake.py of the Dwarf Infantry (T165).
Axes: front (rune) +X, up +Z. Writes staff-light.glb, staff-light.blend, prints STATS.
"""
import math, os, sys
import bpy, bmesh
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../dwarf-infantry/light'))
from bake import bake_from_high, export, load_high

src, out = sys.argv[sys.argv.index('--') + 1:][:2]
os.makedirs(out, exist_ok=True)
high = load_high(src); bm = bmesh.new(); V = lambda p: bm.verts.new(tuple(p))


def loft(rows):
    """Closed rings joined in order, capped at both ends."""
    rows = [[V(p) for p in r] for r in rows]
    for a, b in zip(rows, rows[1:]):
        for i in range(len(a)): j = (i + 1) % len(a); bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(rows[0][::-1]); bm.faces.new(rows[-1])


ring = lambda z, r: [(1.04 * r * math.cos(t), 1.04 * r * math.sin(t), z) for t in (math.pi / 4 * (i + .5) for i in range(8))]      # eight sides cut the circle: a little wider
def block(z, x, y, c): return [(x, y - c, z), (x - c, y, z), (c - x, y, z), (-x, y - c, z), (-x, c - y, z), (c - x, -y, z), (x - c, -y, z), (x, c - y, z)]


loft([ring(z, r) for z, r in ((-.5, .0245), (-.494, .028), (-.468, .028), (-.464, .0228), (-.114, .0228), (-.111, .0263), (.058, .0263), (.062, .0232), (.299, .0236))])
loft([block(z, *q) for z, q in ((.293, (.036, .036, .010)), (.300, (.0395, .0395, .009)), (.324, (.0405, .0425, .009)), (.328, (.0395, .044, .007)), (.436, (.0395, .044, .007)), (.447, (.034, .038, .007)))])
# wing: outline of the three plates, from the stone outwards; the plates come back in the normal picture
WING = [(.040, .318), (.066, .335), (.112, .351), (.123, .361), (.131, .388), (.146, .400), (.155, .428), (.152, .443), (.166, .484), (.160, .4995), (.148, .495), (.072, .439), (.040, .418)]
for s in (-1, 1):
    a, b = ([V((x, s * y, z)) for y, z in WING] for x in (.0118, -.0118)); n = len(WING)
    bm.faces.new(a); bm.faces.new(b)
    for i in range(n - 1): bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))      # open where it enters the stone
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
me = bpy.data.meshes.new('staff_light'); bm.to_mesh(me); bm.free()
low = bpy.data.objects.new('staff_light', me); bpy.context.scene.collection.objects.link(low)
bake_from_high(high, low, out, 1024, .011, .024)
export(low, high, out, 'staff-light')
