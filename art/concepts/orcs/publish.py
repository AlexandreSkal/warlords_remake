# Puts the drawings of T633 into the Hub as review; nothing is approved. publish.py <unit or building>... ; runs in the worktree, skips what is there.
# Drawings: ~/Projects/warlords-media/orcs-concepts/<unit>-<sheet|battle|views|...>.jpg, buildings in buildings/. A "-2" in NEWER takes a redrawn one.
import json, os, subprocess, sys
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(H + '/../../..'); M = os.path.expanduser('~/Projects/warlords-media'); D = M + '/orcs-concepts'
TOOL = '{"provider":"tripo-studio","model":"GPT Image 2.5"}'
GEAR = {'weapon': 'side', 'shield': 'face', 'standard': 'face'}
UNITS = {  # name, title of the option, extra drawings: file, slot, title, names of the figures from left to right
    'orc': ('Orc', 'Fiel: Capuz Azul e Cimitarra Larga', [('weapon', 'sword', 'Sword')]),
    'goblin': ('Goblin', 'Fiel: Clava e Ombros Azuis', [('weapon', 'club', 'Club')]),
    'goblin-shaman': ('Goblin Shaman', 'Fiel: Leque de Penas e Avental de Ossos', [('weapon', 'staff', 'Staff')]),
    'kobold': ('Kobold', 'Fiel: Costas de Pedra', []),
    'ogre': ('Ogre', 'Fiel: Pele Azul e Clava de Pedras', [('weapon', 'club', 'Club')]),
    'troll': ('Troll', 'Fiel: Montanha com Pedra', [('weapon', 'boulder', 'Boulder')]),
    'wolfrider': ('Wolfrider', 'Fiel: Lobo Gigante e Cimitarra', [('wolf', 'wolf', 'Wolf'), ('shield', 'shield', 'Shield')]),
    'gobshooter': ('Gobshooter', 'Fiel: Besta que Atira Goblins', []),
    'giant': ('Giant', 'Fiel: Placas de Ouro e Chifres', [('weapon', 'mace', 'Mace')]),
    'titan-orc': ('Titan (Orc)', 'Fiel: Senhor da Horda no Lagarto', [('standard', 'standard', 'Banner between the skulls')]),
    'orc-hero': ('Orc Hero', 'Fiel: Estandarte do Sol Negro', [('standard', 'standard', 'Standard of the black sun'), ('weapon', 'sword', 'Sword')]),
}
BUILDINGS = {
    'orchold': ('Orchold', 'bko0', 'Fiel: Salão Aberto de Couro'), 'battleyard': ('Battleyard', 'baby', 'Fiel: Torre de Palha e Pátio de Grades'),
    'goblin-tower': ('Goblin Tower', 'bagt', 'Fiel: Andaime de Escudos'), 'beast-pit': ('Beast Pit', 'babp', 'Fiel: Fosso de Chifres'),
    'hovel': ('Hovel', 'bpoh', 'Fiel: Chapéu de Palha'), 'prison': ('Prison', 'bapr', 'Fiel: Quatro Gaiolas'),
    'shamans-hut': ("Shaman's Hut", 'basm', 'Fiel: Chifre e Caldeirão'), 'totem': ('Totem', 'bwtp', 'Fiel: Crânio de Ogro'),
    'orc-tower': ('Orc Tower', 'bwto', 'Fiel: Torre de Barro e Chifres'), 'bone-walls': ('Bone Walls', 'bwe0', 'Fiel: Muro de Crânios'),
}
SOFT = {'orchold': 'The front has shields on its left only, the sides show them on both. The sheet counts for the model',
        'shamans-hut': 'Both sides show the cauldron behind the hut; from its left it stands before it, from its right it is hidden. The sheet counts for the model'}
NEWER = json.load(open(H + '/newer.json')) if os.path.exists(H + '/newer.json') else {}   # "orc-battle": "orc-battle-2"
RIGHT = set(NEWER.pop('_right', []))   # gear whose edge view looks to the right
SWAP = set(NEWER.pop('_swap', []))   # drawings whose two profiles came in the other order


def art(*a):
    r = subprocess.run(['node', 'hub/server/art-cli.js', *a], cwd=W, env={**os.environ, 'HUB_ART_MEDIA_DIR': M}, capture_output=True, text=True)
    if r.returncode: sys.exit(f'{a[:5]}: {r.stderr or r.stdout}')
    return r.stdout.strip()


def cut(src, out, *a): print(subprocess.run([sys.executable, H + '/cut.py', src, out, *a], capture_output=True, text=True, check=True).stdout.strip())


def main():
    for u in sys.argv[1:]:
        b = u in BUILDINGS; src = lambda k: f'{D}/{"buildings/" if b else ""}{NEWER.get(u + "-" + k, u + "-" + k)}.jpg'; out = f'{D}/hub/{u}'; os.makedirs(out, exist_ok=True)
        path = f'{W}/content/art/orcs/{u}/art.json'
        if not os.path.exists(path):
            if b: art('create', 'orcs', u, BUILDINGS[u][0], '--unit-id', BUILDINGS[u][1], '--kind', 'building')
            else: art('create', 'orcs', u, UNITS[u][0], '--unit-id', u)
        have = lambda: json.load(open(path))['slots']

        def put(slot, files, title=None, origin=None, reason='Every part of wbc2-details.md looked for in every view', soft=False):
            stage, name = slot.split('/')
            if slot in have(): return
            for i, f in enumerate(files):
                more = ['--version', 'v001'] if i else ['--tool', TOOL, '--verdict', 'soft_fail' if soft else 'pass', '--reason', reason, *(['--title', title] if title else []), *(['--from', origin] if origin else [])]
                art('add', 'orcs', u, stage, name, f, '--author', 'claude', *more)
            print(u, slot, len(files))

        if os.path.exists(src('sheet')) and os.path.exists(src('battle')):
            cut(src('sheet'), out, 'sheet'); im = Image.open(src('battle')).convert('RGB'); im.resize((1672, round(1672 * im.height / im.width)), Image.LANCZOS).save(out + '/in-game.png')
            put('concept/option-a', [out + '/sheet.png', out + '/in-game.png'], BUILDINGS[u][2] if b else UNITS[u][1])
            put('concept/character', [out + '/sheet.png', out + '/in-game.png'] if b else [f'{out}/{n}.png' for n in ('character-front', 'sheet', 'in-game')], None, 'concept/option-a@v001', 'The first view of the sheet, cut out; not approved yet')
        four = lambda k: ['front', 'right', 'back', 'left'] if f'{u}-{k}' in SWAP else ['front', 'left', 'back', 'right']
        fours = lambda d: [f'{d}/{n}.png' for n in ('front', 'left', 'back', 'right')]
        if os.path.exists(src('views')):
            d = out + '/views'; r = 'Four sides compared with the sheet and with each other'
            if u == 'gobshooter':
                cut(src('views'), d, 'figures', 'left', 'front', 'back', 'top', '--rows', '--free'); put('views/body', [f'{d}/{n}.png' for n in ('front', 'left', 'back', 'top')], None, 'concept/character@v001', 'No right side: it is the left one mirrored but for the crank, which is only on the left. Its goblin is the Goblin')
            elif u == 'bone-walls':
                cut(src('views'), d, 'figures', 'block-front', 'wall-front', 'wall-end', 'block-side'); put('views/body', [f'{d}/{n}.png' for n in ('block-front', 'wall-front', 'wall-end', 'block-side')], None, 'concept/character@v001', r)
            elif b: cut(src('views'), d, 'figures', *four('views')); put('views/body', fours(d), None, 'concept/character@v001', SOFT.get(u, r), u in SOFT)
            else:
                cut(src('views'), d, 'figures', *four('views'), '--even'); Image.open(d + '/front.png').save(out + '/body-tpose-front.png')
                put('concept/body', [out + '/body-tpose-front.png'], None, 'concept/character@v001', r); put('views/body', fours(d), None, 'concept/body@v001', r)
        for k, slot, title in ([] if b else UNITS[u][2]):
            if not os.path.exists(src(k)): continue
            d = f'{out}/{slot}'; o = 'concept/character@v001'; r = 'Compared with the sheet'
            if k in ('wolf', 'beast'):
                cut(src(k), d, 'figures', 'left', 'front', 'back'); Image.open(d + '/left.png').transpose(Image.FLIP_LEFT_RIGHT).save(d + '/right.png'); names = ['front', 'left', 'back', 'right']; r = 'Right side: the left one mirrored; the beast is symmetrical'
            elif k == 'weapon' and slot != 'boulder': cut(src(k), d, 'figures', 'front', 'left', '--rows', '--free'); names = ['front', 'left']
            elif slot == 'boulder': cut(src(k), d, 'figures', 'front', 'left', '--free'); names = ['front', 'left']
            else: e = 'right' if f'{u}-{k}' in RIGHT else 'left'; cut(src(k), d, 'figures', 'front', 'back', e); names = ['front', e, 'back']
            one = 'left' if k in ('wolf', 'beast') else 'front'; Image.open(f'{d}/{one}.png').save(f'{out}/gear-{slot}.png')
            put('concept/' + slot, [f'{out}/gear-{slot}.png'], title, o, r); put('views/' + slot, [f'{d}/{n}.png' for n in names], title, f'concept/{slot}@v001', r)
        for n in range(2, 6):
            if u == 'orchold' and os.path.exists(src(f'level-{n}-sheet')):
                d = f'{out}/level-{n}'; cut(src(f'level-{n}-sheet'), d, 'sheet'); put(f'concept/level-{n}', [d + '/sheet.png'], None, 'concept/character@v001' if n == 2 else f'concept/level-{n - 1}@v001')
                if os.path.exists(src(f'level-{n}-views')): cut(src(f'level-{n}-views'), d, 'figures', *four(f'level-{n}-views')); put(f'views/level-{n}', fours(d), None, f'concept/level-{n}@v001', 'The two sides are nearly mirrored: the terrace on the left and the pergola on the right are not told apart. The sheet counts for the model' if n < 4 else 'Four sides compared with the sheet and with each other', n < 4)


main()
