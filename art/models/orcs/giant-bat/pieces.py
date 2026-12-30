"""Straight pictures of the pieces of the Giant Bat on white, one scale for all (T671).

blender -b --factory-startup --python-exit-code 1 -P pieces.py -- <high-set.glb of high_set.py> <out dir> body|wing|bat|concept|sheet
"""
import math, os, sys
import bpy
from mathutils import Matrix, Vector
src, out, kind = sys.argv[sys.argv.index('--') + 1:][:3]; out = os.path.abspath(out); os.makedirs(out, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src); bpy.context.view_layer.update()
TURN = Matrix(((0, 1, 0, 0), (-1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))
for o in [o for o in bpy.data.objects if o.type == 'MESH']:
    m = o.matrix_world.copy(); o.parent = None; o.matrix_world = TURN @ m; keep = kind in ('bat', 'concept', 'sheet') or o.name.startswith(kind) and 'left' not in o.name; o.hide_render = not keep
s = bpy.context.scene; s.render.engine = 'BLENDER_EEVEE'; s.eevee.taa_render_samples = 32; s.view_settings.view_transform = 'Standard'; s.render.film_transparent = kind != 'sheet'; s.render.image_settings.file_format = 'PNG'
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (.95, .97, 1, 1) if kind != 'sheet' else (.5, .5, .5, 1); b.inputs[1].default_value = .85
c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(c); s.camera = c; c.data.type = 'ORTHO'
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sun.data.energy = 2.2; sun.data.angle = .5; s.collection.objects.link(sun)


def shot(name, d, up, wide, at, px=2048):
    """The camera looks along d with up at the top; the light comes over its left shoulder."""
    d, up = Vector(d).normalized(), Vector(up); r = d.cross(up).normalized(); up = r.cross(d); m = Matrix((r, up, -d)).transposed().to_4x4(); m.translation = Vector(at) - d * 10; c.matrix_world = m; c.data.ortho_scale = wide
    l = (d - up * .8 + r * .5).normalized(); sun.rotation_euler = l.to_track_quat('-Z', 'Y').to_euler(); s.render.resolution_x = s.render.resolution_y = px; s.render.filepath = f'{out}/{name}.png'; bpy.ops.render.render(write_still=True)


F, B, L, R, U, D = (0, 1, 0), (0, -1, 0), (-1, 0, 0), (1, 0, 0), (0, 0, 1), (0, 0, -1)          # it faces -Y, its left is +X: the look from the front goes to +Y
if kind == 'body':
    for n, d, u in (('front', F, U), ('back', B, U), ('left', L, U), ('right', R, U), ('top', D, B), ('bottom', U, B)): shot(n, d, u, 1.15, (0, 0, .03))
    for n, d in (('front-large', F), ('back-large', B)): shot(n, d, U, .46, (0, 0, .055))
elif kind == 'wing':                                                                          # the right one: root at -.06, tip at -1.44
    at = (-.75, .05, 0)
    for n, d, u in (('front', D, B), ('back', U, B), ('leading', F, U), ('left', R, U), ('right', L, U)): shot(n, d, u, 1.5, at)
elif kind == 'bat':
    for n, d, u in (('with-wings-front', F, U), ('with-wings-left', L, U), ('with-wings-top', D, B)): shot(n, d, u, 3, (0, 0, .03))
elif kind == 'concept':                                                                      # guides of concept/character
    for n, d, u, wide, at in (('character-front', F, U, 3.1, (0, 0, .03)), ('view-1', F, U, 3.1, (0, 0, .03)), ('view-2', R, U, 3.1, (0, 0, .03)), ('view-3', (0, .788, -.616), U, 3.1, (0, 0, .03)), ('view-4', (0, -.788, -.616), U, 3.1, (0, 0, .03)), ('view-1-big', F, U, 2.98, (0, 0, .03)), ('view-2-big', R, U, 1.35, (0, 0, 0)), ('view-3-big', (0, .788, -.616), U, 2.98, (0, 0, .03)), ('view-4-big', (0, -.788, -.616), U, 2.98, (0, 0, .03)), ('head-front', F, U, .46, (0, 0, .055)), ('head-side', L, U, .5, (0, -.34, .06)), ('head-above', (-.55, .6, -.5), U, .6, (0, -.30, .04))): shot(n, d, u, wide, at)
else:
    for i, (d, u, wide, at) in enumerate(((F, U, .46, (0, 0, .055)), (L, U, .42, (0, -.38, .06)), ((-.6, .7, -.35), U, .5, (0, -.36, .04)), (D, B, 1.15, (0, 0, 0)), ((-.55, .6, -.6), U, 1.2, (0, 0, 0)), ((-.4, -.6, -.7), U, .9, (0, .1, 0)), (D, B, .5, (-.72, -.1, 0)), (D, B, 1.5, (-.75, .05, 0)), ((.3, .4, -.8), U, 2.9, (0, 0, 0)))): shot(f's{i}', d, u, wide, at, 700)
print('PIECES done')
