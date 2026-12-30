"""The sheet of moments of the thrown boulder (T679), from the pictures of moments.py. python3 sheet.py <pictures> <sheet.png>"""
import math, os, random, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

src, out = sys.argv[1:]; random.seed(4); W, H, FLOOR = 2900, 860, 700; pic = lambda n: Image.open(os.path.join(src, n + '.png')).convert('RGBA')
o = Image.new('RGBA', (W, H), (92, 84, 70, 255)); d = ImageDraw.Draw(o)
for _ in range(9000): x, y = random.random() * W, FLOOR - 95 + random.random() ** .8 * 190; k = random.randint(-14, 12); d.ellipse((x, y, x + random.randint(2, 9), y + random.randint(1, 4)), fill=(74 + k, 64 + k, 50 + k, 255))
o = o.filter(ImageFilter.GaussianBlur(1.2)); font = ImageFont.load_default(26); small = ImageFont.load_default(20)


def dust(x, y, r, strength, n=26, wide=1., colour=(158, 134, 106)):
    """A soft brown cloud of many small ones."""
    global o
    for _ in range(n):
        a, q = random.random() * 6.283, random.random() ** .6; e = r * random.uniform(.25, .6); px, py = x + math.cos(a) * r * q * wide, y + math.sin(a) * r * q * .7; k = random.randint(-14, 14); m = Image.new('RGBA', (int(e * 4),) * 2, tuple(c + k for c in colour) + (0,)); a_ = Image.new('L', m.size); ImageDraw.Draw(a_).ellipse((e, e, 3 * e, 3 * e), fill=int(255 * strength)); m.putalpha(a_.filter(ImageFilter.GaussianBlur(e * .45))); o.alpha_composite(m, (max(0, int(px - 2 * e)), max(0, int(py - 2 * e))))


def shadow(x, y, r, dark):
    m = Image.new('RGBA', (int(r * 4), int(r * 2.4)), (20, 16, 12, 0)); a = Image.new('L', m.size); ImageDraw.Draw(a).ellipse((r * .8, r * .7, r * 3.2, r * 1.7), fill=dark); m.putalpha(a.filter(ImageFilter.GaussianBlur(r * .18))); o.alpha_composite(m, (int(x - 2 * r), int(y - 1.2 * r)))


def stone(i, x, y): p = pic(f'stone-{i}'); o.alpha_composite(p, (int(x - 50), int(y - 50)))
def troll(f, x): shadow(x, FLOOR, 95, 150); p = pic(f'troll-{f:02d}'); o.alpha_composite(p, (int(x - 340), int(FLOOR - 340 - 161)))        # 161: from the ground to the middle of the picture


def clods(x, y, n, far):
    e = ImageDraw.Draw(o)
    for _ in range(n): a, r, q = random.uniform(3.4, 6.05), far * random.uniform(.35, 1), random.uniform(2, 8); px, py = x + math.cos(a) * r * 1.15, y + math.sin(a) * r * .75; e.polygon([(px + math.cos(b) * q * random.uniform(.6, 1.1), py + math.sin(b) * q * random.uniform(.6, 1.1)) for b in (0, 1.1, 2.3, 3.5, 4.8)], fill=(58, 44, 32, 255))


troll(14, 200); troll(21, 610); dust(735, FLOOR - 330, 26, .10, 10); troll(25, 1010)
way = [(1270, 335, 1), (1500, 262, 2), (1730, 285, 3)]
for i, (x, y, t) in enumerate(way):
    shadow(x, FLOOR, 36, 95)
    for k in range(9): dust(x - 34 - k * 13, y + (14 - i * 11) * k * .30, 12 + k * 1.9, .15 * (1 - k / 10) * (1.25 - i * .3), 7)
    stone(t, x, y)
shadow(2020, FLOOR, 60, 150); dust(2020, FLOOR - 26, 96, .20, 44, 1.25); stone(4, 2020, FLOOR - 40); dust(2020, FLOOR - 8, 62, .22, 22, 1.7); clods(2020, FLOOR - 22, 46, 150)
shadow(2370, FLOOR + 4, 44, 170); dust(2300, FLOOR - 20, 90, .08, 26, 1.5); stone(1, 2370, FLOOR - 30)
shadow(2690, FLOOR + 6, 40, 150); p = pic('stone-1').crop((0, 0, 100, 62)); o.alpha_composite(p, (2640, FLOOR - 42)); dust(2690, FLOOR + 14, 34, .10, 14, 1.6)
d = ImageDraw.Draw(o)
for x, t in ((200, '1  heaves it up'), (610, '2  hurls it over the shoulder'), (1010, '3  the hand is empty'), (1500, '4  low arc, turning, a thin tail of dust that is soon gone'), (2020, '5  strikes: dust and clods'), (2370, '6  rolls on a little, lies'), (2690, '7  sinks away after 2 s')): d.text((x, 790), t, font=small, fill=(240, 232, 216, 255), anchor='mm')
d.text((30, 24), 'orcs/troll: the thrown boulder, all at one scale', font=font, fill=(240, 232, 216, 255)); d.line((30, 832, 30 + 200 / 1.53 * 2, 832), fill=(240, 232, 216, 255), width=3); d.text((300, 832), '2 m in the game', font=small, fill=(240, 232, 216, 255), anchor='lm'); o.convert('RGB').save(out)
