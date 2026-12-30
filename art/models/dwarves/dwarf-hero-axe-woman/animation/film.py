"""Films and contact sheet of each clip, and the film beside the WBC2 sprites (T609, from T588).

python3 film.py <out dir of make_clips.py> <renders dir> [<clip> ...]
Renders first: render.py -- <renders dir> <clip> -90,30 -45,30 45,30
Convert: 0,30 -45,30 45,30, because its sheet has one direction only, with the face to the camera.
Her side, her front right (the two the WBC2 film uses) and her front left, where the banner faces the camera.
The -vs-wbc2 film holds WBC2 art: media folder only, never in git.
"""
import json, os, subprocess, sys
from pathlib import Path
from PIL import Image

REF = Path(os.environ.get('WBC2_REF', '/home/asantos/Projects/warlords/reverse-engineering'))      # extracted/ exists only in the primary checkout
sys.path.insert(0, str(REF / 'scripts'))
import rle_sprite

SHEET = {'w': 16, 'f': 16, 'd': 16, 'a': 16, 'stand': 16, 'c': 31}                 # cells per direction row; sheet c has one row
P = 480


def cells(kind, row):
    im = rle_sprite.decode((REF / 'extracted/xcr/GamePicts' / f"ADHX{'f' if kind == 'stand' else kind}.RLE").read_bytes()); rows = 1 if kind == 'c' else 8; row %= rows; h, w = im.height // rows, im.width // SHEET[kind]
    return [im.crop((i * w, row * h, (i + 1) * w, (row + 1) * h)) for i in range(SHEET[kind])]


def write(path, ims, size):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % size, '-r', '24', '-i', '-', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', path], stdin=subprocess.PIPE)
    for i in ims: p.stdin.write(i.tobytes())
    p.stdin.close(); assert p.wait() == 0


def sprites(kind, scale, bg):
    """The WBC2 frames seen from his side and front right, as big as ours."""
    art = []
    for row in (0,) if kind == 'c' else (2, 3):
        body = cells('stand', row)[0].getchannel('A').point(lambda a: 255 if a == 255 else 0).getbbox(); z = 2.10 * scale / (body[3] - body[1]); frames = []
        for im in cells(kind, row):
            o = Image.new('RGB', (P, P), bg); big = im.resize((round(im.width * z), round(im.height * z)), 0); o.paste(big, ((P - big.width) // 2, (P - big.height) // 2 + round(.05 * P)), big); frames.append(o)
        art.append(frames)
    return art


src, out, *names = sys.argv[1:]; info = json.load(open(os.path.join(src, 'clips.json')))
for name in names or info:
    c = info[name]; side, front, left = ([Image.open(f).convert('RGB').resize((P, P), Image.LANCZOS) for f in sorted(Path(f'{out}/{name}_{v}').glob('*.png'))] for v in ('0_30' if name == 'Convert' else '-90_30', '-45_30', '45_30')); n = len(side); bg = side[0].getpixel((4, P - 4))
    ours = []
    for views in zip(side, front, left):
        o = Image.new('RGB', (3 * P, P)); ours.append(o)
        for j, v in enumerate(views): o.paste(v, (j * P, 0))
    seq = list(range(n)) * max(2, round(96 / n)) if c['loop'] else ([0] * 8 + list(range(n)) + [n - 1] * (24 if name == 'Death' else 12)) * 3
    write(f'{out}/{name}.mp4', (ours[i] for i in seq), (3 * P, P))
    if c['wbc2'] in SHEET and name != 'Idle':
        art = sprites(c['wbc2'], P / ({'Death': 4.2, 'Attack': 3.4, 'Convert': 4.0}.get(name, 3.0)), bg); both = []
        for i in range(n):
            k = max(j for j, f in enumerate(c['wbc2Frames']) if f <= i + 1); w = len(art) * P; o = Image.new('RGB', (w, 2 * P))
            for j, frames in enumerate(art): o.paste(frames[k], (j * P, 0))
            o.paste(ours[i].crop((0, 0, w, P)), (0, P)); both.append(o)
        write(f'{out}/{name}-vs-wbc2.mp4', (both[i] for i in seq), both[0].size)
        w = 120 * len(art); o = Image.new('RGB', (8 * w, 240))
        for j in range(8): o.paste(both[round(j * (n - 1) / 7)].resize((w, 240)), (j * w, 0))
        o.save(f'{out}/{name}-check.png')
    pick = [round(i * (n - 1) / 15) for i in range(16)] if n > 16 else list(range(n)) if n > 8 else [0]; s = 200; rows = (len(pick) + 7) // 8; o = Image.new('RGB', (8 * s, 3 * rows * s), bg)
    for v, frames in enumerate((side, front, left)):
        for j, i in enumerate(pick): o.paste(frames[i].resize((s, s), Image.LANCZOS), (j % 8 * s, (v * rows + j // 8) * s))
    o.save(f'{out}/{name}-sheet.png'); print(name, n, 'frames')
