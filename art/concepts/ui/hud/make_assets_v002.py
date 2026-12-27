"""Extra pictures of the v002 mock-ups (T532): the hero's body and gear. Run from the repository root."""
from multiprocessing import Pool
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFilter

ART = Path('content/art/dwarves')
OUT = Path(__file__).parent / 'assets'
LORD = 'dwarf-lord/concept/character/v002/character-front.png'
# name: (picture, box as parts of it, or None for all that is drawn)
CUTS = {
    'eagle': ('aaeg/concept/character/v001/character-front.png', None),
    'ballista': ('ballista/concept/character/v001/character-front.png', (.04, .03, .96, .95)),
    'body': (LORD, None),
    'gear-armor': (LORD, (.355, .22, .645, .73)), 'gear-boots': (LORD, (.32, .745, .68, .97)),
    'gear-gloves': (LORD, (.245, .465, .345, .585)), 'gear-belt': (LORD, (.385, .455, .615, .545)),
    'gear-amulet': ('runelord/concept/character/v003/character-front.png', (.455, .29, .545, .39)),
    'gear-staff': ('runelord/concept/staff/v001/gear-staff.png', None),
    'gear-helm': ('dwarf-lord/concept/helmet/v001/gear-helmet.png', None),
    'gear-shield': ('dwarf-infantry/concept/shield/v002/gear-shield.png', None),
    'gear-banner': ('atdx/concept/standard/v001/gear-standard.png', None),
    'gear-poleaxe': ('dwarf-lord/concept/poleaxe/v001/gear-poleaxe.png', None),
    'gear-axe': ('dwarf-infantry/concept/axe/v002/gear-axe.png', None),
    'gear-spiked': ('dwarf-berserker/concept/helmet/v001/gear-helmet.png', None),
    'gear-hammer': ('dwarven-smith/concept/hammer/v001/gear-hammer.png', None),
    'gear-crossbow': ('dwarf-crossbow/concept/crossbow/v001/gear-crossbow.png', None),
    'gear-hat': ('dwarf-crossbow/concept/helmet/v001/gear-hat.png', None),
}


def cut(item):
    name, (source, box) = item
    picture = Image.open(ART / source).convert('RGB').resize((1024, 1024))
    marked = picture.copy()
    for corner in ((0, 0), (1023, 0), (0, 1023), (1023, 1023), (512, 1015)):
        ImageDraw.floodfill(marked, corner, (255, 0, 255), thresh=60)
    same = ImageChops.difference(marked, Image.new('RGB', marked.size, (255, 0, 255))).convert('L')
    mask = same.point(lambda value: 255 if value else 0)
    if name in ('gear-banner', 'gear-crossbow', 'ballista'):  # white seen through them
        darkest = ImageChops.darker(ImageChops.darker(*picture.split()[:2]), picture.split()[2])
        mask = ImageChops.darker(mask, darkest.point(lambda value: 0 if value > 250 else 255))
    picture.putalpha(mask.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.8)))
    picture = picture.crop([int(side * 1024) for side in box] if box else mask.getbbox())
    if name != 'body':
        picture.thumbnail((300, 300), Image.LANCZOS)
    picture.save(OUT / f'{name}.png')


def field(item):
    name, source, x, size = item
    picture = Image.open(ART / source).convert('RGB')
    side = int(size * picture.height)
    left, top = int(x * picture.width - side / 2), (picture.height - side) // 2
    picture.crop((left, top, left + side, top + side)).resize((300, 300), Image.LANCZOS).save(OUT / f'{name}.jpg', quality=88)


if __name__ == '__main__':
    with Pool(8) as pool:
        pool.map(cut, CUTS.items(), chunksize=1)
        pool.map(field, [('titan', 'atdx/concept/character/v001/in-game.png', .5, .9),
                         ('citadel-4', 'citadel-wbc2/concept/level-4/v001/in-game.png', .5, .95)])
