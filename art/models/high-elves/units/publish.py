"""Puts the models of T694 in the Hub for review: publish.py <folder with high/, light/, renders/> <runs.jsonl of Tripo> [unit ...]

One version of model/<piece> for each piece (sheet, GLB, drawings it was made from when they are not the approved views) and one of
model/light for each unit (sheet of all light pieces, their GLBs). Approves nothing.
"""
import json, os, subprocess, sys, tempfile
D, runs, *only = sys.argv[1:]; ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../..')); os.environ.setdefault('HUB_ART_MEDIA_DIR', os.path.expanduser('~/Projects/warlords-media')); W = tempfile.mkdtemp()
DRAW = os.path.expanduser('~/Projects/warlords-media/high-elves-concepts/hub'); TASK = {}
for l in open(runs): r = json.loads(l); TASK[r['unit'], r['piece']] = r['url'].split('/')[-1]
SCRIPT = {('dragon-knight', 'horse'): 'horse_coat.py', ('unicorn', 'body'): 'horse_coat.py', ('titan-high-elf', 'wing'): 'gold_wing.py', ('dragon-knight', 'shield'): 'make_gear.py', ('dragon-knight', 'sword'): 'make_gear.py', ('high-elf-hero', 'standard'): 'make_gear.py',
          ('iceguard', 'spear'): 'make_spear.py', ('wisp', 'body'): 'make_wisp.py', ('ancient-wisp', 'body'): 'make_wisp.py', **{('unicorn', k): 'make_unicorn_gear.py' for k in ('horn', 'beard', 'collar')}}
UNITS = {'longbow': 'body bow quiver', 'high-elf-hero': 'body cloak sword standard', 'moonguard': 'body helmet bow quiver', 'iceguard': 'body spear', 'mystic': 'body satchel bag', 'dragon-knight': 'body helmet shield sword horse horse-cloth horse-mail horse-mask saddle',
         'unicorn': 'body horn beard collar', 'titan-high-elf': 'body helmet sword dragon wing', 'wyvern': 'body wing', 'phoenix': 'body wing', 'scorpion': 'body', 'wisp': 'body', 'ancient-wisp': 'body'}
WHY = {('dragon-knight', 'horse'): 'The bare horse of all civilizations in a dappled grey coat', ('unicorn', 'body'): 'The bare horse of all civilizations, white with a golden mane and hooves', ('titan-high-elf', 'wing'): 'Wing of the Dragon of the Dwarves in gold with blue bones; the left one',
       ('moonguard', 'quiver'): 'The quiver of the Longbow', ('titan-high-elf', 'dragon'): 'Body without wings, straps and crest of the approved views', ('unicorn', 'collar'): 'Follows the neck of the horse; cloth and bell painted from the approved view'}
INPUT = {('wyvern', 'body'): 'wyvern/bare', ('wyvern', 'wing'): 'wyvern/wing', ('phoenix', 'body'): 'phoenix/bare', ('phoenix', 'wing'): 'phoenix/wing', ('titan-high-elf', 'dragon'): 'titan-high-elf/bare'}
def art(*a):
    r = subprocess.run(['node', 'hub/server/art-cli.js', 'add', 'high-elves', *a, '--author', 'claude'], cwd=ROOT, capture_output=True, text=True)
    if r.returncode: sys.exit(f'{a}: {r.stderr or r.stdout}')
def count(f):
    d = open(f, 'rb').read(); n = int.from_bytes(d[12:16], 'little'); j = json.loads(d[20:20 + n]); return sum(j['accessors'][p['indices']]['count'] // 3 for m in j['meshes'] for p in m['primitives'])
def views(u, p):
    s = json.load(open(f'{ROOT}/content/art/high-elves/{u}/art.json'))['slots']; k = f'views/{p}' if f'views/{p}' in s else 'views/dragon' if p == 'wing' and 'views/dragon' in s else 'views/body'; return f"{k}@{s[k].get('approved') or s[k]['versions'][-1]['id']}"
for u, pieces in UNITS.items():
    if only and u not in only: continue
    pieces = pieces.split(); rows = []; total = 0
    for p in pieces:
        name = {('unicorn', 'body'): 'horse'}.get((u, p), p); src = ('longbow', 'quiver') if (u, p) == ('moonguard', 'quiver') else (u, name); sheet = f'{D}/renders/{src[0]}-{src[1]}.jpg'; high = f'{D}/high/{src[0]}-{src[1]}-high.glb'; low = f'{D}/light/{src[0]}/{src[1]}-light.glb'
        w, h = map(int, subprocess.run(['identify', '-format', '%w %h', sheet], capture_output=True, text=True).stdout.split()); subprocess.run(['magick', sheet, '-crop', f'{w}x{h // 2}+0+0', '+repage', f'{W}/{p}-high-sheet.jpg'], check=True); subprocess.run(['magick', sheet, '-crop', f'{w}x{h // 2}+0+{h // 2}', '+repage', '-resize', '1600x', f'{W}/row-{p}.jpg'], check=True)
        rows.append(f'{W}/row-{p}.jpg'); os.system(f"cp '{high}' '{W}/{p}-high.glb'; cp '{low}' '{W}/{p}-light.glb'"); total += count(low) * (2 if p == 'wing' else 1)
        t = {'provider': 'tripo', 'model': 'v3.5-20261108', 'task': TASK[src]} if src in TASK and (u, p) not in SCRIPT else {'provider': 'blender', 'script': SCRIPT[u, p]}
        slot = [u, 'model', p]; art(*slot, f'{W}/{p}-high-sheet.jpg', '--from', views(u, p), '--tool', json.dumps(t), '--verdict', 'pass', '--reason', WHY.get((u, p), 'Shape, parts and colours of the approved views' if u not in ('wisp', 'ancient-wisp') else 'Glass, core and crystal of the new drawing, no metal')); art(*slot, f'{W}/{p}-high.glb', '--version', 'v001')
        if (u, p) in INPUT:
            i = f'{DRAW}/{INPUT[u, p]}'
            for f in sorted(os.listdir(i)): subprocess.run(['magick', f'{i}/{f}', '-resize', '1024x', '-quality', '90', f'{W}/drawn-{f[:-4]}.jpg'], check=True); art(*slot, f'{W}/drawn-{f[:-4]}.jpg', '--version', 'v001')
    assert total <= 6000, (u, total); subprocess.run(['magick', *rows, '-append', '-quality', '88', f'{W}/light-sheet.jpg'], check=True)
    art(u, 'model', 'light', f'{W}/light-sheet.jpg', '--from', ','.join(f'model/{p}@v001' for p in pieces), '--tool', '{"provider":"blender","script":"make_light.py"}', '--verdict', 'pass', '--reason', f'{total:,} of 6,000 triangles' + (', the wing counted twice' if 'wing' in pieces else ''))
    for p in pieces: art(u, 'model', 'light', f'{W}/{p}-light.glb', '--version', 'v001')
    print(u, total, 'triangles,', len(pieces), 'pieces', flush=True)
