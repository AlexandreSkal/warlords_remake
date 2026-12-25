"""Film and contact sheet of each clip, and a film with the version before it (T313, T332).

python3 film.py <out dir of make_clips.py> <renders dir> <dir with the older <clip>.mp4, or -> [<clip> ...]
Renders first: render.py -- <renders dir> <clip> -90,30 -45,30 size=480
"""
import json, os, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw

P = 480


def write(path, ims, size):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % size, '-r', '24', '-i', '-', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', path], stdin=subprocess.PIPE)
    for i in ims: p.stdin.write(i.tobytes())
    p.stdin.close(); assert p.wait() == 0


def read(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout; n = 2 * P * P * 3
    return [Image.frombytes('RGB', (2 * P, P), raw[i:i + n]) for i in range(0, len(raw) - n + 1, n)]


src, out, old, *names = sys.argv[1:]; info = json.load(open(os.path.join(src, 'clips.json')))
for name in names or info:
    c = info[name]; side, front = ([Image.open(f).convert('RGB').resize((P, P), Image.LANCZOS) for f in sorted(Path(f'{out}/{name}_{v}').glob('*.png'))] for v in ('-90_30', '-45_30')); n = len(side); bg = side[0].getpixel((4, P // 2)); ours = []
    for a, b in zip(side, front): o = Image.new('RGB', (2 * P, P)); o.paste(a, (0, 0)); o.paste(b, (P, 0)); ours.append(o)
    seq = list(range(n)) * max(2, round(144 / n)) if c['loop'] else ([0] * 8 + list(range(n)) + [n - 1] * (24 if name == 'Death' else 8)) * 2
    write(f'{out}/{name}.mp4', (ours[i] for i in seq), (2 * P, P))
    if old != '-':
        was = read(os.path.join(old, name + '.mp4')); both = []
        for j, i in enumerate(seq):
            o = Image.new('RGB', (2 * P, 2 * P)); o.paste(was[j % len(was)], (0, 0)); o.paste(ours[i], (0, P)); d = ImageDraw.Draw(o); d.text((12, 10), 'BEFORE', fill='white', font_size=26); d.text((12, P + 10), 'NOW', fill='white', font_size=26); both.append(o)
        write(f'{out}/{name}-before-after.mp4', both, (2 * P, 2 * P))
    pick = [round(i * (n - 1) / 15) for i in range(16)]; s = 240; o = Image.new('RGB', (8 * s, 4 * s), bg)
    for v, frames in enumerate((side, front)):
        for j, i in enumerate(pick): o.paste(frames[i].resize((s, s), Image.LANCZOS), (j % 8 * s, (v * 2 + j // 8) * s))
    o.save(f'{out}/{name}-sheet.png'); print(name, n, 'frames')
