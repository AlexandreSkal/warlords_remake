"""Films and contact sheet of each clip, and the film beside the WBC2 sprites (T508, from the Battering Ram, T433).

python3 film.py <out dir of make_clips.py> <renders dir> [<clip> ...]
Renders first: render.py -- <renders dir> <clip> -90,30 -45,30
The -vs-wbc2 film holds WBC2 art: media folder only, never in git.
"""
import json, os, subprocess, sys
from pathlib import Path
from PIL import Image

REF = Path(os.environ.get('WBC2_REF', '/home/asantos/Projects/warlords/reverse-engineering'))      # extracted/ exists only in the primary checkout
sys.path.insert(0, str(REF / 'scripts'))
import rle_sprite

P, SHEET = 480, {'stand': ('', 2, 8), 'w': ('w', 16, 8), 'f': ('f', 16, 8), 'd': ('d', 12, 1)}     # file suffix, frames, directions

NAME = {'': 'Asca.rle', 'w': 'ASCAw.RLE', 'f': 'ASCAf.RLE', 'd': 'ASCAd.RLE'}


def write(path, ims, size):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % size, '-r', '24', '-i', '-', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', path], stdin=subprocess.PIPE)
    for i in ims: p.stdin.write(i.tobytes())
    p.stdin.close(); assert p.wait() == 0


def sprites(kind, bg):
    """The WBC2 frames seen from its side and from its front right. Death is one cloud of dust and splinters, the same from every side."""
    suffix, n, rows = SHEET[kind]; im = rle_sprite.decode((REF / f'extracted/xcr/GamePicts/{NAME[suffix]}').read_bytes()); w, h = im.width // n, im.height // rows; art = []
    for row in ((2, 3) if rows == 8 else (0, 0)):
        frames = []
        for i in range(n):
            c = im.crop((i * w, row * h, i * w + w, row * h + h)); c = c.resize((w * 5 // 2, h * 5 // 2), 0); o = Image.new('RGB', (P, P), bg); o.paste(c, ((P - c.width) // 2, (P - c.height) // 2), c); frames.append(o)
        art.append(frames)
    return art


src, out, *names = sys.argv[1:]; info = json.load(open(os.path.join(src, 'clips.json')))
for name in names or info:
    c = info[name]; side, front = ([Image.open(f).convert('RGB').resize((P, P), Image.LANCZOS) for f in sorted(Path(f'{out}/{name}_{v}').glob('*.png'))] for v in ('-90_30', '-45_30')); n = len(side); bg = side[0].getpixel((4, P // 2)); ours, both = [], []
    for a, b in zip(side, front): o = Image.new('RGB', (2 * P, P)); o.paste(a, (0, 0)); o.paste(b, (P, 0)); ours.append(o)
    seq = list(range(n)) * max(2, round(120 / n)) if c['loop'] else ([0] * 8 + list(range(n)) + [n - 1] * (24 if name == 'Death' else 12)) * 3
    write(f'{out}/{name}.mp4', (ours[i] for i in seq), (2 * P, P)); art = sprites(c['wbc2'], bg)
    for i in range(n):
        k = max(j for j, f in enumerate(c['wbc2Frames']) if f <= i + 1); o = Image.new('RGB', (2 * P, 2 * P)); o.paste(art[0][k], (0, 0)); o.paste(art[1][k], (P, 0)); o.paste(ours[i], (0, P)); both.append(o)
    write(f'{out}/{name}-vs-wbc2.mp4', (both[i] for i in seq), (2 * P, 2 * P))
    o = Image.new('RGB', (8 * 240, 240))
    for j in range(8): o.paste(both[round(j * (n - 1) / 7)].resize((240, 240)), (j * 240, 0))
    o.save(f'{out}/{name}-check.png')
    pick = [round(i * (n - 1) / 15) for i in range(16)]; s = 240; o = Image.new('RGB', (8 * s, 4 * s), bg)
    for v, frames in enumerate((side, front)):
        for j, i in enumerate(pick): o.paste(frames[i].resize((s, s), Image.LANCZOS), (j % 8 * s, (v * 2 + j // 8) * s))
    o.save(f'{out}/{name}-sheet.png'); print(name, n, 'frames')
