"""Films and contact sheet of each clip, and the film beside the WBC2 sprites (T607, as the Peasant, T307).

python3 film.py <unit> <out dir of make_clips.py> <renders dir> [<clip> ...]
Renders first: render.py -- <renders dir> <clip> -90,30 -45,30
The -vs-wbc2 film holds WBC2 art: media folder only, never in git.
"""
import json, os, runpy, subprocess, sys
from pathlib import Path
from PIL import Image

REF = Path(os.environ.get('WBC2_REF', '/home/asantos/Projects/warlords/reverse-engineering'))      # extracted/ exists only in the primary checkout
sys.path.insert(0, str(REF / 'scripts'))
import rle_sprite

unit, src, out, *names = sys.argv[1:]; HERE = Path(__file__).resolve().parent; U = runpy.run_path(str(Path(os.environ.get('KIT_UNITS', HERE.parent)) / unit / 'rig/unit.py'))['U']
SHEET = {'stand': U['stands'], **U['sheets']}; SCALE = U.get('view', 3.6)                          # cells per direction row
P = 480


def cells(kind, row):
    name = f"{U['wbc2']}{'' if kind == 'stand' else kind}.rle".lower(); p = next(q for q in (REF / 'extracted/xcr/GamePicts').iterdir() if q.name.lower() == name)
    im = rle_sprite.decode(p.read_bytes()); one = kind in U.get('single', 'c'); h, w = im.height // (1 if one else 8), im.width // SHEET[kind]; row = 0 if one else row      # converting is drawn in one direction
    return [im.crop((i * w, row * h, (i + 1) * w, (row + 1) * h)) for i in range(SHEET[kind])]


def write(path, ims, size):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % size, '-r', '24', '-i', '-', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', path], stdin=subprocess.PIPE)
    for i in ims: p.stdin.write(i.tobytes())
    p.stdin.close(); assert p.wait() == 0


def sprites(kind, scale, bg):
    """The WBC2 frames seen from his side and from his front right, as big as ours."""
    art = []
    for row in (2, 3):
        body = cells('stand', row)[0].getchannel('A').point(lambda a: 255 if a == 255 else 0).getbbox(); z = U['height'] * .87 * scale / (body[3] - body[1]); frames = []
        for im in cells(kind, row):
            o = Image.new('RGB', (P, P), bg); big = im.resize((round(im.width * z), round(im.height * z)), 0); o.paste(big, ((P - big.width) // 2, (P - big.height) // 2 + round(.05 * P)), big); frames.append(o)
        art.append(frames)
    return art


info = json.load(open(os.path.join(src, 'clips.json')))
for name in names or info:
    c = info[name]; side, front = ([Image.open(f).convert('RGB').resize((P, P), Image.LANCZOS) for f in sorted(Path(f'{out}/{name}_{v}').glob('*.png'))] for v in ('-90_30', '-45_30')); n = len(side); bg = side[0].getpixel((4, P - 4))
    ours = []
    for a, b in zip(side, front): o = Image.new('RGB', (2 * P, P)); o.paste(a, (0, 0)); o.paste(b, (P, 0)); ours.append(o)
    seq = list(range(n)) * max(2, round(96 / n)) if c['loop'] else ([0] * 8 + list(range(n)) + [n - 1] * (24 if name in ('Death', 'Burst') else 12)) * (2 if n > 50 else 3)
    write(f'{out}/{name}.mp4', (ours[i] for i in seq), (2 * P, P))
    if c['wbc2'] in SHEET and name != 'Idle':
        art = sprites(c['wbc2'], P / SCALE, bg); both = []
        for i in range(n):
            k = max(j for j, f in enumerate(c['wbc2Frames']) if f <= i + 1); o = Image.new('RGB', (2 * P, 2 * P)); o.paste(art[0][k], (0, 0)); o.paste(art[1][k], (P, 0)); o.paste(ours[i], (0, P)); both.append(o)
        write(f'{out}/{name}-vs-wbc2.mp4', (both[i] for i in seq), (2 * P, 2 * P))
        o = Image.new('RGB', (8 * 240, 240))
        for j in range(8): o.paste(both[round(j * (n - 1) / 7)].resize((240, 240)), (j * 240, 0))
        o.save(f'{out}/{name}-check.png')
    pick = [round(i * (n - 1) / 15) for i in range(16)] if n > 16 else list(range(n)) if n > 8 else [0]; s = 200; rows = (len(pick) + 7) // 8; o = Image.new('RGB', (8 * s, 2 * rows * s), bg)
    for v, frames in enumerate((side, front)):
        for j, i in enumerate(pick): o.paste(frames[i].resize((s, s), Image.LANCZOS), (j % 8 * s, (v * rows + j // 8) * s))
    o.save(f'{out}/{name}-sheet.png'); print(name, n, 'frames')
