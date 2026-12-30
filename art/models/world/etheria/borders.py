"""Trace a picture of province numbers into lines: each border once, the same line for the provinces on both sides."""
from collections import Counter, defaultdict

import numpy as np
from scipy import ndimage as nd

NONE = 255


def loops(edges):
    """Closed walks along the pixel edges of one province, which lies on the right hand."""
    after = defaultdict(list)
    for start, end in edges:
        after[start].append(end)
    while after:
        first = here = next(iter(after))
        walk, way = [first], None
        while True:
            ends = after[here]
            if len(ends) > 1 and way:                                      # two corners of the province touch: keep to the right
                ends.sort(key=lambda end: way[0] * (end[1] - here[1]) - way[1] * (end[0] - here[0]))
            there = ends.pop()
            if not ends:
                del after[here]
            way, here = (there[0] - here[0], there[1] - here[1]), there
            if here == first:
                break
            walk.append(here)
        yield walk


def soften(points, closed):
    """Take away the steps of the pixels, then the points that a straight line does not need. The ends of an open line stay."""
    line = np.array(points, float)
    if len(line) > 4:
        kernel = np.array([1, 3, 4, 3, 1]) / 12
        for _ in range(2):
            around = np.concatenate([line[-2:], line, line[:2]]) if closed else np.concatenate([2 * line[:1] - line[2:0:-1], line, 2 * line[-1:] - line[-2:-4:-1]])
            line = np.stack([np.convolve(around[:, axis], kernel, "valid") for axis in (0, 1)], 1)
        if not closed:
            line[0], line[-1] = points[0], points[-1]
    keep = np.zeros(len(line), bool)
    keep[[0, -1]] = True
    todo = [(0, len(line) - 1)]
    if closed:
        half = len(line) // 2
        keep[half] = True
        todo = [(0, half), (half, len(line) - 1)]
    while todo:
        a, b = todo.pop()
        if b - a < 2:
            continue
        way, between = line[b] - line[a], line[a + 1:b] - line[a]
        length = np.hypot(*way)
        off = np.abs(way[0] * between[:, 1] - way[1] * between[:, 0]) / length if length else np.hypot(*between.T)
        if off.max() > 0.3:
            middle = a + 1 + int(off.argmax())
            keep[middle] = True
            todo += [(a, middle), (middle, b)]
    return line[keep]


def trace(numbers, scale):
    """Shapes {number: path} and borders [(a, b, path)] with a < b; b is NONE at the sea. Pixels are multiplied by scale."""
    padded = np.pad(numbers.astype(int), 1, constant_values=NONE)
    edges, other, meet = defaultdict(list), {}, Counter()
    # (row, column) step to the neighbour, then start and end of the edge, clockwise round the pixel
    for step, start, end in (((-1, 0), (0, 0), (1, 0)), ((0, 1), (1, 0), (1, 1)), ((1, 0), (1, 1), (0, 1)), ((0, -1), (0, 1), (0, 0))):
        beside = np.roll(padded, (-step[0], -step[1]), (0, 1))
        for y, x in zip(*np.nonzero((padded != beside) & (padded != NONE))):
            a, b = (int(x) - 1 + start[0], int(y) - 1 + start[1]), (int(x) - 1 + end[0], int(y) - 1 + end[1])
            edges[int(padded[y, x])].append((a, b))
            other[a, b] = int(beside[y, x])
    sides = {frozenset(edge) for edge in other}
    for edge in sides:
        meet.update(edge)

    def text(line):
        return "L".join(f"{x * scale:.1f} {y * scale:.1f}" for x, y in line)

    shapes, done = {}, {}
    for number, mine in edges.items():
        path = ""
        for walk in loops(mine):
            corners = [i for i, point in enumerate(walk) if meet[point] > 2]
            first = corners[0] if corners else walk.index(min(walk))
            walk = walk[first:] + walk[:first] + [walk[first]]
            cuts = [i for i, point in enumerate(walk) if meet[point] > 2] if corners else [0, len(walk) - 1]
            whole = []
            for a, b in zip(cuts, cuts[1:]):
                part = tuple(walk[a:b + 1])
                key = min(part, part[::-1])
                if key not in done:
                    closed = not corners
                    done[key] = (sorted((number, other[part[0], part[1]])), soften(key[:-1] if closed else key, closed), closed)
                line = done[key][1]
                whole += list(line if key == part else line[::-1])[:None if done[key][2] else -1]
            path += "M" + text(whole) + "Z"
        shapes[number] = path
    return shapes, [(a, b, "M" + text(line) + ("Z" if closed else "")) for (a, b), line, closed in done.values()]


def tidy(numbers, least):
    """Give scraps smaller than `least` pixels to what lies round them."""
    result = numbers.copy()
    scrap = np.zeros(numbers.shape, bool)
    for number in np.unique(numbers):
        pieces, _ = nd.label(numbers == number)
        sizes = np.bincount(pieces.ravel())
        small = (sizes[pieces] < least) & (pieces > 0)
        if number != NONE and small.sum() == (numbers == number).sum():
            continue
        scrap |= small
    near = nd.distance_transform_edt(scrap, return_distances=False, return_indices=True)
    return result[near[0], near[1]]
