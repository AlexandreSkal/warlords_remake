"""The camera of the WBC2 campaign map: a flat square map seen by a 45 degree lens.

Both sides of the parchment slope by 0.297 pixels per row, so the horizon is at row -790. With a 45 degree lens the
parchment is then as deep as it is wide (within 1 %), which is how the lens was chosen. Map coordinates go from 0 to 1,
u to the east and v to the south.
"""
import numpy as np

WIDTH, HEIGHT = 800, 600
FOCAL = 400 / np.tan(np.radians(22.5))
HORIZON = -790.0
PITCH = np.arctan((HEIGHT / 2 - HORIZON) / FOCAL)       # below the horizontal
TOP, BOTTOM = 92.0, 584.0                               # rows of the north and south edges of the map
LEFT_TOP, RIGHT_TOP = 143.0, 667.0


def far_height(height, rivers, sea):
    """The land of the far view (T631): mountains less steep, and rivers that are threads, wider near the sea."""
    low = np.where(height > 0, height * 0.6, height)
    bank = (rivers > 0) & (rivers < 0.05 + 0.05 * np.clip(-sea / 12, 0, 1)) & (sea < 0)
    return np.where(bank, np.maximum(low, 0.012), low).astype(np.float32)


def _ground(y):
    """Distance along the ground and depth in the lens of a row, for a camera one unit above the map."""
    down = PITCH + np.arctan((y - HEIGHT / 2) / FOCAL)
    return 1 / np.tan(down), np.cos(down - PITCH) / np.sin(down)


_far, _far_depth = _ground(TOP)
_near, _ = _ground(BOTTOM)
CENTRE_X = (LEFT_TOP + RIGHT_TOP) / 2
SIDE = (RIGHT_TOP - LEFT_TOP) * _far_depth / FOCAL      # width of the map, in camera heights
DEPTH = _far - _near


def to_pixel(u, v):
    """Pixel of the 800x600 picture where a point of the map is."""
    ground = _far - np.asarray(v) * SIDE
    down = np.arctan2(1, ground)
    y = HEIGHT / 2 + FOCAL * np.tan(down - PITCH)
    depth = np.cos(down - PITCH) / np.sin(down)
    return CENTRE_X + (np.asarray(u) - 0.5) * SIDE * FOCAL / depth, y


def to_map(x, y):
    ground, depth = _ground(np.asarray(y, float))
    return 0.5 + (np.asarray(x) - CENTRE_X) * depth / FOCAL / SIDE, (_far - ground) / SIDE


def camera():
    """Where the camera stands, for a map with sides of 1 centred on 0,0 with north at +y: position, pitch, lens shift."""
    return {"position": (0.0, 0.5 - _far / SIDE, 1 / SIDE), "pitch": float(PITCH), "fov": 45.0,
            "shift_x": (WIDTH / 2 - CENTRE_X) / WIDTH}
