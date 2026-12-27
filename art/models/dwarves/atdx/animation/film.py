"""Film and contact sheet of each clip, and the film beside the WBC2 sprites (T559; from the Battering Ram, T433, and the Firebat, T541).

python3 film.py <out dir of make_clips.py> <renders dir> [<clip> ...]        renders first: render.py -- <renders dir> <clip> -90,8 -45,38
Left: from its right side; right: the game camera. The pictures of Burst, with its lightning, come from orb.py and orb_film.py (T565).
The -vs-wbc2 film holds WBC2 art: media folder only, never in git.
"""
import json, os, subprocess, sys
from pathlib import Path
from PIL import Image
REF = Path(os.environ.get('WBC2_REF', Path.home() / 'Projects/warlords/reverse-engineering')); sys.path.insert(0, str(REF / 'scripts'))      # extracted/ exists only in the primary checkout
import rle_sprite
P = 480
SHEET = {'Idle': ('', 2, 1), 'Walk': ('w', 13, 1), 'Run': ('w', 13, 1), 'Attack': ('f', 16, 1), 'Death': ('d', 12, 0), 'Burst': ('d', 12, 0)}   # file, frames, has directions


def sprites(name, bg):
    suffix, n, ways = SHEET[name]; im = rle_sprite.decode((REF / f'extracted/xcr/GamePicts/ATDX{suffix}.RLE').read_bytes()); w, h = im.width // n, im.height // (8 if ways else 1); art = []
    for row in ((2, 3) if ways else (0, 0)):
        frames = []
        for i in range(n): c = im.crop((i * w, row * h, i * w + w, row * h + h)); c = c.resize((w * 2, h * 2), 0); o = Image.new('RGB', (P, P), bg); o.paste(c, ((P - c.width) // 2, (P - c.height) // 2), c); frames.append(o)
        art.append(frames)
    return art


def write(path, ims, size):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % size, '-r', '24', '-i', '-', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', path], stdin=subprocess.PIPE)
    for i in ims: p.stdin.write(i.tobytes())
    p.stdin.close(); assert p.wait() == 0


src, out, *names = sys.argv[1:]; info = json.load(open(os.path.join(src, 'clips.json')))
for name in names or info:
    c = info[name]; views = [[Image.open(f).convert('RGB').resize((P, P), Image.LANCZOS) for f in sorted(Path(f'{out}/{name}_{v}').glob('*.png'))] for v in ('-90_8', '-45_38')]; n = len(views[0]); assert n == len(views[1]) == c['frames'][1] - c['loop'], name
    bg = views[1][0].getpixel((4, 4)); art = sprites(name, bg); ours, both = [], []; k = len(art[0]); start = c.get('events', {}).get('burst', 1) - 1
    for i in range(n):
        o = Image.new('RGB', (2 * P, P)); [o.paste(v[i], (j * P, 0)) for j, v in enumerate(views)]; ours.append(o); t = Image.new('RGB', (2 * P, 2 * P), bg); t.paste(o, (0, P))
        if name == 'Idle': j = 0
        elif c['loop']: j = i * k // n
        elif name in ('Death', 'Burst'): j = min((i - start) * (k if name == 'Death' else 1) // (n if name == 'Death' else 1), k - 1)
        else: j = min(i * k // n, k - 1)
        [t.paste(a[j], (q * P, 0)) for q, a in enumerate(art) if j >= 0]; both.append(t)
    seq = list(range(n)) * max(2, round(144 / n)) if c['loop'] else ([0] * 8 + list(range(n)) + [n - 1] * (24 if name == 'Death' else 10)) * 3
    write(f'{out}/{name}.mp4', (ours[i] for i in seq), (2 * P, P)); write(f'{out}/{name}-vs-wbc2.mp4', (both[i] for i in seq), (2 * P, 2 * P)); s = 240; o = Image.new('RGB', (8 * s, 4 * s))
    for v, frames in enumerate(views):
        for j in range(16): o.paste(frames[round(j * (n - 1) / 15)].resize((s, s), Image.LANCZOS), (j % 8 * s, (v * 2 + j // 8) * s))
    o.save(f'{out}/{name}-sheet.png'); o = Image.new('RGB', (8 * s, s))
    for j in range(8): o.paste(both[round(j * (n - 1) / 7)].resize((s, s)), (j * s, 0))
    o.save(f'{out}/{name}-check.png'); print(name, n, 'frames')
    if name == 'Burst':                                                           # the game camera alone, large: as it is, then at a third of the speed
        big = [Image.open(f).convert('RGB') for f in sorted(Path(f'{out}/{name}_-45_38').glob('*.png'))]; hold = [n - 1] * 14; write(f'{out}/{name}-large.mp4', (big[i] for i in ([0] * 8 + list(range(n)) + hold) * 2 + [0] * 8 + [i for i in range(n) for _ in range(3)] + hold), big[0].size)
