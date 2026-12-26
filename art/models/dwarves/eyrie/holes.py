"""Does a model show the back of a face, which the game leaves out? For verify.py and verify_going_up.py (T456)."""
import numpy as np

ROUND = [(90, 0)] + [(55, 45 + 90 * i) for i in range(4)]  # from above and from the game camera, four sides
GAME = [(38, -90)]                                       # the camera of the films


def holes(tri, step=.06, views=ROUND, which=False):
    """Looks at a model from outside: (how many hit the building, points where the first face hit is a back; or which
    triangles those are)."""
    seen, out = 0, []
    for tilt, turn in views:
        e, a = np.radians(tilt), np.radians(turn)
        to = np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])  # to the camera
        x = np.array([-np.sin(a), np.cos(a), 0])
        q = tri @ np.stack([x, np.cross(to, x), to], 1)
        lo, size = q[..., :2].min((0, 1)), np.ceil(np.ptp(q[..., :2].reshape(-1, 2), 0) / step).astype(int) + 1
        depth, front, first = np.full(size, -np.inf), np.ones(size, bool), np.zeros(size, int)
        for n, t in enumerate(q):
            i0, i1 = np.ceil((t[:, :2].min(0) - lo) / step).astype(int), np.floor((t[:, :2].max(0) - lo) / step).astype(int) + 1
            (ax, ay), (bx, by) = t[1, :2] - t[0, :2], t[2, :2] - t[0, :2]
            d = ax * by - ay * bx
            if (i1 <= i0).any() or abs(d) < 1e-9:
                continue
            X, Y = np.meshgrid(*(lo[k] + step * np.arange(i0[k], i1[k]) - t[0, k] for k in (0, 1)), indexing="ij")
            u, v = (X * by - Y * bx) / d, (ax * Y - ay * X) / d
            z = np.where((u >= 0) & (v >= 0) & (u + v <= 1), t[0, 2] + u * (t[1, 2] - t[0, 2]) + v * (t[2, 2] - t[0, 2]), -np.inf)
            part = np.s_[i0[0]:i1[0], i0[1]:i1[1]]
            z = z if d > 0 else z - 1e-4  # a face with two sides shows its front
            near = z > depth[part]
            depth[part] = np.where(near, z, depth[part])
            front[part] = np.where(near, d > 0, front[part])
            first[part] = np.where(near, n, first[part])
        seen += np.isfinite(depth).sum()
        i, j = np.nonzero(~front)
        if which:
            out.append(first[i, j])
            continue
        out.append(np.stack([lo[0] + step * i, lo[1] + step * j, depth[i, j]], 1) @ np.stack([x, np.cross(to, x), to]))
    return seen, np.concatenate(out)
