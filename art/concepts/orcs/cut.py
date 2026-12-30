# From the big drawings to the files of the Hub (T633): cut.py <drawing.jpg> <out folder> sheet | figures <name>...
#   sheet: sheet.png 2560 wide and character-front.png, the first figure alone on a white square
#   figures: every figure on a white square of 2048, one scale and one ground line, named from left to right ("-" leaves one out)
# --rows: upper row first, then the lower one. --free: no common ground line, each in the middle. --even: all on the height of the first.
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter


def white(src):
    """Some drawings come with a transparent background"""
    im = Image.open(src).convert('RGBA'); return Image.alpha_composite(Image.new('RGBA', im.size, 'white'), im).convert('RGB')


def blobs(im, want, rows=False, near=5):
    """Masks of the largest figures on the white, from left to right; loose bits go to the figure whose frame they are in"""
    small = im.resize((im.width // 4, im.height // 4)).convert('L').point(lambda v: 255 if v < 236 else 0).filter(ImageFilter.MaxFilter(near))
    found = []
    while True:
        a = np.asarray(small); ys, xs = np.nonzero(a == 255)
        if not len(xs): break
        ImageDraw.floodfill(small, (int(xs[0]), int(ys[0])), 128); m = np.asarray(small) == 128; small = small.point(lambda v: 0 if v == 128 else v)
        if m.sum() > 40: found.append(m)
    found.sort(key=lambda m: -m.sum()); big, rest = found[:want], found[want:]
    if near > 1 and (len(found) < want or big[-1].sum() < big[0].sum() / 12): return blobs(im, want, rows, near - 2)  # two figures nearly touch
    box = lambda m: (*np.where(m.any(0))[0][[0, -1]], *np.where(m.any(1))[0][[0, -1]])
    frames = [box(m) for m in big]
    for m in rest:
        x0, x1, y0, y1 = box(m)
        for i, (a, b, c, d) in enumerate(frames):
            if a - 4 <= x0 and x1 <= b + 4 and c - 40 <= y0 and y1 <= d + 40: big[i] = big[i] | m; break
        else: print('left out', box(m))
    mid = lambda m: (box(m)[0] + box(m)[1]) / 2
    return sorted(big, key=(lambda m: ((box(m)[2] + box(m)[3]) / 2 > small.height / 2, mid(m))) if rows else mid)


def alone(im, m):
    keep = Image.fromarray((m * 255).astype('uint8')).filter(ImageFilter.MaxFilter(3)); b = [v * 4 for v in keep.getbbox()]
    c = Image.composite(im, Image.new('RGB', im.size, 'white'), keep.resize(im.size, Image.BILINEAR)).crop(b)
    a = np.asarray(c).astype(float); a = np.where(a.min(2, keepdims=True) > 246, 255, a); return Image.fromarray(a.astype('uint8'))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]; flags = set(sys.argv[1:]) - set(args)
    src, out, kind, names = args[0], args[1], args[2], args[3:]; im = white(src); os.makedirs(out, exist_ok=True)
    if kind == 'sheet':
        im.resize((2560, round(2560 * im.height / im.width)), Image.LANCZOS).save(out + '/sheet.png'); figs = [alone(im, blobs(im, 3)[0])]; names = ['character-front']; flags.add('--free')
    else: figs = [alone(im, m) for m in blobs(im, len(names), rows='--rows' in flags)]
    print([f.size for f in figs])
    if '--even' in flags: figs = [f.resize((round(f.width * figs[0].height / f.height), figs[0].height), Image.LANCZOS) for f in figs]
    z = min(1860 / max(f.height for f in figs), 1900 / max(f.width for f in figs)); h = max(f.height for f in figs) * z
    ground = 1024 + h / 2
    for f, n in zip(figs, names):
        if n == '-': continue
        c = f.resize((round(f.width * z), round(f.height * z)), Image.LANCZOS); o = Image.new('RGB', (2048, 2048), 'white')
        o.paste(c, ((2048 - c.width) // 2, round(1024 - c.height / 2 if '--free' in flags else ground - c.height))); o.save(f'{out}/{n}.png')


main()
