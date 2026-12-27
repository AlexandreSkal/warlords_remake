"""Film and contact sheet of each clip (T541; from the Dragon, T510). python3 film.py <out dir of make_clips.py> <renders dir> [<clip> ...]

Renders first: render.py -- <renders dir> <clip> -70,8 -45,38. Left: from the side; right: the game camera.
The fire of Attack and Burst is a stand-in made of the flames of content/effects/fire-lick.png, only in the film: the real one is an effect in Unreal.
"""
import json, math, os, random, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image

P = 480; LICK = Path(__file__).resolve().parents[5] / 'content/effects/fire-lick.png'


def flames():
    """The flames, each as premultiplied colour and cover: dark red at the edge, pale yellow in the heart."""
    px = np.asarray(Image.open(LICK).convert('RGB'), np.float32) / 255; out = []
    for i in range(0, 64, 4):
        x, y = i % 8 * 256, i // 8 * 512; c = px[y:y + 512, x:x + 256]; light, heat = np.clip(c[..., 0] * 1.25, 0, 1), c[..., 1]
        ramp = np.stack([np.interp(light, (0, .35, .75, 1), v) for v in ((.45, .95, 1, 1), (.05, .30, .66, .92), (.01, .03, .12, .50))], -1); cover = np.clip(heat * 2.2, 0, 1) * np.clip(.35 + light * 1.6, 0, 1)
        out.append(Image.fromarray((np.dstack([ramp, cover]) * 255).astype(np.uint8), 'RGBA'))
    return out


def ball(size, frame, seed, strength=1.0, count=19):
    """Flames that leave one point to all sides: a ball of fire `size` pixels wide."""
    rnd = random.Random(seed); o = Image.new('RGBA', (size, size)); all_ = ball.flames = getattr(ball, 'flames', None) or flames()
    for i in range(count):
        k = all_[(frame + rnd.randrange(16)) % 16]; h = int(size * rnd.uniform(.50, .80)); w = int(h * rnd.uniform(.55, .75)); t = Image.new('RGBA', (size, size)); t.paste(k.resize((max(w, 1), max(h, 1)), Image.LANCZOS), ((size - w) // 2, size // 2 - int(h * .82)))
        o.alpha_composite(t.rotate(i * 360 / count + rnd.uniform(-14, 14), Image.BICUBIC))
    if strength < 1: o.putalpha(o.getchannel('A').point(lambda v: int(v * strength)))
    return o


def pictures(out, name, view):
    """The rendered frames of a clip, with the stand-in fire on them."""
    pics = [Image.open(f).convert('RGB') for f in sorted(Path(f'{out}/{name}_{view}').glob('*.png'))]; spot = Path(f'{out}/{name}.json')
    if not spot.exists(): return pics
    d = json.loads(spot.read_text()); ev = json.loads((Path(out) / 'clips.json').read_text())[name]['events']; az, el = (math.radians(float(x)) for x in view.split('_')); size = pics[0].width; px = size / d['scale']
    right = np.array((math.cos(az), math.sin(az), 0)); back = np.array((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))); up = np.cross(back, right)
    def put(f, at, metres, seed, strength=1.0):
        q = np.array(at) - (0, 0, d['middle']); n = max(int(metres * px), 4); x, y = size / 2 + q @ right * px, size / 2 - q @ up * px; im = pics[f - 1].convert('RGBA'); b = Image.new('RGBA', im.size); b.paste(ball(n, f, seed, strength), (int(x - n / 2), int(y - n / 2))); im.alpha_composite(b); pics[f - 1] = im.convert('RGB')
    if 'fire' in ev:                                                                        # leaves the mouth and meets its enemy 0.6 m further on `hit`, where it bursts
        s = d['spots'][str(ev['fire'])]; a, aim = np.array(s['mouth']), np.array(s['aim']); steps = ev['hit'] - ev['fire']
        put(ev['fire'] - 1, d['spots'][str(ev['fire'] - 1)]['mouth'], .16, 3)
        for i in range(steps + 1): put(ev['fire'] + i, a + aim * (.08 + .52 * i / steps), .30 + .05 * i, 3)
        for i, (m, k) in enumerate(((.75, .9), (.9, .6), (.95, .3)), 1): put(ev['hit'] + i, a + aim * .62, m, 5, k)
    if 'burst' in ev:
        at = np.array(d['spots'][str(ev['burst'])]['body']) + (0, .1, 0)
        for i, (m, k) in enumerate(((.7, .8), (1.5, 1), (2.1, 1), (2.5, .95), (2.7, .75), (2.8, .5), (2.8, .28), (2.8, .1)), -1):
            if ev['burst'] + i <= len(pics): put(ev['burst'] + i, at, m, 9, k)
    return pics


def main():
    src, out, *names = sys.argv[1:]; info = json.load(open(os.path.join(src, 'clips.json'))); Path(out, 'clips.json').write_text(json.dumps(info))
    for name in names or info:
        c = info[name]; side, game = ([p.resize((P, P), Image.LANCZOS) for p in pictures(out, name, v)] for v in ('-70_8', '-45_38')); n = len(side)
        assert n == len(game) == c['frames'][1] - c['loop'], f'{name}: {n} and {len(game)} pictures'
        seq = list(range(n)) * max(2, round(144 / n)) if c['loop'] else ([0] * 8 + list(range(n)) + [n - 1] * (24 if name == 'Death' else 10)) * 3
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{2 * P}x{P}', '-r', str(c['fps']), '-i', '-', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', f'{out}/{name}.mp4'], stdin=subprocess.PIPE)
        for i in seq: o = Image.new('RGB', (2 * P, P)); o.paste(side[i], (0, 0)); o.paste(game[i], (P, 0)); p.stdin.write(o.tobytes())
        p.stdin.close(); assert p.wait() == 0
        s = 240; o = Image.new('RGB', (8 * s, 4 * s))
        for v, frames in enumerate((side, game)):
            for j in range(16): o.paste(frames[round(j * (n - 1) / 15)].resize((s, s), Image.LANCZOS), (j % 8 * s, (v * 2 + j // 8) * s))
        o.save(f'{out}/{name}-sheet.png'); print(name, n, 'frames')


if __name__ == '__main__': main()
