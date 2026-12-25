"""High detail parts of the Battering Ram from the solid that its views were rendered from (T352).

blender -b --factory-startup -P make_high.py -- <textures> <out dir> [part,part] [pixels]

Same way as the Ballista (T311): runs the modelling half of art/concepts/dwarves/asba/build_parts.py, joins each part and
bakes its procedural materials into one picture set. Places and size stay those of the machine
(1 = a wheel diameter, 0.68 m; front -Y, ground 0). Writes <part>-high.glb. The head comes from Tripo.
"""
import math, os, sys
import bpy
import numpy as np

args = sys.argv[sys.argv.index('--') + 1:]; tex, out = args[:2]; os.makedirs(out, exist_ok=True)
parts = args[2].split(',') if len(args) > 2 else ['body', 'log', 'sling', 'wheel']; SIZE = int(args[3]) if len(args) > 3 else 2048
root = os.path.dirname(os.path.abspath(__file__))
while not os.path.exists(os.path.join(root, 'content/art/unit-standard.json')): root = os.path.dirname(root)
code = open(os.path.join(root, 'art/concepts/dwarves/asba/build_parts.py')).read().split('# ---------------------------------------------------------------- picture')[0].replace('1.64, 720', '1.64, 360')      # bark at half the resolution: 0.7 million triangles are enough to bake from
sys.argv = ['x', '--', tex, out]; exec(compile(code, 'build_parts.py', 'exec'), {'__name__': 'solid'})
s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 6; s.render.bake.margin = 6
every = {}
for o in list(s.objects):
    if o.type == 'MESH' and o['part'] not in parts: bpy.data.objects.remove(o)
    elif o.type == 'MESH': every.setdefault(o['part'], []).append(o); o.hide_render = True


def picture(name, srgb):
    im = bpy.data.images.new(name, SIZE, SIZE, alpha=False); im.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'; return im


for part in parts:
    bpy.ops.object.select_all(action='DESELECT'); mine = every[part]
    for o in mine: o.hide_render = False; o.select_set(True)
    bpy.context.view_layer.objects.active = mine[0]
    bpy.ops.object.convert(target='MESH')
    for o in mine: o.data.uv_layers[0].name = 'grain'
    for o in mine:                                                         # one half of each shield is wound inwards in the solid
        if o.name.startswith('half') and sum(p.normal.x * p.area for p in o.data.polygons) * o.data.vertices[0].co.x < 0: o.data.flip_normals()
    if len(mine) > 1: bpy.ops.object.join()
    high = bpy.context.object; high.name = high.data.name = part + '_high'
    layer = high.data.uv_layers.new(name='bake'); high.data.uv_layers.active = layer
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=.001); bpy.ops.object.mode_set(mode='OBJECT')
    mats = [m for m in high.data.materials if m]; pics = {k: picture(f'{part}_high_{k}', k == 'color') for k in ('color', 'normal', 'orm')}
    for m in {m.name: m for m in mats}.values():
        N = m.node_tree.nodes
        for n in N:
            if n.type == 'UVMAP': n.uv_map = 'grain'
        if 'em' not in N:
            N.new('ShaderNodeEmission').name = 'em'; N.new('ShaderNodeTexImage').name = 'target'; N.new('ShaderNodeCombineColor').name = 'orm'
    for k, im in pics.items():
        for m in mats:
            nt = m.node_tree; N, L = nt.nodes, nt.links; bsdf = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); end = next(n for n in N if n.type == 'OUTPUT_MATERIAL'); em = N['em']
            N['target'].image = im; N.active = N['target']
            for n in N: n.select = n == N['target']
            if k == 'color': L.new(bsdf.inputs['Base Color'].links[0].from_socket, em.inputs[0])
            if k == 'orm':
                N['orm'].inputs[0].default_value = 1
                for at, name in ((1, 'Roughness'), (2, 'Metallic')):
                    sock = bsdf.inputs[name]
                    if sock.links: L.new(sock.links[0].from_socket, N['orm'].inputs[at])
                    else: N['orm'].inputs[at].default_value = sock.default_value
                L.new(N['orm'].outputs[0], em.inputs[0])
            L.new((bsdf if k == 'normal' else em).outputs[0], end.inputs[0])
        bpy.ops.object.bake(type='NORMAL' if k == 'normal' else 'EMIT'); im.pack()
    mat = bpy.data.materials.new(part + '_high'); mat.use_nodes = True; N, L = mat.node_tree.nodes, mat.node_tree.links; bsdf = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    t = {}
    for k, im in pics.items(): t[k] = N.new('ShaderNodeTexImage'); t[k].image = im
    sep = N.new('ShaderNodeSeparateColor'); nm = N.new('ShaderNodeNormalMap')
    L.new(t['color'].outputs[0], bsdf.inputs['Base Color']); L.new(t['orm'].outputs[0], sep.inputs[0]); L.new(sep.outputs[1], bsdf.inputs['Roughness']); L.new(sep.outputs[2], bsdf.inputs['Metallic'])
    L.new(t['normal'].outputs[0], nm.inputs['Color']); L.new(nm.outputs[0], bsdf.inputs['Normal'])
    high.data.polygons.foreach_set('material_index', [0] * len(high.data.polygons)); high.data.materials.clear(); high.data.materials.append(mat)
    high.data.uv_layers.remove(high.data.uv_layers['grain'])
    bpy.ops.object.select_all(action='DESELECT'); high.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(out, part + '-high.glb'), use_selection=True, export_format='GLB')
    high.hide_render = True
    print('HIGH', part, sum(len(p.vertices) - 2 for p in high.data.polygons), 'triangles', flush=True)
