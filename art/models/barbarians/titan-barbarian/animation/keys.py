"""What the Titan of the Barbarians does his own way; the rest is in ../../../humans/kit/ride_clips.py (T651).

Not after the sprites of WBC2 (owner): a real gallop under a real wing beat. He keeps his kind of attack: lightning from the point of the spear, at range.
wing: lift of shoulder, elbow, wrist (+ up) and sweep back, degrees."""
import math
SPEED = dict(Run=600)                                                            # the gallop of the kit; his balance speed is 541 cm/s: played at .90
UP = (30, -25, -10, 20)                                                          # at rest the wings are half open over his back, as a standing swan holds them
STAND = dict(wing=UP)
s_ = lambda w, lag=0: math.sin(2 * math.pi * w - lag)
# One beat a stride: the down stroke as the forelegs reach out, the tips a little behind the shoulders, as a large bird beats.
BEAT = {'Walk': lambda w: dict(wing=(30 + 4 * s_(w), -25 + 3 * s_(w, .8), -10 + 2 * s_(w, 1.4), 20)),
        'Run': lambda w: dict(wing=(24 + 22 * s_(w), -10 + 16 * s_(w, .9), -4 + 12 * s_(w, 1.6), 12 - 5 * s_(w, .5)))}
KEYS = {'Idle': {25: dict(wing=(33, -27, -11, 20)), 49: dict(wing=(28, -23, -9, 21))},
        'IdleRear': {15: dict(tail=(42, 6), wing=(50, -8, 2, 8)), 20: dict(tail=(50, -6), wing=(62, 0, 6, 2)), 27: dict(tail=(48, 6), wing=(56, -4, 4, 4)), 36: dict(tail=(30, 0), wing=(40, -18, -6, 14))}}      # the long tail is lifted clear of the ground
LOW = dict(up=(.94, -.02, -.33), edge=(0, -.5, -.85), er=(-.6, -.6, -.4))
CLIPS = {
    # Lightning: he lifts the spear to the sky, the wings rise with it; then he levels it at the foe and the wings strike down. The bolt leaves the point on `hit`.
    'Attack': dict(source='own', loop=False, hit=18, keys={
        1: {}, 6: dict(body=(-.03, 0, -.03), turn=(0, -3, 0), neck=(-6, 0), head=(6, 0), seat=(-4, -6, 0), hold=(.16, -.38, .20), up=(.05, -.12, .99), wing=(42, -18, -6, 14)),
        12: dict(body=(-.06, 0, -.04), turn=(0, -7, 0), neck=(-10, 3), head=(10, 0), tail=(14, 6), fl=(.06, 0, .10, 30), seat=(-10, -10, 0), look=(-8, 0), hold=(.10, -.40, .50), up=(-.08, -.10, .99), edge=(1, 0, 0), er=(-.3, -1, .2), wing=(58, -8, 4, 8)),
        15: dict(body=(-.03, 0, -.04), turn=(0, -4, 0), neck=(-5, 2), head=(6, 0), fl=(.08, 0, .04, 10), seat=(0, -4, 0), hold=(.28, -.38, .30), up=(.60, -.06, .72), edge=(.5, -.3, -.8), wing=(46, -11, 0, 9)),
        18: dict(body=(.05, 0, -.05), turn=(0, 3, 1), neck=(4, 4), head=(2, 0), fl=(.10, 0, 0, 0), seat=(16, 10, -5), look=(4, -4), hold=(.48, -.34, -.12), wing=(18, -18, -10, 6), **LOW),
        23: dict(body=(.05, 0, -.05), turn=(0, 3, 1), neck=(4, 3), fl=(.10, 0, 0, 0), seat=(15, 9, -5), look=(4, -4), hold=(.46, -.34, -.13), wing=(10, -21, -12, 8), **LOW),
        31: dict(body=(.02, 0, -.03), neck=(2, 2), fl=(.06, 0, .05, 10), seat=(4, 0, -2), hold=(.26, -.36, .02), up=(.62, -.10, .70), edge=(.5, -.3, -.8), wing=(22, -24, -10, 16)),
        42: {}}),
    'IdleRear': dict(source='own'),
    'Death': dict(source='none'),                                                # a titan does not fall: it bursts
    # He bursts (as every titan): the horse rears, the wings are thrown wide, the spear goes to the sky; on `burst` nothing is left of them.
    'Burst': dict(source='own', loop=False, burst=24, keys={
        1: {}, 6: dict(body=(-.06, 0, -.10), turn=(0, 3, 0), neck=(12, 0), head=(6, 0), tail=(6, 0), seat=(4, 0, 0), wing=(12, -30, -14, 26)),
        14: dict(body=(-.20, 0, -.04), turn=(0, -24, 0), back=(-4, 0), chest=(-4, 0), neck=(4, 0), head=(20, 0), tail=(42, 6), fl=(.22, 0, .84, 62), fr=(.14, 0, .72, 78), seat=(22, 0, 0), look=(-10, 0), hold=(.16, -.38, .30), up=(-.02, -.10, .99), edge=(1, 0, 0), wing=(52, -6, 4, 6)),
        20: dict(body=(-.24, 0, -.02), turn=(0, -32, 0), back=(-5, 0), chest=(-5, 0), neck=(2, 5), head=(22, 4), tail=(50, -6), fl=(.30, 0, 1.16, 50), fr=(.12, 0, .92, 96), seat=(28, 0, 0), look=(-16, 0), hold=(.10, -.40, .52), up=(-.10, -.06, .99), edge=(1, 0, 0), er=(-.3, -1, .2), wing=(66, 2, 8, 0)),
        24: dict(body=(-.24, 0, -.02), turn=(0, -33, 0), back=(-5, 0), chest=(-5, 0), neck=(0, 3), head=(24, 2), tail=(52, 0), fl=(.26, 0, 1.10, 60), fr=(.16, 0, .98, 84), seat=(30, 0, 0), look=(-18, 0), hold=(.10, -.40, .54), up=(-.12, -.06, .99), edge=(1, 0, 0), er=(-.3, -1, .2), wing=(70, 4, 10, -2)),
        32: dict(body=(-.24, 0, -.02), turn=(0, -33, 0), back=(-5, 0), chest=(-5, 0), neck=(0, 3), head=(24, 2), tail=(52, 0), fl=(.26, 0, 1.10, 60), fr=(.16, 0, .98, 84), seat=(30, 0, 0), look=(-18, 0), hold=(.10, -.40, .54), up=(-.12, -.06, .99), edge=(1, 0, 0), er=(-.3, -1, .2), wing=(70, 4, 10, -2))}),
}
