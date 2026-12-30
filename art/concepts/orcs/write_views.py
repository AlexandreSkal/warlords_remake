# Writes the prompts of the T-pose and view sheets and of the gear of the Orcs (T633). Run from the repository.
import os, subprocess
from write_prompts import U
W = subprocess.run(['git', 'rev-parse', '--show-toplevel'], capture_output=True, text=True, check=True).stdout.strip()
END = '''PICTURE: a wide sheet. Orthographic look, camera at chest height, not from above, no perspective. The figures do not touch each other, clear white space between them; everything is whole inside the picture. Plain pure white background, no floor, no shadow, no text, no labels, no lines, soft neutral even light. Photographed realism with worn materials; calm surfaces, no network of cracks.
'''


def body(who, parts, out, left, back, right, note=''):
    return f'''SUBJECT: turnaround sheet of {who} for a 3D game model: the SAME being four times, in T-POSE, standing, empty hands.

REFERENCES
Image 1 is the APPROVED DESIGN, three views of it: draw exactly this being, its face, skin, body, proportions, clothes, materials and colours.
Image 2 gives ONLY layout, pose and camera of the four figures: same places, same order. Never copy its person, build, face, hair, paint or clothes.

THE BEING, the same in all four figures ("left" and "right" are its own):
{parts}
LEAVE OUT: {out}.

FOUR FIGURES in one row, from left to right, on one ground line, same height; top of the head, shoulders, belt, hem and soles at exactly the same heights, arms of the same length:
(1) strict FRONT, looking at the camera, arms straight out horizontally at shoulder height.
(2) exact profile from ITS LEFT side: it faces the LEFT edge of the picture. The near arm is raised to shoulder height and points straight AT THE CAMERA, so that it is seen end-on: the open hand, foreshortened, lies in front of the shoulder and hides it in part. The arm does NOT hang down. The far arm is hidden behind the body. The legs are exactly one behind the other: only ONE leg and one foot are seen. {left}
(3) exactly from BEHIND, arms straight out, no face. {back}
(4) exact profile from ITS RIGHT side: it faces the RIGHT edge of the picture, the near arm raised and pointing straight AT THE CAMERA as in (2), only ONE leg and one foot seen. {right}
Hands open and flat, palms DOWN, four fingers straight and together, thumb apart pointing forward, five fingers on each hand. Legs straight, feet shoulder width apart, a clear white gap between the legs in (1) and (3). {note}

{END}'''


def beast(who, parts, out, figures='''(1) exact profile from ITS LEFT side, it faces the LEFT edge of the picture;
(2) strict FRONT, the head straight to the camera;
(3) exactly from BEHIND, the tail in the middle.'''):
    return f'''SUBJECT: turnaround sheet of {who} for a 3D game model: the SAME beast three times, without a rider, standing still.

REFERENCE
Image 1 is the APPROVED DESIGN: draw exactly this beast, its build, head, hide, materials and colours. Never draw the rider.

THE BEAST, the same in all three figures:
{parts}
LEAVE OUT: {out}.

THREE FIGURES in one row, from left to right, on one ground line, same scale; back, belly and feet at the same heights:
{figures}
Neutral stand: neck and head straight forward in line with the body, the four legs apart, clear white gaps between them; in (1) all four legs are seen, near and far ones a little apart. The body is symmetrical, left and right side alike. The side view fills about half of the width of the picture.

{END}'''


def thing(what, who, parts, views, note='Where a hand was, the grip is plain.'):
    return f'''SUBJECT: ONLY {what} of {who}, as an object for a 3D game model. No person, no hand, no beast, nothing else.

REFERENCE
Image 1 is the approved design: copy the object exactly as it is there, its shape, proportions, materials, wear and colours; never the one who holds it.

THE OBJECT: {parts} {note}

PICTURE: {views} Orthographic look, no perspective, no tilt; clear white space between the views, everything whole with a margin. Plain pure white background, no floor, no shadow, flat even light. Photographed realism with worn materials; calm surfaces, no cracks. No text, no labels, no logo.
'''


def parts(u, skip, extra=()):
    return '\n'.join('- ' + p for p in [*U[u]['parts'], *extra] if not any(s in p for s in skip))


LIE = 'two views of the SAME object, lying exactly horizontal, one above the other, its upper end to the right, both ends on the same two vertical lines: (1) above, the broad side flat to the camera; (2) below, turned 90 degrees around its own length, seen edge-on. Each is 90 percent of the width of the picture.'
P = {
    'orc/views': body('the ORC warrior', parts('orc', ['weapon in']), 'the sword; nothing in the hands', 'The blue flap of the cap hangs behind the neck; the strap is not on this shoulder but ends at this hip.', 'The blue cap hangs down to the upper back, below it the ragged mantle, mail and belt; the strap runs from the shoulder at the RIGHT of this figure to the hip at the left.', 'The strap begins on this shoulder; the strip of cloth is on this wrist.'),
    'goblin/views': body('the GOBLIN', parts('goblin', ['weapon in']), 'the club; nothing in the hands', 'The blue shoulder flap is seen.', 'The blue patch on the upper back between the two blue shoulder flaps.', 'The blue shoulder flap is seen.', 'For the T-pose he stands more upright than in image 1, the back still a little bent, the head pushed forward.'),
    'goblin-shaman/views': body('the GOBLIN SHAMAN', parts('goblin-shaman', ['in the RIGHT hand']), 'the staff; nothing in the hands', 'The fan of feathers is seen from its narrow side, the bone apron edge-on in front.', 'The whole blue fan stands above the head; the blue patch on the upper back; no bone apron behind.', 'The fan is seen from its narrow side, the bone apron edge-on in front.'),
    'kobold/views': body('the KOBOLD', parts('kobold', []), 'every tool; nothing in the hands', 'The great round back is the highest point, the small head hangs low in front of the chest.', 'The row of knobs runs down the middle of the huge back; the head is hidden behind the shoulders.', 'As the left side, mirrored.', 'The hunched back and the low head stay as in image 1.'),
    'ogre/views': body('the OGRE', parts('ogre', ['weapon in']), 'the club; nothing in the hands', 'The big belly in profile, the blue cap of the shoulder.', 'Black ropy hair to the nape, the wide back of the hide tunic, blue on both shoulders.', 'As the left side.'),
    'troll/views': body('the TROLL', parts('troll', ['in the LEFT arm']), 'the boulder; nothing in the hands', 'The mountain of the back rises behind the low head.', 'The huge back with dark bristles; the blue flap in the middle to the back of the knees.', 'As the left side.', 'The hunched back and the low head stay as in image 1.'),
    'wolfrider/views': body('the RIDER, an Orc standing on the ground without his wolf', parts('wolfrider', ['in the RIGHT hand', 'on the LEFT', 'the WOLF', 'no saddle']), 'the wolf, the shield and the sword; nothing in the hands, nothing on the forearms', 'The blue flap of the cap hangs behind the neck.', 'The blue cap hangs down to the upper back, below it the ragged mantle, mail and belt.', 'The blue flap of the cap hangs behind the neck.'),
    'giant/views': body('the GIANT', parts('giant', ['weapon in']), 'the mace; nothing in the hands', 'One horn is seen, the shoulder plate with its row of spikes, the round belly plate in profile.', 'The gold back plate, both shoulder plates, the hair under the cap, the blue sash.', 'As the left side.', 'The horns are whole in every figure and touch nothing.'),
    'titan-orc/views': body('the RIDER of the Titan, the giant old Orc, standing on the ground without his beast and without the banner', parts('titan-orc', ['on his back two', 'between the poles', 'the BEAST', 'along its back']).replace('he sits cross-legged and calm on the back of the beast, both big hands rest closed on the bone grip in front of him, no weapon', 'here he STANDS on short thick bowed legs, bare green shins, brown leather shoes'), 'the lizard, the poles, the skulls and the banner; nothing in the hands', 'The bone yoke is seen from its end; the round iron shoulder plate.', 'The back of the jerkin with two crossed leather straps for the poles; both iron shoulder plates.', 'As the left side.', 'The skirt of hide hangs all around to the knees.'),
    'orc-hero/views': body('the ORC HERO', parts('orc-hero', ['in the RIGHT hand', 'in the LEFT hand']), 'the sword, the standard and its pole; nothing in the hands', 'The blue plates of the near arm and the foot, the edge of the belly plate in front.', 'The gold collar over the upper back, plain mail with a leather strap below; no belly plate behind.', 'As the left side.'),
    'wolfrider/wolf': beast('the giant WOLF of the Wolfrider', parts('wolfrider', ['the Orc', 'a close cap', 'a short mantle', 'a sleeveless coat', 'bare green', 'in the RIGHT', 'on the LEFT']), 'the rider, his sword and shield'),
    'titan-orc/beast': beast('the ancient LIZARD of the Titan of the Orcs', parts('titan-orc', ['the RIDER', 'on his head', 'a sleeveless', 'on his back', 'between the poles']) + '\n- where the rider sits the back is plain smooth folded hide with one broad leather girth', 'the rider, the banner, the poles and the skulls'),
    'gobshooter/views': f'''SUBJECT: turnaround sheet of the GOBSHOOTER, a giant crossbow on two wheels, for a 3D game model: the SAME machine four times, EMPTY, without its goblin.

REFERENCE
Image 1 is the APPROVED DESIGN, three views of it: draw exactly this machine, its parts, their number, place and proportions, materials and colours. Never draw the goblin.

THE MACHINE:
{parts('gobshooter', ['on it sits', 'colour of the team'])}
- one broad worn BLUE cloth nailed over the back of the seat; nothing else is blue

FOUR FIGURES, all of the same scale: in the upper row, side by side: (1) exact side view from ITS LEFT, the bow at the LEFT edge, the tail foot at the right; (2) strict FRONT: the bow over the whole width, the two wheels under it; (3) exactly from BEHIND: the back of the seat with the blue cloth, the winch, the two wheels, the bow behind them. In the lower row: (4) exactly from ABOVE, the bow at the left, the tail foot at the right.
The machine stands level as in the game: two wheels and the tail foot on the ground.

{END.replace('camera at chest height, not from above, ', '')}''',
    'orc/weapon': thing('THE SWORD', 'the ORC', 'a one-handed curved broad sword that grows wider toward the end and is cut off in a hooked point, one edge, pitted grey steel with nicks, a round iron disc as guard, a short dark wooden grip.', LIE),
    'goblin/weapon': thing('THE CLUB', 'the GOBLIN', 'a long wooden club, thin at the grip, swelling to a thick leaf-shaped flat head like a heavy paddle, dark red-brown chipped wood.', LIE),
    'goblin-shaman/weapon': thing('THE STAFF', 'the GOBLIN SHAMAN', 'a rough dark red-brown wooden pole, a little bent, near the top three rings of pale bone and a wrap of cord.', LIE),
    'ogre/weapon': thing('THE CLUB', 'the OGRE', 'a huge wooden club like a whole tree root, thin at the grip, the thick head set all over with about twenty-five pale pointed stone spikes.', LIE),
    'giant/weapon': thing('THE MACE', 'the GIANT', 'a long mace: dark wooden shaft wound with worn BLUE leather, a golden knob at the lower end, at the upper end a great dark iron ball with about twenty thick short spikes.', LIE),
    'troll/weapon': thing('THE BOULDER', 'the TROLL', 'one round rough brown-grey field stone, a little uneven, chipped, with some mud.', 'two views of the SAME stone side by side, same size, the second turned by 90 degrees; each fills 80 percent of the height.', ''),
    'wolfrider/shield': thing('THE SHIELD', 'the WOLFRIDER', 'a round shield of thick planks with a face of pale worn hide and a broad rim of rough brown wood.', 'three views of the SAME shield side by side, same height: (1) the face flat to the camera; (2) the back flat to the camera: bare planks, one cross batten, a leather arm strap and a leather grip; (3) exactly from its edge, a shallow curve.', ''),
    'titan-orc/standard': thing('THE BANNER with its two poles and skulls', 'the TITAN of the Orcs', 'two long dark wooden poles that meet at the lower end and rise in a wide V; on top of each a great pale horned beast skull that looks to the front, a small red ember light in the eye holes; between them, tied with cords, a large pointed banner of worn BLUE cloth with ragged edges and one hand-painted black sun with a ring of ragged white rays.', 'three views of the SAME object side by side, upright, same height: (1) strict front; (2) strict back, the same sun on the cloth, the skulls from behind; (3) exactly from the side, edge-on.', ''),
    'orc-hero/standard': thing('THE STANDARD', 'the ORC HERO', 'a rough wooden pole with a crossbar tied to it, on top a small dark horned skull; from the crossbar hangs a broad banner of worn BLUE cloth, its lower edge torn into three points, on it one hand-painted black sun with a ring of ragged white rays.', 'three views of the SAME object side by side, upright, same height: (1) strict front; (2) strict back, the same sun on the cloth; (3) exactly from the side, edge-on.'),
    'orc-hero/weapon': thing('THE SWORD', 'the ORC HERO', 'a long curved broad sword of dark grey steel that grows wider toward the end, one edge, a round iron guard, a grip wound with leather.', LIE),
}
if __name__ == '__main__':
    for k, t in P.items():
        u, n = k.split('/'); open(f'{W}/art/concepts/orcs/{u}/{n}-prompt.txt', 'w').write(f'T633 {u} {n}\n' + t); print(k, len(t))

# Shared parts (T645): the Goblin Shaman wears his own things on the body of the Goblin; wolf and lizard are drawn bare, their tack apart.
def change(name, *pairs):
    f = f'{os.path.dirname(os.path.abspath(__file__))}/{name}-prompt.txt'; t = open(f).read()
    for a, b in pairs:
        assert a in t, (name, a); t = t.replace(a, b)
    open(f, 'w').write(t)


change('goblin-shaman/views', ('Image 2 gives ONLY layout, pose and camera of the four figures: same places, same order. Never copy its person, build, face, hair, paint or clothes.',
       'Image 2 is the finished sheet of the common GOBLIN. The Shaman stands on EXACTLY THIS BODY: same height, head, face, ears, tusks, arms, hands, legs, feet and pose in each of the four figures, same places, same order. Only his clothes and his cap differ.'))
change('wolfrider/wolf', ('- no saddle: only one raw hide with fur as a pad and one broad leather girth, and a thick leather strap round the neck of the wolf that the rider can hold; no bridle, no armour on the wolf',
       '- the wolf is completely BARE: only its own fur, no hide pad, no girth, no strap round the neck, no bridle, no armour'), ('his sword and shield.', 'his sword and shield, the hide pad, the girth and the neck strap.'))
change('titan-orc/beast', ('with one broad leather girth', 'without any girth or strap'))
