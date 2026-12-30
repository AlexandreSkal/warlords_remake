"""The boulder a Troll throws (T679), into content/effects/boulder.fbx and boulder.png: the one of his light model, which he also holds.
make_effects.py imports both.
  blender -b --factory-startup --python-exit-code 1 -P scripts/blender/make_boulder.py -- <boulder-light.glb>
It is 1 m across, the game scales it."""
import os
import sys

import bpy
import numpy as np

OUT = os.path.realpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../content/effects"))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=sys.argv[-1])
ob = next(o for o in bpy.data.objects if o.type == "MESH")
bpy.context.view_layer.update()
me = ob.data
me.transform(ob.matrix_world)
ob.parent = None
ob.matrix_world.identity()
p = np.array([v.co for v in me.vertices])
middle, across = (p.min(0) + p.max(0)) / 2, np.ptp(p, axis=0).mean()
for v in me.vertices:
    v.co = [(a - b) / across for a, b in zip(v.co, middle)]
me.name = ob.name = "SM_FxBoulder"
shader = next(n for n in me.materials[0].node_tree.nodes if n.type == "BSDF_PRINCIPLED")
picture = shader.inputs["Base Color"].links[0].from_node
while picture.type != "TEX_IMAGE":
    picture = next(i for i in picture.inputs if i.links).links[0].from_node
picture.image.filepath_raw = os.path.join(OUT, "boulder.png")
picture.image.file_format = "PNG"
picture.image.save()
bpy.ops.object.select_all(action="DESELECT")
ob.select_set(True)
bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "boulder.fbx"), use_selection=True, object_types={"MESH"}, apply_unit_scale=True, apply_scale_options="FBX_SCALE_NONE",
                         mesh_smooth_type="FACE", path_mode="STRIP", bake_anim=False)
print("INFO boulder", len(me.polygons), "faces", picture.image.size[:])
