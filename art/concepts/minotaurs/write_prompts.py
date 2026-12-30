# Writes the sheet and battle prompts and the lists of parts of the Minotaurs (T629). Run from the repository.
import os, subprocess
W = subprocess.run(['git', 'rev-parse', '--show-toplevel'], capture_output=True, text=True, check=True).stdout.strip()
base = subprocess.run(['node', 'hub/server/art-cli.js', 'prompt', 'minotaurs', '--draft'], cwd=W, capture_output=True, text=True, check=True).stdout.strip()
image = [l for l in base.split('\n') if l.startswith('IMAGE')][0]
FIRST = 'Image 3 is a FINISHED sheet of another army of the same game: take ONLY its photographed realism, light, white background, layout and the camera of the three views. Never copy its man, face, clothes, paint or weapon.'
KIN = 'Image 3 is the FINISHED sheet of the common Minotaur warrior of the same people: take its realism, light, white background, layout, camera of the three views, and the same race: head, skin, mane, hooves. This one is another person with his own clothes and weapon, named below.'
REF = '''REFERENCES
Image 1, small and blurred, is the ORIGINAL of this unit in a strategy game of 2002. Its DESIGN is kept: every part, shape and weapon named below. Only the quality is new: real anatomy, real materials.
Image 2 shows the same original from eight sides in the game; what is bright green there is the colour of the team, for us worn blue (#2F5FA8).
'''
MEN = 'three views of the same minotaur side by side in one row, same scale, evenly spaced over the full width: (1) strict front at eye level; (2) from the front, the camera pitched 38 degrees down, as in a strategy game; (3) from behind, the same camera pitched 38 degrees down.'
JOINTS = 'Look at every joint and strap: hands close truly round what they hold, bands sit on the upper arm or the wrist, never on an elbow; two arms, two hands of five fingers, two horns. '


def sheet(what, parts, views, kin=KIN, people=True):
    return (base if people else image) + f'\n\nSUBJECT: {what}\n\n{REF}{kin}\n\nPARTS, all of them must be there and the same in every view:\n' + '\n'.join('- ' + p for p in parts) + f'''

PICTURE: a wide sheet, {views} The figures fill the height of the picture with a small margin; everything is whole, nothing touches the edge or its neighbour. {JOINTS if people else ''}Plain pure white background, no ground, no shadow, flat even light. Photographed realism, calm surfaces, few and large shapes that read from far away. No other people, no extra weapons, no text, no labels, no logo, no watermark.
'''


U = {
    'minotaur': dict(
        kin=FIRST, views=MEN,
        what='the MINOTAUR, the common warrior of the race, heavy infantry. One adult male in his prime, about 30 years old, fearsome.',
        parts=['the body and head of the PEOPLE above: a mighty man with the lean black head of a fighting bull, frowning, eyes on the viewer',
               'wide pale horns with sharp dark tips, curved forward and up, one unbroken growth without rings; small pointed ears laid back in the mane; a pale scar over brow and eye',
               'an open sleeveless BLUE war coat of thick heavy cloth to the hips, worn over the bare chest, with a broad edge of dark brown fur round collar, arm holes and hem; cut close to the body like a warrior, not a loose farmer\'s waistcoat; the whole back is one large blue surface',
               'a hard bare muscular chest and belly seen in the opening, two old scars',
               'a broad dark leather war belt with a big oval bronze buckle, one plain angular maze line cut into it, and short pointed leather flaps below it',
               'a war kilt of thick dark brown leather strips to the knee, ragged, over a dark hide wrap (WBC2 has short green breeches; drawn so they looked like modern shorts)',
               'dark leather wraps with one bronze band on both forearms',
               'short dark hair on the shins, black cloven hooves',
               'weapon in the RIGHT hand: a heavy FLAIL: a short thick leather-bound grip, five big iron links, a dark iron ball as large as his fist and a half with thick short spikes; it hangs straight down beside his leg, clear of the body. The LEFT hand is an empty fist'],
        battle='Four Minotaurs charge from the left toward the right against six skeleton warriors as in image 2: the first swings his flail high over the head, the second breaks a shield with it, one lowers his horns and rams, one is seen from behind with his large blue back. At the left two spear throwers of image 2 run after them, for size: the horns of a Minotaur are a head higher than the men.'),
    'minotaur-king': dict(
        views=MEN,
        what='the MINOTAUR KING, the general of the race, the strongest and most feared of them. One male of about 50 years, a head taller and much heavier in the shoulders than the common warrior, bare to the waist.',
        parts=['enormous carved bare torso and arms of warm brown skin, many old scars, veins on the forearms',
               'the black head of a fighting bull with some grey round the muzzle, a hard royal stare; very long wide horns, each with a broad old bronze ring near the root',
               'a great dark brown mane that falls from the head over neck, collar and upper back, much thicker than on a common warrior, narrowing to a point in the middle of the back',
               'a very broad belt sash of heavy BLUE cloth, wound twice round the waist, wide as two hands, closed in front by a large old bronze ring buckle in the form of horns; one broad end of the same blue cloth hangs behind to the back of the knees',
               'a long loincloth of dark brown shaggy fur in front and behind, down to the knees, bare strong thighs at the sides',
               'dark leather bracers on both forearms',
               'under each knee a broad cuff of worn steel with thick short spikes, over brown leather wraps',
               'great pale grey cloven hooves',
               'weapon: a huge DOUBLE AXE, the labrys, sign of his people, on a rough thick dark wooden shaft as long as he is high to the chest: two wide crescent blades of worn steel, one plain angular maze line cut into the socket. He holds it in the RIGHT hand near the head, lowered beside the leg, blades clear of the body; the LEFT hand is an empty fist'],
        battle='ONE Minotaur King in the middle, a head taller than the Minotaurs of image 1 of this people would be and twice as broad as a man, swings his great double axe in a wide circle; three skeleton warriors as in image 2 fly apart, four others step back in fear. Behind him at the left four spear throwers of image 2 follow, for size: they reach to his chest.'),
    'minatour-hero': dict(
        views=MEN,
        what='the MINOTAUR HERO, a young champion who leads an army and carries its standard. One male of about 28 years, tall, athletic, the proudest of all.',
        parts=['bare carved torso of warm brown skin, a deep old scar across the chest, muscular arms',
               'the lean black head of a fighting bull, alert and fierce; long horns that go out level to the sides and turn forward at sharp points',
               'a thick dark brown mane down the neck, over the collar and in a line down the upper back',
               'a wide belt of dark leather with a great pale horn-shaped bronze buckle',
               'a loincloth of dark shaggy fur, longer in front and behind, bare thighs at the sides',
               'dark leather bracers with a bronze edge',
               'under each knee a cuff of worn steel with thick short spikes, below it brown leather wraps, large grey cloven hooves',
               'in the RIGHT hand, hanging low beside him, a one-handed DOUBLE AXE with two crescent blades of dark worn steel on a wooden shaft',
               'in the LEFT hand, upright on the ground, his STANDARD, taller than he with horns: a rough dark wooden pole with a crossbar, on top of it a small old bronze bull head with horns; from the crossbar hangs a triangular banner of heavy BLUE cloth with ragged edges and point down, on it one plain large white bull head seen from the front, painted by hand, the same on both sides',
               'a short cloak of the same heavy BLUE cloth on the left shoulder only, down to the waist'],
        battle='ONE Minotaur Hero in the middle holds his blue standard high in the left hand and points forward with his double axe. Behind him four spear throwers of image 2 and beside him two common Minotaurs follow; at the right six skeleton warriors as in image 2 hold their shields up.'),
    'horned-skull': dict(
        views=MEN,
        what='the MINOTAUR SHAMAN, the fire mage and seer of the race. One old male of about 60 years, lean and still strong, the most uncanny of them.',
        parts=['the lean dark head of an old fighting bull with a grey muzzle, deep-set burning amber eyes under a heavy brow, long wild grey-brown mane round face and neck like that of an old wise man',
               'instead of common horns, two tall branching bone ANTLER-HORNS that rise steeply and fork into several short points, pale, old, with dark cracks: his sign from far away',
               'a bare lean muscular chest and strong arms of brown skin, painted with a few broad strokes of white clay',
               'an old gold breast ornament on the collar bones, three flat linked pieces, with one plain angular maze line',
               'a dark red-brown leather belt with pointed flaps and an oval worn steel buckle',
               'a wide wrapped loincloth of heavy BLUE cloth round hips and thighs, one end hanging behind to the knees; under it dark leather breeches to the knee',
               'dark leather shin wraps, short dark hair, black cloven hooves',
               'in the LEFT hand, upright on the ground, a long dark wooden STAFF taller than he, bound with three steel rings under the head; on top a real bleached skull of a bull with short horns ringed in gold, a small ember fire glowing in the eye holes',
               'the RIGHT hand is empty, half open'],
        battle='Two Minotaur Shamans stand at the left behind three common Minotaurs with flails and hurl balls of orange fire from the skulls of their staffs at eight skeleton warriors as in image 2; one ball bursts among them. Two spear throwers of image 2 stand beside them, for size.'),
    'basilisk': dict(
        people=False,
        what='the BASILISK, the beast that turns enemies to stone with its eye. One animal alone, no rider, no armour, as long as a horse and as high as the hip of a man. A living, believable reptile, not a monster of a film.',
        views='three views of the same animal side by side in one row, same scale, evenly spaced over the full width: (1) three quarters from the front right at its eye level, so that its large eye is clearly seen; (2) from the front left, the camera pitched 38 degrees down, as in a strategy game; (3) from behind right, the same camera pitched 38 degrees down, the row of plates clear. In all three it stands on four legs.',
        kin=FIRST,
        parts=['a low, broad, heavy lizard body like a crocodile crossed with a huge monitor, legs bent out at the sides, a long thick tail that grows thin',
               'the skin like broken dark grey-brown rock: big rough overlapping stone-like lumps on shoulders, flanks and hips, smooth folded grey skin between them',
               'a long pointed snout like the beak of an anteater or a crocodile, narrow, with a hard ridge on top and a closed mouth with few teeth',
               'on EACH side of the head one very large round eye, deep red with a small white-hot centre, that glows softly into the wrinkled skin round it: its weapon',
               'along the spine from the neck to the root of the tail a row of tall three-cornered stone plates, the two on the shoulders the tallest, as high as its head is long, smaller to the back; they are rubbed with worn BLUE war paint so that the row reads as one blue line from above',
               'broad strong feet with five long dark claws'],
        battle='Two Basilisks crawl forward from the left, their red eyes glow and throw a narrow pale beam at skeleton warriors as in image 2: three of the five are already turned to grey stone in the middle of a step. Behind them at the left three spear throwers of image 2, for size: the back of the beast reaches the hip of a man, its plates the breast.'),
    'titan-minotaur': dict(
        people=False, kin=FIRST,
        what='the TITAN of the Minotaurs: a colossal rolling SKULL CAULDRON, a holy engine of war that throws burning magic, pulled by two bearers. It is as high as a house of two floors.',
        views='three views of the same engine with its two bearers side by side in one row, same scale, evenly spaced over the full width: (1) three quarters from the front left at the eye level of a man, the face of the skull clear; (2) from the front left, the camera pitched 38 degrees down, as in a strategy game, so that one looks into the cauldron; (3) from behind right, the same camera pitched 38 degrees down.',
        parts=['one gigantic ancient skull of a giant, as tall as three men, real weathered bone, cracked, yellow-grey: heavy brow, two deep square eye holes, nose hole, a row of worn upper teeth, no lower jaw; the top of the skull is cut off',
               'a strong red glow burns inside the eye holes and the nose, as from embers',
               'on the cut top a broad heavy crown ring of dark old bronze, painted worn BLUE over its whole outer side, with one plain angular maze line left in bare bronze',
               'round the crown a wreath of HORNS that point outward: two enormous pale curved bull horns at the left and right, two tall upright ones behind, between them short thick ones; bone with dark tips',
               'the cauldron is full to the edge with glowing molten red magic, sparks and drops rising above it',
               'the skull sits on a low heavy wagon of dark beams and old bronze, on four thick solid wooden wheels with bronze rims and spokes like the letter X',
               'in front two strong bearers, bare-chested men in dark leather hoods and short dark breeches, bent forward and pulling with both hands on two thick ropes over the shoulder; they reach only to the nose of the skull; no chains'],
        battle='ONE Titan in the middle, huge, rolls from the left to the right, pulled by its two bearers, and hurls three balls of burning red magic high through the air at eight skeleton warriors as in image 2; one bursts among them. Beside it four common Minotaurs with flails and three spear throwers of image 2 reach only to the wheels and the teeth.'),
}
BATTLE = '''SUBJECT: a battle of our strategy game with {what}

REFERENCES
Image 1 is the DESIGN of this unit, three views of the same one: every one in the picture looks exactly like this.
Image 2 is an approved picture of our game: take from it exactly the camera (38 degrees down), the dark muddy ground with tufts of grass, the low warm light, the long shadows and the size of the people. {others}

PICTURE: wide 16:9, the camera, ground, light and scale of image 2. {scene} All are small in the picture, as in image 2, and clearly read from far away. Photographed realism, natural proportions, every hand holds its weapon truly. No interface, no health bars, no blood, no text, no logo, no watermark.
'''
for u, d in U.items():
    d = dict(d); scene = d.pop('battle'); p = f'{W}/art/concepts/minotaurs/{u}'; os.makedirs(p, exist_ok=True)
    name = 't629-' if u == 'minotaur' else ''   # the folder of the Minotaur has the prompts of T224 too
    text = sheet(**d); assert len(text) < 10000, u
    open(f'{p}/{name}sheet-prompt.txt', 'w').write(text)
    kin = 'Image 3 is the common Minotaur: the others of his people look like that.' if 'ommon Minotaur' in scene or u == 'minotaur-king' else ''
    open(f'{p}/{name}battle-prompt.txt', 'w').write(BATTLE.format(what=d['what'], others=kin, scene=scene.replace('Minotaurs of image 1 of this people would be', 'common Minotaur of image 3')))
    open(f'{p}/wbc2-details.md', 'w').write(f"# {u}: parts of the WBC2 original, as we draw them\n\nFrom the WBC2 reference sheet. What the small picture does not show clearly is a guess of ours.\n\n" + '\n'.join('- ' + x for x in d['parts']) + '\n')
    print(u, len(text))
