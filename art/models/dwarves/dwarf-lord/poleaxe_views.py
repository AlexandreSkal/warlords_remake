"""Double-bladed poleaxe views of the Dwarf Lord, from the one-bladed v001 (T209).

    python3 poleaxe_views.py <folder of views/poleaxe/v001> <output folder>

The blade is enlarged about the middle of its neck and mirrored over the spike;
haft, socket and butt keep the pixels of v001.
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageOps

SCALE = 1.22
PIVOT_Y = 339            # middle of the neck of the blade
NECK = (262, 418)        # top and bottom of the neck at the socket
SOCKET = (1018, 1098)    # left and right edge of the socket in the front view
OVERLAP = 3              # the blade goes this far under the socket edge
WEDGE_X = 1024           # middle of the blade in the edge view


def alpha_from_white(image):
    """Transparent background, with soft edges and no white fringe."""
    mask = ImageOps.invert(image.convert('L')).point(lambda v: min(255, max(0, (v - 6) * 6)))
    return mask.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))


def front_view(source):
    size = source.size
    blade = source.crop((760, 130, SOCKET[0], 650))
    mask = alpha_from_white(blade)
    # The last columns also hold the edge of the socket above and below the neck.
    for rows in ((0, NECK[0] - 130), (NECK[1] - 130, blade.height)):
        mask.paste(0, (blade.width - 7, rows[0], blade.width, rows[1]))
    big = (round(blade.width * SCALE), round(blade.height * SCALE))
    blade = blade.resize(big, Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.5, 60, 2))
    mask = mask.resize(big, Image.LANCZOS)
    layer = Image.new('RGB', size, 'white')
    layer_mask = Image.new('L', size, 0)
    at = (SOCKET[0] + OVERLAP - big[0], round(PIVOT_Y - (PIVOT_Y - 130) * SCALE))
    layer.paste(blade, at)
    layer_mask.paste(mask, at)

    # Haft and socket alone: nothing of the old blade or spike is left.
    result = Image.new('RGB', size, 'white')
    shaft = (SOCKET[0], 0, SOCKET[1] + 1, size[1])
    result.paste(layer, (0, 0), layer_mask)
    mirror_shift = SOCKET[0] + SOCKET[1] - (size[0] - 1)
    other = Image.new('RGB', size, 'white')
    other_mask = Image.new('L', size, 0)
    other.paste(ImageOps.mirror(layer), (mirror_shift, 0))
    other_mask.paste(ImageOps.mirror(layer_mask), (mirror_shift, 0))
    result.paste(other, (0, 0), other_mask)
    haft = source.crop(shaft)
    result.paste(haft, shaft[:2], alpha_from_white(haft))
    # Away from the blades the haft and the wider butt cap are copied as they are.
    for box in ((SOCKET[0] - 25, 0, SOCKET[1] + 25, 226), (SOCKET[0] - 25, 470, SOCKET[1] + 25, size[1])):
        result.paste(source.crop(box), box[:2])
    return result


def edge_view(source, blade_top, blade_bottom):
    """Stretch the blade seen edge-on to the heights of the front view."""
    top, bottom = 146, 610
    mask = Image.new('L', source.size, 0)
    ImageDraw.Draw(mask).polygon([
        (WEDGE_X - 2, top), (WEDGE_X + 2, top), (WEDGE_X + 9, 235), (WEDGE_X + 17, 262),
        (WEDGE_X + 17, 400), (WEDGE_X + 10, 440), (WEDGE_X + 3, bottom), (WEDGE_X - 3, bottom),
        (WEDGE_X - 10, 440), (WEDGE_X - 17, 400), (WEDGE_X - 17, 262), (WEDGE_X - 9, 235)], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(1))
    box = (WEDGE_X - 30, top, WEDGE_X + 30, bottom)
    size = (round(60 * 1.1), blade_bottom - blade_top)
    at = (WEDGE_X - size[0] // 2, blade_top)
    result = source.copy()
    result.paste(source.crop(box).resize(size, Image.LANCZOS), at,
                 mask.crop(box).resize(size, Image.LANCZOS))
    return result


def main():
    source, output = map(Path, sys.argv[1:3])
    output.mkdir(parents=True, exist_ok=True)
    front = front_view(Image.open(source / 'front.png').convert('RGB'))
    blade = alpha_from_white(front.crop((0, 0, SOCKET[0] - 20, front.height))).getbbox()
    edge = edge_view(Image.open(source / 'right.png').convert('RGB'), blade[1], blade[3])
    front.save(output / 'front.png')
    ImageOps.mirror(front).save(output / 'back.png')
    edge.save(output / 'right.png')
    ImageOps.mirror(edge).save(output / 'left.png')


if __name__ == '__main__':
    main()
