"""Plain guide for the front, back and underside of the Dragon's body, from the drawn left and top views (T500).

    python3 guide.py <out folder>

Units: 1/870 of the length, measured on body-left.png and body-top.png. Writes guide-front.png and guide-back.png.
"""
import sys
from PIL import Image, ImageDraw

K, SIZE = 4, 1254
RED, DARK, HORN, SKIN = (190, 60, 60), (130, 40, 40), (225, 200, 130), (215, 95, 85)


def page(back):
    im = Image.new("RGB", (SIZE, SIZE), "white")
    d = ImageDraw.Draw(im)
    X = lambda v: SIZE / 2 + v * K
    Y = lambda v: 127 + (v - 368) * K
    oval = lambda x0, y0, x1, y1, c: d.ellipse((X(x0), Y(y0), X(x1), Y(y1)), fill=c, outline="black", width=3)
    poly = lambda p, c: d.polygon([(X(x), Y(y)) for x, y in p], fill=c, outline="black")

    def leg(s, x, hip, foot, w, c):
        """hip and foot heights; foot is the tip of the claws"""
        poly([(s * (x - w), hip), (s * (x + w), hip), (s * (x + w * .55), foot - 34), (s * (x - w * .55), foot - 34)], c)
        oval(min(s * (x - w), s * (x + w)), hip - w, max(s * (x - w), s * (x + w)), hip + w * 1.2, c)
        poly([(s * (x - 9), foot - 36), (s * (x + 9), foot - 36), (s * (x + 13), foot - 14), (s * (x - 13), foot - 14)], c)
        for t in (-9, 0, 9):
            poly([(s * (x + t - 3), foot - 14), (s * (x + t + 3), foot - 14), (s * (x + t), foot)], HORN)

    def hind():
        for s in (-1, 1):
            leg(s, 52, 455, 617, 21, RED if back else DARK)

    def fore():
        for s in (-1, 1):
            leg(s, 44, 450, 575, 16, DARK if back else RED)

    def head(c):
        for s in (-1, 1):
            poly([(s * 16, 398), (s * 56, 408), (s * 18, 410)], c)
            d.line([(X(s * a), Y(b)) for a, b in ((13, 394), (32, 388), (44, 378), (38, 371), (22, 369))], fill=HORN, width=22, joint="curve")
        oval(-22, 384, 22, 426, c)
        if not back:
            oval(-12, 400, 12, 433, SKIN)

    if back:
        head(DARK), fore(), oval(-60, 404, 60, 490, DARK), hind(), oval(-66, 404, 66, 488, RED), oval(-30, 420, 30, 468, SKIN)
        oval(-17, 433, 17, 460, RED)
    else:
        hind(), oval(-66, 404, 66, 488, DARK), oval(-60, 404, 60, 490, RED), fore(), head(RED)
    return im


for name in ("front", "back"):
    page(name == "back").save(f"{sys.argv[1]}/guide-{name}.png")
