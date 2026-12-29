"""How the flat WBC2 map (0 to 1536, x east, y south) lies on the larger world (0 to 3072).

The chains that frame the old map keep about their width and move outwards; what they enclose grows to twice its length.
"""
import numpy as np

SIZE = 3072
# From this row or column of the old map on, one old pixel is so many new ones (before they are fitted to SIZE).
COLUMNS = [(-60, 1.0), (0, 1.1), (140, 1.5), (360, 2.25), (1240, 1.5), (1385, 1.1), (1596, None)]
ROWS = [(-60, 1.0), (0, 1.5), (125, 1.75), (480, 2.0), (1300, 1.5), (1680, None)]


def _table(parts):
    old = np.arange(parts[0][0], parts[-1][0] + 1, dtype=np.float64)
    pace = np.zeros(len(old))
    for (start, slope), (end, _) in zip(parts, parts[1:]):
        pace[(old >= start) & (old <= end)] = slope
    soft = np.exp(-(np.arange(-90, 91) / 35.0) ** 2 / 2)               # no visible line where the pace changes
    pace = np.convolve(np.pad(pace, 90, mode="edge"), soft / soft.sum(), mode="valid")
    new = np.concatenate([[0], np.cumsum((pace[1:] + pace[:-1]) / 2)])
    return old, new * SIZE / new[-1]


_X, _Y = _table(COLUMNS), _table(ROWS)


def to_world(x, y):
    return np.interp(x, *_X), np.interp(y, *_Y)


def to_old(x, y):
    return np.interp(x, _X[1], _X[0]), np.interp(y, _Y[1], _Y[0])
