"""Poses of the Rune Elder that test the grips, the robe and the sleeves (T604); a starting point for his clips.

make(rig, grip, name, bones) and apply() are those of the Dwarf Hero (T583), with his own POSES.
"""
import importlib.util, os, sys
import bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import robe
_s = importlib.util.spec_from_file_location('hero_poses', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../dwarf-hero/rig/poses.py'))
base = importlib.util.module_from_spec(_s); _s.loader.exec_module(base)
turn, make, STAND, STANCE, STEP = base.turn, base.make, base.STAND, base.STANCE, base.STEP


def apply(rig, turns, bones):
    base.apply(rig, turns, bones); bpy.context.view_layer.update(); robe.turn(rig, robe.angles(rig)); bpy.context.view_layer.update()


# r is the rod, l the standard: place of the hand, where the head of the piece points, where its front looks, elbow.
# The standard stands on its spike when the hand is 0.84 m along the pole above the ground. The robe is wide: both hands stay outside 0.34 m.
POSES = base.POSES = {
    'guard': dict(body={**STAND, 'spine_03': turn(2), 'neck_01': turn(2), 'head': turn(0)}, r=((-.42, -.24, .90), (-.16, -.60, .78), (-.5, -.8, -.4), (-.7, .8, -.2)), l=((.40, -.20, .84), (.04, 0, 1), (.25, -1, 0), (.6, 1, -.1)), planted=True),
    'raised': dict(body={**STAND, 'spine_03': turn(-3), 'clavicle_r': turn(0, 20), 'neck_01': turn(0), 'head': turn(-3)}, r=((-.46, -.16, 1.48), (-.45, .02, .89), (-.6, -.8, 0), (-.9, .2, -.4)), l=((.41, -.18, .838), (.08, 0, 1), (.35, -1, 0), (.6, 1, -.1)), planted=True),
    'strike': dict(body={**STANCE, 'spine_01': turn(6), 'spine_02': turn(12, 0, 8), 'spine_03': turn(20, 0, 18), 'clavicle_r': turn(8, 0, 20), 'neck_01': turn(12), 'head': turn(6)}, r=((-.22, -.50, .97), (.25, -.90, .30), (.15, -.35, -.92), (-.8, .6, -.2)), l=((.40, -.13, .84), (.04, .02, 1), (.35, -1, 0), (.6, 1, -.1)), planted=True),
    'stride': dict(body={**STEP, 'spine_02': turn(5, 0, 4), 'spine_03': turn(8, 0, 6), 'neck_01': turn(4), 'head': turn(1)}, r=((-.43, -.12, .87), (-.12, -.88, .42), (-.3, -.4, -.88), (-.6, 1, -.1)), l=((.40, -.26, .98), (.04, -.10, 1), (0, -1, 0), (.6, 1, -.1)), planted=False),
}
