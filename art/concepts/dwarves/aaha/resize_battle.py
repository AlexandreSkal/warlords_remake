"""The battle of VA01 with its two harpies at their right size and with dark claws (T520).

    python3 resize_battle.py <option-a in-game.png> <out.png>

They span 0.19 of the picture there, beside the dwarves of the scale guide it is 0.15. Each harpy (and
the shadow on the ground) is cut out, the ground behind it is filled with ground of the same picture, and
the cut comes back at 0.79 of its size round a fixed point.
"""
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SIZE = .79
FLY = [(632, 302), (640, 288), (655, 272), (675, 264), (705, 261), (735, 268), (752, 277), (756, 279), (768, 279), (778, 288), (785, 296),
       (797, 284), (815, 279), (840, 283), (880, 296), (905, 314), (925, 335), (945, 362), (953, 380), (953, 391), (940, 385), (925, 381),
       (912, 376), (895, 367), (875, 353), (860, 350), (845, 342), (826, 335), (828, 342), (836, 352), (850, 350), (856, 362), (872, 378),
       (880, 390), (876, 400), (862, 397), (855, 380), (850, 388), (838, 387), (833, 372), (836, 367), (818, 365), (795, 357), (794, 362),
       (782, 372), (778, 392), (777, 408), (762, 411), (754, 404), (747, 400), (748, 386), (766, 376), (772, 358), (780, 350), (765, 346),
       (750, 332), (742, 340), (738, 352), (722, 364), (721, 388), (716, 395), (712, 388), (709, 400), (700, 396), (692, 392), (690, 380),
       (703, 370), (717, 360), (725, 344), (738, 325), (738, 320), (728, 314), (700, 312), (680, 311), (655, 312)]
STRIKE = [(133, 654), (138, 626), (158, 600), (178, 585), (208, 575), (232, 576), (252, 595), (262, 620), (274, 621), (287, 635), (294, 640),
          (301, 615), (316, 602), (338, 597), (370, 605), (402, 630), (425, 658), (447, 690), (464, 724), (461, 740), (440, 738), (425, 734),
          (405, 729), (390, 721), (375, 714), (358, 708), (335, 703), (343, 710), (360, 713), (364, 735), (352, 742), (338, 742), (328, 738),
          (324, 722), (328, 712), (318, 702), (305, 692), (292, 692), (296, 715), (296, 738), (286, 736), (272, 752), (262, 768), (247, 782),
          (246, 795), (240, 813), (226, 812), (219, 805), (222, 798), (208, 794), (196, 787), (193, 776), (203, 768), (218, 771), (221, 752),
          (223, 735), (240, 716), (247, 700), (245, 692), (225, 692), (205, 698), (200, 708), (190, 717), (176, 718), (163, 705), (164, 692),
          (180, 686), (200, 684), (222, 677), (205, 670), (170, 667), (145, 665)]
SHADOW = [(770, 415), (850, 420), (960, 445), (1050, 478), (1118, 522), (1110, 541), (1040, 526), (960, 506), (880, 482), (795, 445)]

px = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(float)
h, w, _ = px.shape


def gauss(x, r):
    """Gaussian blur of floats, which PIL does not do."""
    n = int(3 * r + 1); k = np.exp(-(np.arange(-n, n + 1) / r) ** 2 / 2); k /= k.sum()
    for axis in (0, 1):
        x = np.apply_along_axis(lambda v: np.convolve(np.pad(v, n, mode="edge"), k, "valid"), axis, x)
    return x


def mask(points, grow, soft):
    im = Image.new("L", (w, h), 0); ImageDraw.Draw(im).polygon(points, fill=255)
    if grow: im = im.filter(ImageFilter.MaxFilter(2 * grow + 1))
    return np.asarray(im.filter(ImageFilter.GaussianBlur(soft))) / 255.


def tone(a, m, r=30):
    """Slow light of the ground, without what is under the mask."""
    f = lambda x: np.asarray(Image.fromarray(gauss(np.asarray(Image.fromarray(x.astype("float32")).resize((w // 4, h // 4), Image.BOX)), r / 4).astype("float32")).resize((w, h), Image.BICUBIC))
    k = f(1 - m)
    return np.dstack([f(a[..., c] * (1 - m)) for c in range(3)]) / np.maximum(k, .02)[..., None]


def fill(ground, m, dx, dy):
    """Ground from (dx, dy) away under the mask, in the light of the place it goes to."""
    hard = (m > .02).astype(float)
    other = np.roll(ground, (-dy, -dx), (0, 1))
    lit = other * np.clip(tone(ground, hard) / np.maximum(tone(other, hard * 0), 4), .5, 1.8)
    return ground * (1 - m[..., None]) + lit * m[..., None]


def smaller(source, m, at, sharp=True):
    """The cut at SIZE round the point `at`: colour times alpha, alpha."""
    k = 1 / SIZE
    A = (k, 0, at[0] - k * at[0], 0, k, at[1] - k * at[1])
    soft = lambda x: Image.fromarray(gauss(x, .35).astype("float32")).transform((w, h), Image.AFFINE, A, Image.BICUBIC)
    a = np.clip(np.asarray(soft(m)), 0, 1)
    c = np.dstack([np.asarray(soft(source[..., i])) for i in range(3)])
    if sharp:
        near = np.asarray(Image.fromarray(c.clip(0, 255).astype("uint8")).filter(ImageFilter.GaussianBlur(1))).astype(float)
        c = (c + .45 * (c - near)).clip(0, 255)
    return c, a[..., None]


r, g, b = np.moveaxis(px, 2, 0)
red = ((r > g * 1.75) & (r > b * 1.75) & (r > 45)).astype(float)
red *= np.maximum(mask(FLY, 1, .6), mask(STRIKE, 1, .6))
red[:368, 600:1000] = 0; red[560:686] = 0                 # claws only, no feathers
red[:, 365:470] = 0; red[366:400, 880:960] = 0
red = np.asarray(Image.fromarray((red * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(.6)))[..., None] / 255.
beast = px * (1 - red) + (px * .60 + np.array([2, 0, 1])) * red

ground = fill(px, mask(SHADOW, 8, 5), -20, 160)
ground = fill(ground, mask(FLY, 3, 2), 10, 262)
ground = fill(ground, mask(STRIKE, 3, 2), 770, -462)
c, a = smaller(px, mask(SHADOW, 6, 5), (930, 470), False)
out = ground * (1 - a) + c * a
for points, at in ((FLY, (793, 335)), (STRIKE, (222, 794))):
    c, a = smaller(beast, mask(points, 0, .7), at)
    out = out * (1 - a) + c * a
Image.fromarray(out.clip(0, 255).astype("uint8")).save(sys.argv[2])
