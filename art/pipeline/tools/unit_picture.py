"""Make the pictures of the units and buildings that the cards of the game show (T533).

    blender -b --factory-startup -P unit_picture.py -- [id ...]        all without ids
    blender -b --factory-startup -P unit_picture.py -- --try DIR id    eight turns, to choose one
    blender -b --factory-startup -P unit_picture.py -- --model FILE id  from this model, when it is not in its place
    blender -b --factory-startup -P unit_picture.py -- --job FILE       what the Hub asks (hub/server/pictures.js)

What each one is, its pose and its side are in content/ui/pictures/pictures.json; the picture goes beside it as
<id>.png, transparent: the game draws the black and the border. `art` is the folder of the art, whose newest model in
the media folder is used: a unit in the pose of `clip` at `at` (0 to 1), a building as its light model. `turn` is where
the eye stands around it, in degrees, `up` how high it looks from. The names of WARLORDS_MEDIA are as in the Hub.
"""
import json, math, os, sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[3]
FOLDER = ROOT / 'content/ui/pictures'
MEDIA = Path(os.environ.get('WARLORDS_MEDIA', Path.home() / 'Projects/warlords-media')) / 'art'


def newest(folder, pattern):
    found = sorted(folder.glob('v*/' + pattern))
    if not found:
        raise SystemExit(f'no {pattern} in {folder}')
    return found[-1]


def toward(turn, up):
    turn, up = math.radians(turn), math.radians(up)
    return Vector((math.cos(turn) * math.cos(up), math.sin(turn) * math.cos(up), math.sin(up)))


def load(recipe, model=None):
    """The meshes to draw, at the wanted frame. A clip of the media folder carries the finished model with it."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if model:
        source = model
    elif 'clip' in recipe:
        source = newest(MEDIA / recipe['art'] / 'animation' / recipe['clip'], '*.glb')
    else:
        source = newest(MEDIA / recipe['art'] / 'model' / recipe.get('model', 'light'), '*.glb')
    bpy.ops.import_scene.gltf(filepath=str(source))
    if bpy.data.actions:
        first, last = bpy.data.actions[0].frame_range
        bpy.context.scene.frame_set(round(first + recipe.get('at', 0) * (last - first)))
    # The importer adds a small ball to draw bones with; it is in a collection that does not render.
    return [o for o in bpy.context.view_layer.objects if o.type == 'MESH' and not o.hide_render and not o.name.startswith('Icosphere')], source


def points(meshes):
    graph = bpy.context.evaluated_depsgraph_get()
    found = []
    for each in meshes:
        seen = each.evaluated_get(graph)
        mesh = seen.to_mesh()
        flat = np.empty(len(mesh.vertices) * 3)
        mesh.vertices.foreach_get('co', flat)
        place = np.array(seen.matrix_world)
        found.append(flat.reshape(-1, 3) @ place[:3, :3].T + place[:3, 3])
        seen.to_mesh_clear()
    return np.concatenate(found)


def light(scene):
    world = bpy.data.worlds.new('world')
    scene.world = world
    world.use_nodes = True
    back = next(n for n in world.node_tree.nodes if n.type == 'BACKGROUND')
    back.inputs[0].default_value = (0.75, 0.82, 0.95, 1)
    back.inputs[1].default_value = 0.6
    lamps = []
    # A warm light from the left of the eye, a cold one from behind that parts the edge from the black.
    for name, power, colour, turn, up in (('key', 5.0, (1, 0.93, 0.82), -40, 45), ('rim', 4.0, (0.8, 0.9, 1), 150, 35)):
        lamp = bpy.data.objects.new(name, bpy.data.lights.new(name, 'SUN'))
        lamp.data.energy, lamp.data.color = power, colour
        scene.collection.objects.link(lamp)
        lamps.append((lamp, turn, up))
    return lamps


def draw(recipe, size, targets, model=None):
    """targets: (file, turn) of each picture."""
    meshes, source = load(recipe, model)
    scene = bpy.context.scene
    for engine in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE'):
        try:
            scene.render.engine = engine
            break
        except TypeError:
            pass
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGBA'
    scene.render.resolution_x = scene.render.resolution_y = size
    scene.view_settings.view_transform = 'Standard'
    lamps = light(scene)
    eye = bpy.data.objects.new('eye', bpy.data.cameras.new('eye'))
    scene.collection.objects.link(eye)
    scene.camera = eye
    eye.data.type = 'ORTHO'
    all_points = points(meshes)
    for file, turn in targets:
        look = toward(turn, recipe.get('up', 15)).to_track_quat('Z', 'Y')
        axes = np.array(look.to_matrix())
        seen = all_points @ axes
        low, high = seen.min(0), seen.max(0)
        eye.data.ortho_scale = max(high[:2] - low[:2]) * 1.03
        eye.data.clip_end = (high[2] - low[2]) * 4 + 10
        middle = (low + high) / 2
        eye.location = Vector(axes @ np.array([middle[0], middle[1], high[2] + (high[2] - low[2]) + 1]))
        eye.rotation_euler = look.to_euler()
        for lamp, aside, up in lamps:
            lamp.rotation_euler = toward(turn + aside, up).to_track_quat('Z', 'Y').to_euler()
        scene.render.filepath = str(file)
        bpy.ops.render.render(write_still=True)
        print(f'PICTURE {file} from {source}', flush=True)


def main():
    asked = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    recipes = json.loads((FOLDER / 'pictures.json').read_text())
    if asked[:1] == ['--job']:  # one picture for the Hub (T534)
        job = json.loads(Path(asked[1]).read_text())
        return draw(job, job['size'], [(job['out'], job['turn'])], Path(job['source']))
    trying = None
    if asked[:1] == ['--try']:
        trying, asked = Path(asked[1]), asked[2:]
    model = None
    if asked[:1] == ['--model']:
        model, asked = Path(asked[1]), asked[2:]
        if len(asked) != 1:
            raise SystemExit('--model is for one id')
    unknown = [each for each in asked if each not in recipes['pictures']]
    if unknown:
        raise SystemExit(f'not in pictures.json: {", ".join(unknown)}')
    # A painted one (T587) is not drawn over; --try still shows its model.
    painted = [each for each in asked if recipes['pictures'][each].get('painted') and not trying]
    if painted:
        raise SystemExit(f'painted, see "The picture on the cards" in art/pipeline/README.md: {", ".join(painted)}')
    for each in asked or [name for name, recipe in recipes['pictures'].items() if not recipe.get('painted')]:
        recipe = recipes['pictures'][each]
        targets = [(trying / f'{each}-{turn:03}.png', turn) for turn in range(0, 360, 45)] if trying else [(FOLDER / f'{each}.png', recipe['turn'])]
        draw(recipe, recipes['size'], targets, model)


try:
    main()
except SystemExit:
    raise
except BaseException:  # Blender ends with 0 when a script fails
    import traceback
    traceback.print_exc()
    sys.stdout.flush()
    os._exit(1)
