"""Paint each posed bat inside its own large piece of the battle, then put it back (T671).
python3 battle_crops.py cut <plate.png> <folder> <bat.png,x,y,dx,dy> ...     writes crop-N.png (1254 px for 400 px of the battle)
python3 battle_crops.py join <plate.png> <folder> <out.png> <the same bats>   takes painted-N.png; only the bat and its shadow go in"""
import os, sys
import numpy as np
from PIL import Image, ImageFilter
what, plate, to, *rest = sys.argv[1:]; N = 1254; out = rest.pop(0) if what == 'join' else None; base = Image.open(plate).convert('RGB')
for i, b in enumerate(rest):
    f, *n = b.split(','); x, y, dx, dy = map(int, n); p = np.asarray(Image.open(f).convert('RGBA').resize((N, N), Image.LANCZOS), 'f4'); dark = (p[..., :3].max(-1) < 8) & (p[..., 3] < 250); k = N / 400
    a = np.where(dark, 0, p[..., 3]) / 255; s = np.where(dark & (p[..., 3] > 12), p[..., 3], 0) / 255 * 1.1; s = np.roll(s, (round(dy * k), round(dx * k)), (0, 1)).clip(0, .62)
    if what == 'cut':
        c = np.asarray(base.crop((x, y, x + 400, y + 400)).resize((N, N), Image.LANCZOS), 'f4'); c = c * (1 - s[..., None]) + np.array((22, 17, 13)) * s[..., None]; c = c * (1 - a[..., None]) + p[..., :3] * a[..., None]
        Image.fromarray(c.clip(0, 255).astype('u1')).save(f'{to}/crop-{i}.png')
    else:
        m = Image.fromarray(((np.maximum(a, s) > .06) * 255).astype('u1')).filter(ImageFilter.MaxFilter(25)).filter(ImageFilter.GaussianBlur(7)).resize((400, 400), Image.LANCZOS)
        base.paste(Image.open(f'{to}/painted-{i}.png').convert('RGB').resize((400, 400), Image.LANCZOS), (x, y), m)
if out: base.save(out)
