"""Poses of the Gobshooter that test its bones (T675); the same states make its clips."""
from mathutils import Matrix
from gob import BRACED, FLY, LIMP, SIT, WAVE
from machine import RUN
OPEN = (-9, -15, -13)
TORN = {'l': (.10, .10, -1.1), 'r': (-.10, .10, -1.1)}                                             # what is left of the string hangs straight down beside the beam, its end on the ground
lying = lambda x, y, z, turn=0: Matrix.Translation((x, y, z)) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Translation((0, -.56, -.955))
POSES = {
    'seated': dict(),
    'rolling': dict(tip=(3.2, 1, 0), wheels=75),
    'wave': dict(gob=WAVE, limbs=(4, 6, 6), seat=-.07, winch=60),
    'start': dict(gob=BRACED, limbs=(-4, -6, -5), seat=.7, winch=-150),
    'shot': dict(gob=None, limbs=OPEN, seat=RUN, tip=(34, 0, 0), winch=-540),
    'flying': dict(gob=FLY, limbs=OPEN, seat=RUN, tip=(12, 0, 0), hop=lying(0, -2.6, 2.1)),
    'wreck': dict(gob=LIMP, hop=lying(-1.35, .7, .2, -.5), limbs=OPEN, broken=42, seat=.3, tip=(6.4, 4.5, 0), ground=True, lies=True, cord=TORN, loose={'wheel_fl': (1.635, -.48, 10, 88, 24), 'wheel_fr': (-1.495, -.56, 48, 88, -70)}),
}
