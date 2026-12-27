"""Cut the small pictures the HUD mock-ups use out of approved art. Run from the repository root."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

ART = Path('content/art/dwarves')
OUT = Path(__file__).parent / 'assets'

# name: (approved version, centre x, top y, size) as parts of the picture
UNITS = {
    'dwarf-lord': ('v002', .50, .035, .30), 'dwarf-infantry': ('v005', .50, .06, .30),
    'dwarf-crossbow': ('v003', .50, .06, .30), 'runelord': ('v003', .50, .06, .30),
    'dwarf-berserker': ('v002', .50, .03, .32), 'dwarven-smith': ('v003', .50, .06, .30),
    'dwarf-runner': ('v002', .50, .06, .30), 'ballista': ('v001', .50, .03, .92),
}
# White inside an outline, on a 1024 px picture
HOLES = {'ballista': ((420, 300), (600, 300), (440, 260), (585, 260))}
# name: (centre x, centre y, size as part of the height)
BUILDINGS = {
    'citadel-wbc2': (.50, .48, .9), 'armory': (.50, .42, .86), 'foundry': (.43, .52, .9), 'workshop': (.51, .42, .82),
    'trading-post': (.52, .48, .95), 'mortar': (.48, .52, .62), 'brewery': (.51, .50, .78),
    'eyrie': (.48, .47, .72), 'college': (.50, .44, .9),
}


def without_white(picture, inside=()):
    picture = picture.convert('RGB').resize((1024, 1024))
    marked = picture.copy()
    for corner in ((0, 0), (1023, 0), (0, 1023), (1023, 1023), *inside):
        ImageDraw.floodfill(marked, corner, (255, 0, 255), thresh=60)
    mask = Image.new('L', picture.size, 255)
    mask.putdata([0 if pixel == (255, 0, 255) else 255 for pixel in marked.getdata()])
    picture.putalpha(mask.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.8)))
    return picture


def main():
    for name, (version, x, y, size) in UNITS.items():
        folder = ART / name / 'concept/character' / version / 'character-front.png'
        picture = without_white(Image.open(folder), HOLES.get(name, ()))
        side = int(size * 1024)
        left, top = int(x * 1024 - side / 2), int(y * 1024)
        picture.crop((left, top, left + side, top + side)).resize((320, 320), Image.LANCZOS).save(OUT / f'{name}.png')
    for name, (x, y, size) in BUILDINGS.items():
        picture = Image.open(ART / name / 'concept/character/v001/in-game.png').convert('RGB')
        side = int(size * picture.height)
        left = int(x * picture.width - side / 2)
        top = max(0, min(picture.height - side, int(y * picture.height - side / 2)))
        picture.crop((left, top, left + side, top + side)).resize((300, 300), Image.LANCZOS).save(OUT / f'{name}.jpg', quality=88)
    for icon in Path('content/ui/art').glob('icon_*.png'):
        picture = Image.open(icon).convert('RGBA')
        if icon.stem in ('icon_gold', 'icon_metal', 'icon_stone', 'icon_crystal', 'icon_army'):
            picture.save(OUT / icon.name)
            continue
        dark, bright = (232, 224, 204), (201, 154, 74)
        picture.putdata([tuple(int(a + (b - a) * min(1, r / 190)) for a, b in zip(dark, bright)) + (alpha,)
                         for r, _, _, alpha in picture.getdata()])
        picture.save(OUT / icon.name)
    Image.open(ART / 'citadel-wbc2/model/assembled/v001/in-game.png').convert('RGB').save(OUT / 'field.jpg', quality=88)


main()
