"""Our clip beside the WBC2 sheet, same direction and moment of the beat (T563; from the Firebat, T541).

python3 versus.py <checkout with reverse-engineering/extracted> <renders dir of render.py> [<clip> ...]
"""
import subprocess, sys
from pathlib import Path
from PIL import Image
root, out, *names = sys.argv[1:]; sys.path[:0] = [root + '/reverse-engineering/scripts']
from rle_sprite import decode
from film import pictures
P = 480
SHEETS = {'Idle': ('Aaha.rle', 16, 0, 1), 'Run': ('AAHAw.RLE', 16, 5, 2), 'Attack': ('AAHAf.RLE', 16, 0, 1)}      # file, frames, the one that matches our first, times in the clip
for name in names or SHEETS:
    file, count, first, times = SHEETS[name]; sheet = decode(open(f'{root}/reverse-engineering/extracted/xcr/GamePicts/{file}', 'rb').read()); w, h = sheet.width // count, sheet.height // 8
    ours = [p.resize((P, P), Image.LANCZOS) for p in pictures(out, name, '-45_38')]; n = len(ours); theirs = []
    for i in range(count):
        s = sheet.crop((i * w, 3 * h, i * w + w, 3 * h + h)); s.putalpha(s.getchannel('A').point(lambda v: 255 if v == 255 else 0)); k = P / w; s = s.resize((P, round(h * k)), Image.NEAREST)
        o = Image.new('RGB', (P, P), (140, 150, 140)); o.paste(s, (0, (P - s.height) // 2), s); theirs.append(o)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{2 * P}x{P}', '-r', '24', '-i', '-', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', f'{out}/{name}-vs-wbc2.mp4'], stdin=subprocess.PIPE)
    strip = Image.new('RGB', (8 * 240, 480))
    for i in range(n * 3):
        i %= n; j = (first + int(i * times * count / n)) % count; o = Image.new('RGB', (2 * P, P)); o.paste(ours[i], (0, 0)); o.paste(theirs[j], (P, 0)); p.stdin.write(o.tobytes())
    p.stdin.close(); assert p.wait() == 0
    for q in range(8): i = q * n // times // 8; strip.paste(ours[i].resize((240, 240)), (q * 240, 0)); strip.paste(theirs[(first + int(i * times * count / n)) % count].resize((240, 240)), (q * 240, 240))
    strip.save(f'{out}/{name}-vs-wbc2.png'); print(name, n, 'frames beside', count)
