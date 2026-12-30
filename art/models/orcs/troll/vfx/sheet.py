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


def burst(x, y, r, back):
    """The dust of the blow: torn, thrown up and back, back is -1 when he is thrown to the right."""
    for i in range(22): a = random.uniform(-.7, 1.9); q = r * random.uniform(.15, 1.) ** .8; dust(x + back * math.cos(a) * q * .95, y - math.sin(a) * q, r * random.uniform(.12, .30), random.uniform(.24, .42), 6, 1, random.choice([(112, 92, 70), (148, 124, 96), (172, 148, 118)]))


troll(14, 200); troll(21, 610); dust(735, FLOOR - 330, 26, .10, 10); troll(25, 1010)
way = [(1270, 335, 1), (1500, 262, 2), (1730, 285, 3)]
for i, (x, y, t) in enumerate(way):
    shadow(x, FLOOR, 36, 95)
    for k in range(9): dust(x - 34 - k * 13, y + (14 - i * 11) * k * .30, 12 + k * 1.9, .15 * (1 - k / 10) * (1.25 - i * .3), 7)
    stone(t, x, y)
at = json.load(open(os.path.join(src, 'where.json'))); tx, ty = at['sheet']; shadow(2130, FLOOR, 75, 150); burst(2130 + tx - 14, FLOOR - 78 + ty, 82, -1); o.alpha_composite(pic('dwarf-struck'), (2130 - 260, FLOOR - 260 - 78)); dust(2130 + tx, FLOOR - 78 + ty + 6, 15, .20, 8)
shadow(2450, FLOOR + 2, 44, 170); dust(2446, FLOOR - 14, 46, .15, 20, 1.4); o.alpha_composite(pic('stone-miss'), (2450 - 130, FLOOR - 130)); dust(2440, FLOOR + 14, 24, .14, 8, 1.6)
shadow(2780, FLOOR + 4, 44, 170); dust(2700, FLOOR - 8, 34, .08, 14, 1.8); stone(1, 2780, FLOOR - 30)
shadow(3080, FLOOR + 2, 40, 120); o.alpha_composite(pic('stone-sunk'), (3080 - 130, FLOOR - 130))
d = ImageDraw.Draw(o)
for x, t in ((200, '1  heaves it up'), (610, '2  hurls it over the shoulder'), (1010, '3  the hand is empty'), (1500, '4  low arc, turning, a thin tail of dust that is soon gone'), (2110, '5  strikes one: dust and clods'), (2450, '6  a miss: less, on the ground'), (2780, '7  rolls on a little, lies'), (3080, '8  sinks away after 2 s')): d.text((x, 790), t, font=small, fill=(240, 232, 216, 255), anchor='mm')
d.text((30, 24), 'orcs/troll: the thrown boulder, all at one scale', font=font, fill=(240, 232, 216, 255)); d.line((30, 832, 30 + 200 / 1.53 * 2, 832), fill=(240, 232, 216, 255), width=3); d.text((300, 832), '2 m in the game', font=small, fill=(240, 232, 216, 255), anchor='lm'); o.convert('RGB').save(out)

if game:                                                                         # the same dust on the picture of scene.py, behind the one it hits
    o = pic('scene'); m = at['metre']; x, y = at['touch']
    for i, (px, py) in enumerate(at['tail'][1:]): dust(px, py, m * (.10 + .012 * i), .13 * (1 - i / 12), 7)
    burst(x - m * .1, y, m * .62, -1); o.alpha_composite(pic('struck')); dust(x, y + m * .04, m * .11, .22, 8); dust(at['foot'][0], at['foot'][1], m * .3, .10, 12, 2.); o.convert('RGB').save(game[0])
