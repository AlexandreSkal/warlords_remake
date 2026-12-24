"""Shared Blender helpers: the material, the light and the cameras (T183)."""
import math, os
import bpy
from mathutils import Vector


def material(tex_dir):
    m = bpy.data.materials.new("citadel"); m.use_nodes = True; nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    def tex(name, data):
        n = nt.nodes.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(os.path.join(tex_dir, name + ".png"))
        if data: n.image.colorspace_settings.name = "Non-Color"
        return n
    c, n, o = tex("citadel_color", False), tex("citadel_normal", True), tex("citadel_orm", True)
    nm = nt.nodes.new("ShaderNodeNormalMap"); sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(c.outputs[0], bsdf.inputs["Base Color"]); nt.links.new(n.outputs[0], nm.inputs["Color"]); nt.links.new(nm.outputs[0], bsdf.inputs["Normal"])
    nt.links.new(o.outputs[0], sep.inputs[0]); nt.links.new(sep.outputs[1], bsdf.inputs["Roughness"]); nt.links.new(sep.outputs[2], bsdf.inputs["Metallic"])
    return m


def stage(width=1280, height=720, ground=(.105, .085, .055), white=False):
    s = bpy.context.scene; s.render.engine = "BLENDER_EEVEE"; s.render.resolution_x, s.render.resolution_y = width, height
    s.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (.75, .75, .75, 1) if white else (.42, .47, .58, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 1 if white else .8
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); s.collection.objects.link(sun)
    sun.data.energy = 3.2; sun.data.angle = .02; sun.data.color = (1, .94, .84); sun.rotation_euler = (math.radians(42), 0, math.radians(-48))
    if not white:
        bpy.ops.mesh.primitive_plane_add(size=300); g = bpy.context.object
        m = bpy.data.materials.new("ground"); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        noise = nt.nodes.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 60; noise.inputs["Detail"].default_value = 8
        mix = nt.nodes.new("ShaderNodeValToRGB"); mix.color_ramp.elements[0].position = .35; mix.color_ramp.elements[1].position = .7
        mix.color_ramp.elements[0].color = (*[c * .55 for c in ground], 1); mix.color_ramp.elements[1].color = (ground[0] * 1.2, ground[1] * 1.45, ground[2] * 1.1, 1)
        nt.links.new(noise.outputs[0], mix.inputs[0]); nt.links.new(mix.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .95
        g.data.materials.append(m)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); s.collection.objects.link(cam); s.camera = cam; cam.data.angle = math.radians(54)
    return s, cam


def look(cam, target, azimuth, pitch, across):
    """Camera `pitch` degrees above the target; `across` metres of ground fit the width. Azimuth 0 is the front."""
    a, p = math.radians(azimuth), math.radians(pitch); d = across / 2 / math.tan(cam.data.angle / 2); t = Vector(target)
    cam.location = t + Vector((math.sin(a) * math.cos(p), -math.cos(a) * math.cos(p), math.sin(p))) * d
    cam.rotation_euler = (t - cam.location).to_track_quat("-Z", "Y").to_euler()


def shot(path):
    bpy.context.scene.render.filepath = path; bpy.ops.render.render(write_still=True)
