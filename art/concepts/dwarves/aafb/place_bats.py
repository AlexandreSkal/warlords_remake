"""The bats of VA01's battle at the size of the scale guide, on the empty battlefield (T517).

    python3 place_bats.py guide <VA01 in-game.png> <plate.png> <out folder>        guide.png and the two parts to redraw
    python3 place_bats.py paste <plate.png> <fly part> <strike part> <out.png>     the redrawn parts back in place

In VA01 the bats were a quarter too large beside the dwarves; the guide has 0.16 of the picture for 2.6 m.
"""
import sys

from PIL import Image, ImageDraw, ImageFilter

K = .78
FIRE = (225, 750, 285, 795)
SHADOW = (815, 386, 1014, 446)   # of the redrawn flying bat
PARTS = {"fly": (655, 232, 400, 225), "strike": (130, 588, 400, 225)}
# Outline in VA01 and the point that stays in place: the bat with its shadow, the bat without the fire.
CUTS = [([(655, 262), (770, 262), (870, 285), (1000, 380), (1000, 398), (900, 400), (1095, 500), (1080, 515), (960, 480),
          (830, 410), (780, 385), (660, 285)], (832, 325)),
        ([(212, 580), (330, 625), (345, 670), (440, 655), (505, 690), (505, 705), (400, 725), (330, 755), (290, 778),
          (268, 750), (290, 700), (240, 660)], (285, 750))]


def soft(size, outline, blur):
    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).polygon(outline, fill=255)
    return mask.filter(ImageFilter.GaussianBlur(blur))


if sys.argv[1] == "guide":
    old, out = (Image.open(p).convert("RGB") for p in sys.argv[2:4])
    old = old.resize(out.size)
    small = tuple(round(v * K) for v in out.size)
    for outline, (x, y) in CUTS:
        at = (round(x - x * K), round(y - y * K))
        out.paste(old.resize(small, Image.LANCZOS), at, soft(out.size, outline, 2).resize(small, Image.LANCZOS))
    out.paste(old.crop(FIRE), FIRE[:2])
    out.save(f"{sys.argv[4]}/guide.png")
    for name, (x, y, w, h) in PARTS.items():
        out.crop((x, y, x + w, y + h)).resize((1672, 941), Image.LANCZOS).save(f"{sys.argv[4]}/part-{name}.png")
else:
    out = Image.open(sys.argv[2]).convert("RGB")
    for path, (x, y, w, h), (outline, (cx, cy)) in zip(sys.argv[3:5], PARTS.values(), CUTS):
        part = Image.open(path).convert("RGB").resize((w, h), Image.LANCZOS)
        if y < SHADOW[1] < y + h:   # it was drawn with the head at the wrong end
            box = (SHADOW[0] - 9 - x, SHADOW[1] - 9 - y, SHADOW[2] + 9 - x, SHADOW[3] + 9 - y)
            turned = part.crop(box).rotate(180)
            edge = Image.new("L", turned.size, 0)
            ImageDraw.Draw(edge).rectangle((8, 8, turned.width - 9, turned.height - 9), fill=255)
            part.paste(turned, box, edge.filter(ImageFilter.GaussianBlur(3)))
        # The scaled outline, a little wider, the fire of the one that strikes and the shadow of the one that flies.
        mask = soft(out.size, [(cx + (a - cx) * K, cy + (b - cy) * K) for a, b in outline if b < 410 or b > 560], 0)
        ImageDraw.Draw(mask).rectangle(FIRE, fill=255)
        ImageDraw.Draw(mask).rectangle(SHADOW, fill=255)
        mask = mask.filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(3))
        out.paste(part, (x, y), mask.crop((x, y, x + w, y + h)))
    out.save(sys.argv[5], optimize=True)
