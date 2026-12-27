"""Film and contact sheet of each clip (T510; from the Eagle, T355). python3 film.py <out dir of make_clips.py> <renders dir> [<clip> ...]
Renders first: render.py -- <renders dir> <clip> -70,8 -45,38. Left: from the side; right: the game camera.
"""
import json, os, subprocess, sys
from pathlib import Path
from PIL import Image

P = 480; src, out, *names = sys.argv[1:]; info = json.load(open(os.path.join(src, 'clips.json')))
for name in names or info:
    c = info[name]; side, game = ([Image.open(f).convert('RGB').resize((P, P), Image.LANCZOS) for f in sorted(Path(f'{out}/{name}_{v}').glob('*.png'))] for v in ('-70_8', '-45_38')); n = len(side)
    assert n == len(game) == c['frames'][1] - c['loop'], f'{name}: {n} and {len(game)} pictures'
    seq = list(range(n)) * max(2, round(144 / n)) if c['loop'] else ([0] * 8 + list(range(n)) + [n - 1] * (24 if name == 'Death' else 8)) * 2
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{2 * P}x{P}', '-r', str(c['fps']), '-i', '-', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', f'{out}/{name}.mp4'], stdin=subprocess.PIPE)
    for i in seq: o = Image.new('RGB', (2 * P, P)); o.paste(side[i], (0, 0)); o.paste(game[i], (P, 0)); p.stdin.write(o.tobytes())
    p.stdin.close(); assert p.wait() == 0
    s = 240; o = Image.new('RGB', (8 * s, 4 * s))
    for v, frames in enumerate((side, game)):
        for j in range(16): o.paste(frames[round(j * (n - 1) / 15)].resize((s, s), Image.LANCZOS), (j % 8 * s, (v * 2 + j // 8) * s))
    o.save(f'{out}/{name}-sheet.png'); print(name, n, 'frames')
