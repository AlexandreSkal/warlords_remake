"""Bake colour, normal, roughness and metal of a high detail Tripo GLB onto a light mesh (T165)."""
import json, os
import bpy
import numpy as np


def load_high(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    assert len(meshes) == 1, 'expected one mesh'
    high = meshes[0]
    bpy.context.view_layer.objects.active = high; high.select_set(True)
    if high.parent:
        bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM')
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return high


def _pixels(img):
    a = np.empty(len(img.pixels), np.float32); img.pixels.foreach_get(a); return a.reshape(img.size[1], img.size[0], 4)


def _fill(img, mask, tint=None):
    """Give texels that no ray reached the mean colour of the baked ones around them."""
    a = _pixels(img)
    if tint: a[..., :3] = np.clip(a[..., :3] * np.array(tint, np.float32), 0, 1)
    # average of the baked texels in ever larger blocks
    n = a.shape[0]; col, w = a[..., :3] * mask[..., None], mask.astype(np.float32); todo = ~mask; k = 1
    while todo.any() and k < n:
        k *= 2; col = col.reshape(n // k, 2, n // k, 2, 3).sum((1, 3)); w = w.reshape(n // k, 2, n // k, 2).sum((1, 3))
        up = np.repeat(np.repeat(w, k, 0), k, 1); here = todo & (up > 0)
        big = np.repeat(np.repeat(col / np.maximum(w, 1e-6)[..., None], k, 0), k, 1); a[here, :3] = big[here]; todo &= ~here
    a[..., 3] = 1; img.pixels.foreach_set(a.ravel()); img.update()


def unwrap(low, angle=50, margin=.012):
    bpy.ops.object.select_all(action='DESELECT'); low.select_set(True); bpy.context.view_layer.objects.active = low
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=np.radians(angle), island_margin=margin)
    bpy.ops.object.mode_set(mode='OBJECT')


def bake_from_high(high, low, out, size, extrusion=.02, reach=.05, tint=None, angle=50):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = 4; s.cycles.device = 'CPU'
    for p in low.data.polygons: p.use_smooth = True
    low.data.set_sharp_from_angle(angle=np.radians(angle))
    if not low.data.uv_layers: unwrap(low, angle)
    mat = bpy.data.materials.new(low.name); mat.use_nodes = True; low.data.materials.clear(); low.data.materials.append(mat)
    nt = mat.node_tree; bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    imgs = {}
    for k, srgb in (('color', True), ('normal', False), ('rough', False), ('metal', False)):
        im = bpy.data.images.new(f'{low.name}_{k}', size, size, alpha=True, float_buffer=False); im.generated_color = (0, 0, 0, 0)
        im.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'; n = nt.nodes.new('ShaderNodeTexImage'); n.image = im; imgs[k] = (im, n)
    hm = high.data.materials[0]; ht = hm.node_tree; hb = next(n for n in ht.nodes if n.type == 'BSDF_PRINCIPLED')
    hout = next(n for n in ht.nodes if n.type == 'OUTPUT_MATERIAL'); em = ht.nodes.new('ShaderNodeEmission')
    b = s.render.bake; b.use_selected_to_active = True; b.cage_extrusion = extrusion; b.max_ray_distance = reach; b.margin = 8; b.use_clear = True
    bpy.ops.object.select_all(action='DESELECT'); high.select_set(True); low.select_set(True); bpy.context.view_layer.objects.active = low
    mask = None
    for k in ('rough', 'color', 'normal', 'metal'):
        nt.nodes.active = imgs[k][1]
        for n in nt.nodes: n.select = n == imgs[k][1]
        if k == 'normal':
            ht.links.new(hb.outputs[0], hout.inputs[0]); bpy.ops.object.bake(type='NORMAL')
        else:
            sock = hb.inputs[{'color': 'Base Color', 'rough': 'Roughness', 'metal': 'Metallic'}[k]]
            for l in list(em.inputs[0].links): ht.links.remove(l)
            if sock.links: ht.links.new(sock.links[0].from_socket, em.inputs[0])
            else: em.inputs[0].default_value = tuple(sock.default_value) if k == 'color' else (sock.default_value,) * 3 + (1,)
            ht.links.new(em.outputs[0], hout.inputs[0]); bpy.ops.object.bake(type='EMIT')
        a = _pixels(imgs[k][0])
        mask = a[..., 3] > .5
        if k == 'rough': a[..., 0] = np.maximum(a[..., 0], .45); imgs[k][0].pixels.foreach_set(a.ravel())      # Tripo paints dark flat areas as mirrors
        if k == 'normal':
            a[~mask] = (.5, .5, 1, 1); a[..., 3] = 1; imgs[k][0].pixels.foreach_set(a.ravel()); imgs[k][0].update()
        else: _fill(imgs[k][0], mask, tint if k == 'color' else None)
    ht.links.new(hb.outputs[0], hout.inputs[0])
    # occlusion-roughness-metal in one picture, as glTF and Unreal read it
    orm = bpy.data.images.new(low.name + '_orm', size, size, alpha=False); orm.colorspace_settings.name = 'Non-Color'
    a = np.ones((size, size, 4), np.float32); a[..., 1] = _pixels(imgs['rough'][0])[..., 0]; a[..., 2] = _pixels(imgs['metal'][0])[..., 0]
    orm.pixels.foreach_set(a.ravel()); orm.update()
    for k in ('rough', 'metal'): nt.nodes.remove(imgs[k][1])
    n = nt.nodes.new('ShaderNodeTexImage'); n.image = orm; sep = nt.nodes.new('ShaderNodeSeparateColor'); nm = nt.nodes.new('ShaderNodeNormalMap')
    nt.links.new(imgs['color'][1].outputs[0], bsdf.inputs['Base Color']); nt.links.new(n.outputs[0], sep.inputs[0])
    nt.links.new(sep.outputs[1], bsdf.inputs['Roughness']); nt.links.new(sep.outputs[2], bsdf.inputs['Metallic'])
    nt.links.new(imgs['normal'][1].outputs[0], nm.inputs['Color']); nt.links.new(nm.outputs[0], bsdf.inputs['Normal'])
    for im in (imgs['color'][0], imgs['normal'][0], orm): im.pack()
    return mask  # where a ray met the high model


def export(low, high, out, name):
    low.data.calc_loop_triangles(); tris = len(low.data.loop_triangles)
    bpy.data.objects.remove(high, do_unlink=True); bpy.ops.outliner.orphans_purge(do_recursive=True)
    bpy.ops.object.select_all(action='DESELECT'); low.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(out, name + '.glb'), use_selection=True, export_format='GLB', export_tangents=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, name + '.blend'), compress=True)
    print('STATS ' + json.dumps({'name': name, 'triangles': tris, 'vertices': len(low.data.vertices)}))
