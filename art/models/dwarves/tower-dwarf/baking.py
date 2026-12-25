"""Join detailed pieces and bake their materials into pictures (T361); used by make_high.py and make_light.py."""
import time

import bpy
import numpy as np

KINDS = ("color", "orm", "normal")


def ready():
    s = bpy.context.scene
    s.render.engine, s.cycles.device, s.cycles.samples = "CYCLES", "CPU", 4
    s.render.threads_mode, s.render.threads = "FIXED", 10
    return s.render.bake


def face_out(me, name):
    """Some shapes of the solid are wound inwards. A picture does not show it, a baked relief does."""
    kind = name.split(".")[0]
    if kind == "open":
        return
    n = len(me.polygons)
    c, d, a = np.empty(n * 3, np.float32), np.empty(n * 3, np.float32), np.empty(n, np.float32)
    me.polygons.foreach_get("center", c)
    me.polygons.foreach_get("normal", d)
    me.polygons.foreach_get("area", a)
    c, d = c.reshape(-1, 3), d.reshape(-1, 3)
    if kind in ("fresh", "floor", "heap"):
        way = np.array([[0, 0, 1]])
    elif kind in ("frame", "slot", "rivet", "foot", "middle", "upper", "band", "joint", "dome"):
        way = c * (1, 1, 0)
    else:  # closed: its volume must be positive
        way = c - c.mean(0)
    if ((way * d).sum(1) * a).sum() < 0:
        print("turned", name)
        me.flip_normals()


def one_mesh(pairs, name):
    """[(object, matrix)] -> one object. The materials read places in metres from `position`, which would
    change when pieces move: every piece takes its own along as `place`."""
    deps = bpy.context.evaluated_depsgraph_get()
    bpy.ops.object.select_all(action="DESELECT")
    copies, mats = [], set()
    for o, m in pairs:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(deps), depsgraph=deps)
        face_out(me, o.name)
        co = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", co)
        me.attributes.new("place", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", co)
        c = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(c)
        c.matrix_world = m
        c.select_set(True)
        copies.append(c)
        mats |= {x for x in me.materials if x}
    bpy.context.view_layer.objects.active = copies[0]
    bpy.ops.object.join()
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for m in mats:
        N = m.node_tree.nodes
        for n in N:
            if n.type == "ATTRIBUTE" and n.attribute_name == "position":
                n.attribute_name = "place"
        if "em" not in N:
            N.new("ShaderNodeEmission").name = "em"
            N.new("ShaderNodeCombineColor").name = "orm"
            N.new("ShaderNodeTexImage").name = "target"
    return bpy.context.object, mats


def show(mats, kind):
    """The materials give out one of their inputs as light, or their normals."""
    for m in mats:
        N, L = m.node_tree.nodes, m.node_tree.links
        q, end = (next(n for n in N if n.type == k) for k in ("BSDF_PRINCIPLED", "OUTPUT_MATERIAL"))

        def feed(sock, to):
            if sock.links:
                L.new(sock.links[0].from_socket, to)
            else:
                for link in list(to.links):
                    L.remove(link)
                v = sock.default_value
                to.default_value = tuple(v) if hasattr(v, "__len__") else v
        if kind == "color":
            feed(q.inputs["Base Color"], N["em"].inputs[0])
        elif kind == "orm":
            N["orm"].inputs[0].default_value = 1
            feed(q.inputs["Roughness"], N["orm"].inputs[1])
            feed(q.inputs["Metallic"], N["orm"].inputs[2])
            L.new(N["orm"].outputs[0], N["em"].inputs[0])
        L.new((q if kind == "normal" else N["em"]).outputs[0], end.inputs[0])


def bake(kind):
    t = time.time()
    bpy.ops.object.bake(type="NORMAL" if kind == "normal" else "EMIT")
    print(f"BAKED {kind} in {time.time() - t:.0f} s", flush=True)


def picture(name, kind, size):
    im = bpy.data.images.new(name, size, size, alpha=True)
    im.generated_color = (0, 0, 0, 0)
    im.colorspace_settings.name = "sRGB" if kind == "color" else "Non-Color"
    return im


def pixels(im):
    a = np.empty(len(im.pixels), np.float32)
    im.pixels.foreach_get(a)
    return a.reshape(im.size[1], im.size[0], 4)


def fill(a, hit):
    """Places no ray reached take the mean of those around them."""
    n, todo, k = a.shape[0], ~hit, 1
    col, w = a[..., :3] * hit[..., None], hit.astype(np.float32)
    while todo.any() and k < n:
        k *= 2
        col, w = col.reshape(n // k, 2, n // k, 2, 3).sum((1, 3)), w.reshape(n // k, 2, n // k, 2).sum((1, 3))
        big = np.repeat(np.repeat(col / np.maximum(w, 1e-6)[..., None], k, 0), k, 1)
        here = todo & (np.repeat(np.repeat(w, k, 0), k, 1) > 0)
        a[here, :3] = big[here]
        todo &= ~here


def save(im, path, kind):
    a = pixels(im)
    hit = a[..., 3] > .5
    if kind == "normal":
        a[~hit] = (.5, .5, 1, 1)
    else:
        fill(a, hit)
    a[..., 3] = 1
    im.pixels.foreach_set(a.ravel())
    im.filepath_raw, im.file_format = str(path), "PNG"
    im.save()


def material(name, path, tone=False):
    """A plain glTF material from <path>_{color,orm,normal}.png; `tone`: times the vertex colour Tone."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")

    def image(kind):
        n = nt.nodes.new("ShaderNodeTexImage")
        n.image = bpy.data.images.load(f"{path}_{kind}.png", check_existing=True)
        if kind != "color":
            n.image.colorspace_settings.name = "Non-Color"
        return n.outputs[0]
    color = image("color")
    if tone:
        t, mix = nt.nodes.new("ShaderNodeVertexColor"), nt.nodes.new("ShaderNodeMix")
        t.layer_name, mix.data_type, mix.blend_type = "Tone", "RGBA", "MULTIPLY"
        mix.inputs[0].default_value = 1
        nt.links.new(color, mix.inputs[6])
        nt.links.new(t.outputs[0], mix.inputs[7])
        color = mix.outputs[2]
    nt.links.new(color, bsdf.inputs["Base Color"])
    sep, nm = nt.nodes.new("ShaderNodeSeparateColor"), nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(image("orm"), sep.inputs[0])
    nt.links.new(sep.outputs[1], bsdf.inputs["Roughness"])
    nt.links.new(sep.outputs[2], bsdf.inputs["Metallic"])
    nt.links.new(image("normal"), nm.inputs["Color"])
    nt.links.new(nm.outputs[0], bsdf.inputs["Normal"])
    return m
