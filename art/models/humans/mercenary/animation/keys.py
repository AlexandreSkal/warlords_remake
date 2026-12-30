"""What this rider does his own way; the rest is in ../../kit/ride_clips.py (T607)."""
# His long cloak cannot lie under him: he comes to rest on his face, the cloak spread over his back and legs (T649).
REST = dict(rp=(1.60, -1.40, -1.45), rt=(-20, 92, 12), seat=(0, 0, 0), look=(-6, 48), ll=(24, 2), lr=(27, 10), hold=(.14, -.46, .24), left=(.20, .42, -.06), er=(-.2, -1, .1), le=(-.2, 1, .1), cape=(18,))
KEYS = {'Death': {
    32: dict(rp=(1.54, -1.20, -1.45), rt=(-17, 91, 62), look=(4, 14), ll=(18, -4), lr=(26, 4), hold=(.24, -.42, .22), left=(.28, .32, -.10), er=(.2, -1, .1), cape=(17,)),
    36: dict(REST, rp=(1.58, -1.34, -1.45), rt=(-19, 91, 24), look=(0, 34)),
    41: dict(REST, rt=(-20, 92, 10)), 47: REST, 57: REST, 72: REST}}
