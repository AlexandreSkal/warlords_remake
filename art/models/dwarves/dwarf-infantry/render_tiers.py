"""Render Dwarf Infantry previews per gear tier from dwarf-infantry.blend.

blender -b dwarf-infantry.blend -P render_tiers.py -- out_dir [stills|clips|all] [actions]

stills: <out>/tier<N>-<view>.png at the first frame of the first action
        (default Idle), views 'rts' (3/4 from above, like the game camera)
        and 'front'.
clips:  <out>/<action>-tier<N>.mp4 (720p, 24 fps) for each action in the
        comma-separated list (default Attack).
sheet:  <out>/<action>-sheet.png, tier 1: key frames from clips.json (or
        evenly spaced) in the 'side' and 'rts' views, one row each, frame
        number under each cell (ImageMagick montage).
closeup: <out>/closeup-<action>.png: the right hand (row 1) and the left
        forearm with the shield (row 2) from four sides, at the frame given
        as <action>@<frame> (default: first frame). Tier 1.
chain:  <out>/chain-tier1.mp4: Idle, Attack, Attack, Idle back to back, to
        judge the blend from and to Idle. With a list of actions, those play
        between the two Idles and the file is mix-tier1.mp4.
Tier N sets every upgrade track to N. Uses EEVEE; needs ffmpeg for clips.
"""
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import apply_tier  # noqa: E402

args = sys.argv[sys.argv.index('--') + 1:]
OUT = args[0]
MODE = args[1] if len(args) > 1 else 'all'
ACTION_ARG = args[2].split(',') if len(args) > 2 else None
STILL_ACTION = (ACTION_ARG or ['Idle'])[0]
CLIP_ACTIONS = ACTION_ARG or ['Attack']
os.makedirs(OUT, exist_ok=True)

scene = bpy.context.scene
rig = bpy.data.objects['DwarfRig']
tiers = apply_tier.load_tiers()
levels = sorted({int(lv) for t in tiers['tracks'].values() for lv in t}, key=int)

engines = bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items.keys()
scene.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in engines else 'BLENDER_EEVEE'
scene.render.image_settings.file_format = 'PNG'
scene.render.film_transparent = False
world = bpy.data.worlds.new('preview')
scene.world = world
world.use_nodes = True
world.node_tree.nodes['Background'].inputs[0].default_value = (0.75, 0.75, 0.75, 1)
world.node_tree.nodes['Background'].inputs[1].default_value = 0.8
sun = bpy.data.objects.new('preview_sun', bpy.data.lights.new('preview_sun', 'SUN'))
scene.collection.objects.link(sun)
sun.data.energy = 3.5
sun.rotation_euler = (math.radians(45), 0, math.radians(-35))
bpy.ops.mesh.primitive_plane_add(size=6)
floor = bpy.context.active_object
floor.name = 'preview_floor'
cam = bpy.data.objects.new('preview_cam', bpy.data.cameras.new('preview_cam'))
scene.collection.objects.link(cam)
scene.camera = cam
cam.data.type = 'ORTHO'

H = 1.45
TARGET = Vector((0, 0, H * 0.5))
VIEWS = {
    # Game camera: 3/4 from the front-left, about 45 degrees down.
    'rts': (Vector((-H * 2.2, -H * 3, H * 3.2)), H * 1.6),
    'front': (Vector((0, -H * 4, H * 0.55)), H * 1.25),
    # From the dwarf's right (the axe side).
    'side': (Vector((-H * 4, 0, H * 0.55)), H * 1.6),
}


def aim(view):
    offset, scale = VIEWS[view]
    cam.location = TARGET + offset
    cam.rotation_euler = (TARGET - cam.location).to_track_quat('-Z', 'Y').to_euler()
    cam.data.ortho_scale = scale


def use_action(name):
    act = bpy.data.actions[name]
    rig.animation_data.action = act
    rig.animation_data.action_slot = act.slots[0]
    scene.frame_start, scene.frame_end = (int(round(x)) for x in act.frame_range)
    return act


def set_tier(n):
    return apply_tier.apply({t: n for t in tiers['tracks']}, tiers)


if MODE in ('stills', 'all'):
    scene.render.resolution_x = scene.render.resolution_y = 900
    use_action(STILL_ACTION)
    scene.frame_set(scene.frame_start)
    for n in levels:
        set_tier(n)
        for view in VIEWS:
            aim(view)
            scene.render.filepath = os.path.join(OUT, f'tier{n}-{view}.png')
            bpy.ops.render.render(write_still=True)
            print('STILL', scene.render.filepath)

if MODE in ('clips', 'all'):
    scene.render.resolution_x, scene.render.resolution_y = 1280, 720
    aim('rts')
    cam.data.ortho_scale = H * 1.9
    for name in CLIP_ACTIONS:
        use_action(name)
        for n in levels:
            set_tier(n)
            frames = tempfile.mkdtemp()
            scene.render.filepath = os.path.join(frames, 'f')
            bpy.ops.render.render(animation=True)
            target = os.path.join(OUT, f'{name.lower()}-tier{n}.mp4')
            subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-framerate', str(scene.render.fps),
                            '-start_number', str(scene.frame_start), '-i', os.path.join(frames, 'f%04d.png'),
                            '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '28', '-movflags', '+faststart',
                            target], check=True)
            shutil.rmtree(frames)
            print('CLIP', target)


def sheet_frames(name, act):
    path = os.path.join(HERE, 'clips.json')
    spec = json.load(open(path)).get(name, {}) if os.path.exists(path) else {}
    f0, f1 = (int(round(x)) for x in act.frame_range)
    if 'keys' in spec:
        return spec['keys']
    step = max(1, (f1 - f0) // 9)
    return list(range(f0, f1 + 1, step))


if MODE == 'sheet':
    scene.render.resolution_x = scene.render.resolution_y = 360
    set_tier(1)
    for name in CLIP_ACTIONS:
        act = use_action(name)
        frames = sheet_frames(name, act)
        tmp = tempfile.mkdtemp()
        cells = []
        for view in ('side', 'rts'):
            aim(view)
            for f in frames:
                scene.frame_set(f)
                scene.render.filepath = os.path.join(tmp, f'{view}-{f:04d}.png')
                bpy.ops.render.render(write_still=True)
                cells.append(scene.render.filepath)
        target = os.path.join(OUT, f'{name.lower()}-sheet.png')
        labels = []
        for c in cells:
            labels += ['-label', os.path.basename(c)[:-4], c]
        subprocess.run(['montage', *labels, '-tile', f'{len(frames)}x2', '-geometry', '+2+2',
                        '-font', 'DejaVu-Sans', '-pointsize', '18', target], check=True)
        shutil.rmtree(tmp)
        print('SHEET', target)

if MODE == 'chain':
    scene.render.resolution_x, scene.render.resolution_y = 1280, 720
    aim('rts')
    cam.data.ortho_scale = H * 1.9
    set_tier(1)
    tmp = tempfile.mkdtemp()
    n = 0
    for name in ('Idle', *(ACTION_ARG or ('Attack', 'Attack')), 'Idle'):
        act = use_action(name)
        f0, f1 = scene.frame_start, scene.frame_end
        if name == 'Idle':
            f1 = min(f1, f0 + 23)
        for f in range(f0, f1 + 1):
            scene.frame_set(f)
            n += 1
            scene.render.filepath = os.path.join(tmp, f'f{n:04d}.png')
            bpy.ops.render.render(write_still=True)
    target = os.path.join(OUT, 'mix-tier1.mp4' if ACTION_ARG else 'chain-tier1.mp4')
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-framerate', str(scene.render.fps),
                    '-i', os.path.join(tmp, 'f%04d.png'), '-c:v', 'libx264', '-pix_fmt', 'yuv420p',
                    '-crf', '28', '-movflags', '+faststart', target], check=True)
    shutil.rmtree(tmp)
    print('CHAIN', target)

if MODE == 'closeup':
    scene.render.resolution_x = scene.render.resolution_y = 480
    set_tier(1)
    floor.hide_render = True
    # Light from every side, so the inside of the hand reads too.
    world.node_tree.nodes['Background'].inputs[1].default_value = 1.6
    sun.data.energy = 1.5
    SIDES = {'front': (0, -1, 0.15), 'outer': (-1, 0, 0.15), 'back': (0, 1, 0.15), 'inner': (1, 0, 0.15)}
    for item in CLIP_ACTIONS:
        name, _, frame = item.partition('@')
        use_action(name)
        scene.frame_set(int(frame) if frame else scene.frame_start)
        tmp = tempfile.mkdtemp()
        cells = []
        for part, bone, scale in (('hand', 'middle_01_r', 0.34), ('shield', 'lowerarm_l', 0.85)):
            target = (rig.matrix_world @ rig.pose.bones[bone].matrix).translation
            for side, d in SIDES.items():
                if part == 'shield' and side in ('outer', 'inner'):  # the left arm mirrors
                    d = (-d[0], d[1], d[2])
                cam.location = target + Vector(d).normalized() * 3
                cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler()
                cam.data.ortho_scale = scale
                # Cut away what stands between the camera and the hand.
                near = 0.09 if side == 'inner' else 0.22
                cam.data.clip_start = 3 - near if part == 'hand' else 0.1
                scene.render.filepath = os.path.join(tmp, f'{part}-{side}.png')
                bpy.ops.render.render(write_still=True)
                cells += ['-label', f'{part} {side}', scene.render.filepath]
        target = os.path.join(OUT, f'closeup-{item.lower().replace("@", "-")}.png')
        subprocess.run(['montage', *cells, '-tile', '4x2', '-geometry', '+2+2',
                        '-font', 'DejaVu-Sans', '-pointsize', '18', target], check=True)
        shutil.rmtree(tmp)
        print('CLOSEUP', target)
