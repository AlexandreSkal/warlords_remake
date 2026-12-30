"""The sheet of moments of the thrown boulder (T679), from the pictures of moments.py and scene.py, and with a third name the picture in the camera of the match. python3 sheet.py <pictures> <sheet.png> [in-game.png]"""
import json, math, os, random, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

src, out, *game = sys.argv[1:]; random.seed(4); W, H, FLOOR = 3260, 860, 700; pic = lambda n: Image.open(os.path.join(src, n + '.png')).convert('RGBA')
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


def clods(x, y, n, far, size=1., near=.30):
    """Pieces of earth, lit from the left: a few big ones, many small."""
    e = ImageDraw.Draw(o)
    for i in range(n):
        a, r, q = random.uniform(3.3, 6.1), far * random.uniform(near, 1) ** .8, (random.uniform(7, 11) if i % 7 == 0 else random.uniform(1.5, 4.5)) * size; px, py = x + math.cos(a) * r, y + math.sin(a) * r * .85; turn = random.random() * 6; k = random.randint(-10, 14)
        e.polygon([(px + math.cos(b + turn) * q * random.uniform(.65, 1.1), py + math.sin(b + turn) * q * random.uniform(.55, 1.)) for b in (0, .9, 1.9, 3., 4.1, 5.2)], fill=(56 + k, 42 + k, 30 + k, 255))
        if q > 5: e.polygon([(px - q * .55, py - q * .1), (px - q * .1, py - q * .65), (px + q * .35, py - q * .35), (px - q * .05, py)], fill=(98 + k, 78 + k, 58 + k, 255))


def strike(x, y, foot, r):
    """Where it hits a body: a torn puff with a dark lower edge, no wider than the one it hits, and earth thrown up."""
    for i in range(16): a = i / 16 * 6.283; dust(x + math.cos(a) * r * .55, y + math.sin(a) * r * .45, r * .30, .20, 6, 1, (112, 92, 70))
    for i in range(10): a = random.random() * 6.283; dust(x + math.cos(a) * r * .5, y - r * .15 + math.sin(a) * r * .4, r * .26, .24, 6, 1, (170, 146, 116))
    clods(x, y + r * .1, 40, r * 1.25, r / 80, .5); dust(x, foot, r * .45, .16, 12, 2.)


troll(14, 200); troll(21, 610); dust(735, FLOOR - 330, 26, .10, 10); troll(25, 1010)
way = [(1270, 335, 1), (1500, 262, 2), (1730, 285, 3)]
for i, (x, y, t) in enumerate(way):
    shadow(x, FLOOR, 36, 95)
    for k in range(9): dust(x - 34 - k * 13, y + (14 - i * 11) * k * .30, 12 + k * 1.9, .15 * (1 - k / 10) * (1.25 - i * .3), 7)
    stone(t, x, y)
shadow(2100, FLOOR, 75, 150); p = pic('dwarf-struck'); o.alpha_composite(p, (2100 - 260, FLOOR - 260 - 78)); strike(2050, FLOOR - 105, FLOOR, 78); stone(4, 2022, FLOOR - 112); dust(2060, FLOOR - 85, 34, .22, 14)
shadow(2430, FLOOR, 44, 150); clods(2430, FLOOR - 6, 16, 62, .6); dust(2430, FLOOR - 8, 44, .16, 20, 1.5); stone(3, 2430, FLOOR - 30); dust(2430, FLOOR + 8, 32, .18, 12, 1.6)
shadow(2760, FLOOR + 4, 44, 170); dust(2690, FLOOR - 8, 34, .08, 14, 1.8); stone(1, 2760, FLOOR - 30)
shadow(3070, FLOOR + 6, 40, 130); p = pic('stone-1'); m = p.getchannel('A'); e = ImageDraw.Draw(m); e.polygon([(0, 100)] + [(i * 5, 60 + 5 * math.sin(i * 1.3) + random.randint(-3, 3) - abs(i - 10) * .5) for i in range(21)] + [(100, 100)], fill=0); p.putalpha(m); o.alpha_composite(p, (3020, FLOOR - 42)); clods(3070, FLOOR + 24, 26, 44, .5); dust(3070, FLOOR + 20, 26, .12, 14, 1.8)
d = ImageDraw.Draw(o)
for x, t in ((200, '1  heaves it up'), (610, '2  hurls it over the shoulder'), (1010, '3  the hand is empty'), (1500, '4  low arc, turning, a thin tail of dust that is soon gone'), (2090, '5  strikes one: dust and clods'), (2430, '6  a miss: less, on the ground'), (2760, '7  rolls on a little, lies'), (3070, '8  sinks away after 2 s')): d.text((x, 790), t, font=small, fill=(240, 232, 216, 255), anchor='mm')
d.text((30, 24), 'orcs/troll: the thrown boulder, all at one scale', font=font, fill=(240, 232, 216, 255)); d.line((30, 832, 30 + 200 / 1.53 * 2, 832), fill=(240, 232, 216, 255), width=3); d.text((300, 832), '2 m in the game', font=small, fill=(240, 232, 216, 255), anchor='lm'); o.convert('RGB').save(out)

if game:                                                                         # the same dust and earth on the picture of scene.py
    o = pic('scene'); at = json.load(open(os.path.join(src, 'where.json'))); m = at['metre']
    for i, (x, y) in enumerate(at['tail'][1:]): dust(x, y, m * (.10 + .012 * i), .13 * (1 - i / 12), 7)
    (x, y), (_, foot) = at['hit'], at['foot']; ball = o.crop([int(v) for v in (x - m * .3, y - m * .3, x + m * .3, y + m * .3)]); k = Image.new('L', ball.size); ImageDraw.Draw(k).ellipse((m * .03, m * .03, m * .57, m * .57), fill=235)
    strike(x, y, foot, m * .62); o.paste(ball, (int(x - m * .3), int(y - m * .3)), k.filter(ImageFilter.GaussianBlur(3))); o.convert('RGB').save(game[0])
