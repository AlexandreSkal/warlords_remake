"""Shared Blender helpers: the material, the ground, the light and the cameras (T183)."""
import math, os
import bpy
from mathutils import Vector


def image(nt, path, data=False, vector=None):
    n = nt.nodes.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(path, check_existing=True)
    if data: n.image.colorspace_settings.name = "Non-Color"
    if vector: nt.links.new(vector, n.inputs[0])
    return n.outputs[0]


def principled(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    return m, m.node_tree, next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def mix(nt, a, b, factor, kind="MIX"):
    n = nt.nodes.new("ShaderNodeMix"); n.data_type = "RGBA"; n.blend_type = kind
    ins = [i for i in n.inputs if i.type == "RGBA"]; f = n.inputs[0]
    for sock, v in ((ins[0], a), (ins[1], b), (f, factor)):
        if hasattr(v, "links"): nt.links.new(v, sock)
        else: sock.default_value = v
    return next(o for o in n.outputs if o.type == "RGBA")


def material(tex_dir, glow=2.2):
    m, nt, bsdf = principled("citadel"); f = lambda n: os.path.join(tex_dir, f"citadel_{n}.png")
    tone = nt.nodes.new("ShaderNodeVertexColor"); tone.layer_name = "Tone"
    nt.links.new(mix(nt, image(nt, f("color")), tone.outputs[0], 1.0, "MULTIPLY"), bsdf.inputs["Base Color"])
    nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(image(nt, f("normal"), True), nm.inputs["Color"]); nt.links.new(nm.outputs[0], bsdf.inputs["Normal"])
    sep = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(image(nt, f("orm"), True), sep.inputs[0])
    nt.links.new(sep.outputs[1], bsdf.inputs["Roughness"]); nt.links.new(sep.outputs[2], bsdf.inputs["Metallic"])
    nt.links.new(image(nt, f("glow")), bsdf.inputs["Emission Color"]); bsdf.inputs["Emission Strength"].default_value = glow
    return m


def ground(tex_dir, reach=6.5):
    """Earth and grass, trodden round the house and along a path to the door."""
    bpy.ops.mesh.primitive_plane_add(size=200); g = bpy.context.object; m, nt, b = principled("ground"); g.data.materials.append(m)
    geo = nt.nodes.new("ShaderNodeNewGeometry"); pos = geo.outputs["Position"]

    def math_(op, a, b=0.0):
        n = nt.nodes.new("ShaderNodeMath"); n.operation = op
        for s, v in zip(n.inputs, (a, b)):
            if hasattr(v, "links"): nt.links.new(v, s)
            else: s.default_value = v
        return n.outputs[0]

    def scaled(k): n = nt.nodes.new("ShaderNodeVectorMath"); n.operation = "SCALE"; nt.links.new(pos, n.inputs[0]); n.inputs["Scale"].default_value = k; return n.outputs[0]

    def noise(k, detail=6): n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = k; n.inputs["Detail"].default_value = detail; nt.links.new(pos, n.inputs["Vector"]); return n.outputs[0]
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(pos, sep.inputs[0]); x, y = sep.outputs[0], sep.outputs[1]
    rough = math_("MULTIPLY", math_("SUBTRACT", noise(.9), .5), 3.2)
    bend = math_("MULTIPLY", math_("SINE", math_("MULTIPLY", y, .28)), .5)
    path = math_("MAXIMUM", math_("SUBTRACT", math_("ABSOLUTE", math_("SUBTRACT", x, bend)), .9), math_("ADD", y, 5.0))
    house = math_("SUBTRACT", math_("SQRT", math_("ADD", math_("POWER", math_("MULTIPLY", x, .87), 2), math_("POWER", y, 2))), reach)
    near = math_("ADD", math_("MINIMUM", path, house), rough)
    grass = nt.nodes.new("ShaderNodeMapRange"); nt.links.new(near, grass.inputs[0]); grass.inputs[1].default_value = -.5; grass.inputs[2].default_value = 1.3
    patch = math_("MULTIPLY", grass.outputs[0], math_("MINIMUM", math_("ADD", math_("MULTIPLY", noise(.35), 2.4), -.35), 1.0))
    c = mix(nt, image(nt, os.path.join(tex_dir, "ground_earth.jpg"), vector=scaled(.33)), image(nt, os.path.join(tex_dir, "ground_grass.jpg"), vector=scaled(.30)), patch)
    shade = nt.nodes.new("ShaderNodeMapRange"); nt.links.new(noise(.12, 3), shade.inputs[0]); shade.inputs[3].default_value = .8; shade.inputs[4].default_value = 1.5
    n = nt.nodes.new("ShaderNodeCombineColor"); [nt.links.new(shade.outputs[0], i) for i in n.inputs]
    nt.links.new(mix(nt, c, n.outputs[0], 1.0, "MULTIPLY"), b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .95; b.inputs["Specular IOR Level"].default_value = .15
    nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(image(nt, os.path.join(tex_dir, "ground_normal.jpg"), True, scaled(.33)), nm.inputs["Color"]); nt.links.new(nm.outputs[0], b.inputs["Normal"])
    return g


def stage(width=1280, height=720, tex_dir=None, white=False, reach=6.5):
    s = bpy.context.scene; s.render.engine = "BLENDER_EEVEE"; s.render.resolution_x, s.render.resolution_y = width, height
    s.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); s.collection.objects.link(sun); sun.data.angle = .02; sun.rotation_euler = (math.radians(42), 0, math.radians(-48))
    if not white: ground(tex_dir, reach)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); s.collection.objects.link(cam); s.camera = cam; cam.data.angle = math.radians(54)
    s["lamps"] = 0; day(white=white); return s, cam


def day(white=False):
    s = bpy.context.scene; bg = next(n for n in s.world.node_tree.nodes if n.type == "BACKGROUND"); sun = bpy.data.objects["sun"].data
    bg.inputs[0].default_value = (.75, .75, .75, 1) if white else (.42, .47, .58, 1); bg.inputs[1].default_value = 1 if white else .8
    sun.energy = 3.2; sun.color = (1, .94, .84)


def dusk():
    s = bpy.context.scene; bg = next(n for n in s.world.node_tree.nodes if n.type == "BACKGROUND"); sun = bpy.data.objects["sun"].data
    bg.inputs[0].default_value = (.16, .22, .40, 1); bg.inputs[1].default_value = .75; sun.energy = .9; sun.color = (.55, .66, 1)


def lamps(places, power=1.0):
    """Warm lights of the torches, fires and windows."""
    out = []
    for i, (name, p, k) in enumerate(places):
        o = bpy.data.objects.new("lamp", bpy.data.lights.new("lamp", "POINT")); bpy.context.scene.collection.objects.link(o); o.location = p
        o.data.energy = 60 * k * power; o.data.color = (1, .50, .17); o.data.shadow_soft_size = .15; out.append(o)
    return out


def look(cam, target, azimuth, pitch, across):
    """Camera `pitch` degrees above the target; `across` metres of ground fit the width. Azimuth 0 is the front."""
    a, p = math.radians(azimuth), math.radians(pitch); d = across / 2 / math.tan(cam.data.angle / 2); t = Vector(target)
    cam.location = t + Vector((math.sin(a) * math.cos(p), -math.cos(a) * math.cos(p), math.sin(p))) * d
    cam.rotation_euler = (t - cam.location).to_track_quat("-Z", "Y").to_euler()


def shot(path):
    bpy.context.scene.render.filepath = path; bpy.ops.render.render(write_still=True)
