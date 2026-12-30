# Prompts of the view sheets of the Minotaurs (T637), after those of the Barbarians (T630)
import os
D = os.path.dirname(os.path.abspath(__file__)) + '/'
LOOK = 'Plain pure white background, no floor, no shadow, no text, no labels, no lines, no logo, soft neutral even light. Photographed realism with worn materials; calm surfaces, no network of cracks.\n'
END = '''PICTURE: a wide sheet. Orthographic look, camera at chest height, not from above, no perspective. The figures do not touch each other, clear white space between them; everything is whole inside the picture, with a margin above the horns. ''' + LOOK
HEAD = '''- the head is that of the first view of image 1: lean, short, wedge-shaped, black, a heavy frowning brow over amber eyes, dark narrow muzzle, small pointed ears laid back in the mane; the head is carried upright, the mouth CLOSED. Never a cow or an ox'''
HOOF = 'legs straight like a man\'s, knees forward, never bent backward like an animal\'s'


def body(who, parts, out, left, back, right, one='minotaur'):
    foot = 'hoof' if one == 'minotaur' else 'foot'
    return f'''SUBJECT: turnaround sheet of {who} for a 3D game model: the SAME {one} four times, in T-POSE, standing, empty hands.

REFERENCES
Image 1 is the APPROVED DESIGN, three views of him: draw exactly this {one}, his head, body, skin, clothes, materials and colours. Its third view shows his back.
Image 2 gives ONLY layout, pose and camera of the four figures: same places, same order. Never copy its person, build, hair, paint or clothes.

THE {one.upper()}, the same in all four figures ("left" and "right" are his own):
{parts}
LEAVE OUT: {out}.

FOUR FIGURES in one row, from left to right, on one ground line, same height; top of the head, shoulders, belt, hem and soles at exactly the same heights, arms of the same length:
(1) strict FRONT, looking at the camera, arms straight out horizontally at shoulder height.
(2) exact profile from HIS LEFT side: he faces the LEFT edge of the picture. His near arm is raised to shoulder height and points straight AT THE CAMERA, so that it is seen end-on: the open hand, foreshortened, lies in front of the shoulder and hides it in part. The arm does NOT hang down. The far arm is hidden behind the body. The legs are exactly one behind the other: only ONE leg and one {foot} are seen. {left}
(3) exactly from BEHIND, arms straight out, no face. {back}
(4) exact profile from HIS RIGHT side: he faces the RIGHT edge of the picture, the near arm raised and pointing straight AT THE CAMERA as in (2), only ONE leg and one {foot} seen. {right}
Hands open and flat, palms DOWN, four fingers straight and together, thumb apart pointing forward, five fingers on each hand. Legs straight, shoulder width apart, a clear white gap between the legs in (1) and (3).

{END}'''


def long(who, what, thing, side, up='the handle at the left, the head at the right'):
    return f'''SUBJECT: ONLY {what} of {who}, as an object for a 3D game model. No person, no hand, nothing else.

REFERENCE
Image 1 is the approved design: copy the weapon that he holds in his right hand exactly, its shape, proportions, materials and colours, never the figure.

THE WEAPON: {thing} Where the hand was, the grip is whole.

PICTURE: two views of the SAME weapon, lying exactly horizontal, one above the other, {up}, both ends on the same two vertical lines, wide white space between them: (1) above, {side} Orthographic look, no perspective, no tilt. Each is as wide as the picture allows with a margin of 4 percent, and is whole. {LOOK}'''


def upright(who, what, thing, views):
    return f'''SUBJECT: ONLY {what} of {who}, as an object for a 3D game model. No person, no hand, nothing else.

REFERENCE
Image 1 is the approved design: copy the piece that he holds in his left hand exactly, its shape, proportions, materials and colours, never the figure. Its third view shows the back.

THE PIECE: {thing} Where the hand was, the pole is plain wood.

PICTURE: three views of the SAME piece, standing exactly upright side by side, same height, top and foot on the same two horizontal lines, wide white space between them: {views} Orthographic look, no perspective, no tilt. Each fills 94 percent of the height of the picture and is whole. {LOOK}'''


AXE = 'the broad faces of both blades flat to the camera, one blade above and one below the shaft, exact mirror images; (2) below, the weapon turned 90 degrees around its own shaft, so that the sharp cutting edge of one blade points straight AT THE CAMERA: the blade is only a slim long horizontal spindle that lies along the shaft in front of the socket, as long as the blade is from horn to horn, pointed at both ends, hardly thicker than the socket, with the bright cutting edge as a thin line along its middle. No blade stands up or hangs down in (2).'
P = {}
P['minotaur-views'] = body('the MINOTAUR, the common warrior', f'''{HEAD}; a pale scar across brow and one eye
- wide pale horns with black tips, one unbroken growth, out to the sides, then forward and up
- a dark rough mane from between the horns down the neck, over the collar, to between the shoulder blades
- body of a mighty man, warm brown bare skin with old scars; {HOOF}
- the open sleeveless coat of thick worn BLUE cloth to the hips, a broad dark brown fur edge round collar, arm holes, front and frayed hem; it stays open in front and shows bare chest and belly; the arms are bare to the wrists
- broad dark leather war belt with the oval bronze buckle
- war kilt of thick ragged dark brown leather strips to the knee, all around
- dark leather wraps with one bronze band on BOTH forearms
- short dark hair from the knee down, big black cloven hooves''', 'the flail', 'The horn is seen from the side.', 'The blue back of the coat is one large plain surface under the mane.', 'The same as (2), mirrored.')
P['king-views'] = body('the MINOTAUR KING, the general', f'''{HEAD}; a scar across the brow, streaks of grey in the mane
- very long wide horns, brown-pale with black tips, one narrow bronze ring on each
- a great dark brown mane that falls over neck and shoulders and down the middle of the back to a point; it leaves the outer half of the shoulders free
- enormous carved bare torso and arms, warm brown skin with many scars; {HOOF}
- a very broad sash of worn BLUE cloth wound round the waist, closed in front by the great bronze buckle in the form of two horns; one broad ragged end of the cloth hangs down BEHIND to the back of the knees, none in front
- a long loincloth of dark brown shaggy fur, pointed in front to the knees, behind and at the sides shorter; bare thighs
- dark leather bracers on BOTH forearms
- under EACH knee a broad cuff of worn steel with thick short spikes over a brown leather wrap
- dark hair on the shins, big pale grey cloven hooves''', 'the axe', 'The end of the blue cloth hangs behind the legs.', 'The hanging blue cloth is in the middle.', 'The same as (2), mirrored.')
P['hero-views'] = body('the MINOTAUR HERO, a young champion', f'''{HEAD}; a pale scar on the brow
- horns pale with black tips, one unbroken growth, out to the sides, then up and forward
- a black glossy mane round the neck and down to between the shoulder blades
- athletic carved bare torso, warm brown skin, one long scar across the chest; {HOOF}
- a cloak of worn BLUE cloth on his LEFT shoulder only: it is held by a round bronze brooch at the left collar bone, lies over the top of the left shoulder and hangs down BEHIND the left half of the back to the upper thigh; the raised left arm itself is free and bare below the shoulder; the right shoulder is bare
- wide dark leather belt with the crescent bronze buckle
- a loincloth of dark shaggy fur, pointed in front and behind to above the knees; bare thighs
- dark leather bracers with a bronze edge on BOTH forearms
- under EACH knee a cuff of worn steel with thick short spikes, below it brown leather wraps
- big dark grey cloven hooves''', 'the axe and the standard with its banner', 'This is the side WITH the blue cloak: it lies on the near shoulder and falls behind it.', 'The blue cloak covers the LEFT half of the back, at the LEFT side of this figure; the right half is bare skin.', 'This is the side WITHOUT the cloak: bare shoulder; only a narrow edge of blue may be seen at the back.')
P['shaman-views'] = body('the old MINOTAUR SHAMAN, the fire mage', f'''{HEAD}; very old and wrinkled, his LEFT eye milky white
- instead of horns two tall branching pale bone ANTLERS that rise steeply and fork into short points, thick, alike on both sides
- a long wild grey-brown mane round cheeks, jaw and neck and down to the middle of the back; it leaves the outer half of the shoulders free
- lean strong bare torso, brown skin; three broad strokes of white clay on each half of the chest, two white bands round EACH upper arm
- a gold necklace of three square plates, the middle one with an angular spiral
- a dark red-brown leather belt with an oval steel buckle and pointed leather flaps all around
- a wide wrapped skirt of worn BLUE cloth round the hips, ragged, longest in the middle in front and behind, to under the knees; under it thighs wrapped in dark hide with straps
- dark leather wraps on the shins, brown hair round the ankles, black cloven hooves; {HOOF}''', 'the staff', '', 'The blue cloth hangs over the middle of the back of the legs.', 'The same as (2), mirrored.')
P['bearer-views'] = body('the BEARER who pulls the great skull wagon', '''- a strong bare-chested man, thick neck, broad back, heavy arms and thighs, sweat and soot on the skin; exactly the man of image 1, who pulls there, here standing upright
- a closed hood of dark brown leather over the whole head, with narrow eye holes and seams, tight to the skull
- a short ragged kilt of dark brown leather to the middle of the thighs, a broad leather belt
- plain dark leather cuffs on BOTH wrists
- shins and feet wrapped in rough brown hide bound with straps, closed toes, no laces, no modern boots''', 'the rope, the wagon and the skull', '', 'A seam runs down the back of the hood.', 'The same as (2), mirrored.', one='man')
P['basilisk-views'] = '''SUBJECT: turnaround sheet of the BASILISK for a 3D game model: the SAME beast three times, standing still.

REFERENCE
Image 1 is the APPROVED DESIGN, three views of it: draw exactly this beast, its build, head, eyes, stone skin, plates, tail, claws and colours.

THE BEAST, the same in all three figures: a low, broad, heavy lizard body, legs bent out at the sides, a long thick tail that tapers; skin like dark grey-brown rock with big rough stone lumps on shoulders and hips; a long pointed closed snout like a beak; one very large round deep red eye with a small bright centre on EACH side of the head; on the shoulders TWO tall blue stone plates side by side, the tallest of all, and behind them one single row of blue plates along the middle of the back, smaller and smaller to the tip of the tail; every plate worn BLUE with dark edges; broad feet with five long dark claws.

THREE FIGURES in one row, from left to right, on one ground line, same scale; back, belly and feet at the same heights:
(1) exact profile from ITS LEFT side, it faces the LEFT edge of the picture; neck, head and tail straight in line with the body, the tail stretched straight back just above the ground;
(2) strict FRONT, the snout straight to the camera, both eyes seen, the two tall plates above the head;
(3) exactly from BEHIND, the tail straight toward the camera, the row of plates above it.
Neutral stand: four legs apart, clear white gaps between them and the belly; in (1) all four legs are seen, near and far ones a little apart. The body is symmetrical, left and right side alike.
The side view fills about 60 percent of the width of the picture.

''' + END.replace('camera at chest height, not from above', 'camera at the height of its back, not from above').replace('above the horns', 'all around')
P['cauldron-views'] = '''SUBJECT: turnaround sheet of the great SKULL CAULDRON of the Titan for a 3D game model: the SAME object three times. No people, no ropes, no wheels.

REFERENCE
Image 1 is the APPROVED DESIGN, three views of it: draw exactly this skull, crown, horns and wagon, their shapes, sizes, materials and colours.

THE OBJECT, the same in all three figures: a gigantic old yellow-grey bone skull without lower jaw, a row of worn upper teeth, two deep eye holes and a nose hole that glow red like embers inside; on its cut top a broad ring of worn BLUE paint with narrow bronze edges and one thin bronze maze line; on the ring a wreath of horns, bone with dark tips, held by bronze collars: two very large curved ones at the left and right, two tall upright ones, short thick ones between them, arranged alike on the left and right half; the cauldron is filled with glowing molten red to just under the edge, a flat surface, without drops or sparks above it; the skull sits on a low heavy wagon frame of dark beams with old bronze fittings and TWO thick round axles across, whose bare ends stick out at both sides.
LEAVE OUT: the FOUR WHEELS, the bearers, the ropes, flying sparks.

THREE FIGURES in one row, from left to right, same scale; crown, eye holes, teeth and wagon frame at the same heights:
(1) exact profile from ITS LEFT side, the face of the skull looks to the LEFT edge of the picture, the axles are seen end-on as two round discs;
(2) strict FRONT, the face straight to the camera;
(3) exactly from BEHIND, the smooth back of the skull.
The object is symmetrical, left and right half alike.

''' + END.replace('camera at chest height, not from above', 'camera at the height of the middle of the skull, not from above')
P['wheel-views'] = '''SUBJECT: ONLY ONE WHEEL of the wagon of the Titan, as an object for a 3D game model. No wagon, no axle, nothing else.

REFERENCE
Image 1 is the approved design: copy the big wheel of the wagon at the right front of its first view exactly, its build, materials and colours.

THE WHEEL: a thick heavy disc of dark old planks, a broad rim of worn bronze with round rivets, four broad bronze spokes that form the letter X over the wood, a round bronze hub cap in the middle. Round, exact and whole.

PICTURE: two views of the SAME wheel side by side, same height, wide white space between them: (1) at the left, the outer face, exactly flat to the camera, a perfect circle, the spokes as an upright X; (2) at the right, the wheel seen exactly edge-on: an upright rectangle with the bronze tread with its rivets, as thick as a quarter of its height, the hub sticking out a little at both sides. Orthographic look, no perspective, no tilt. Each fills 80 percent of the height of the picture. ''' + LOOK
P['minotaur-flail'] = long('the common MINOTAUR', 'THE FLAIL', 'a short thick wooden grip bound with dark leather, an iron collar and a ring at its end; a chain of exactly FIVE big thick iron links; a heavy round ball of dark pitted iron with thick short conical spikes spread evenly over it. The links are thick and simple, with clear openings.', 'grip, chain and ball in one straight line, the chain pulled tight; (2) below, the whole weapon turned 90 degrees around its own length: the ball looks the same, each link that was seen broad is now seen narrow and the other way round.', 'the grip at the left, the ball at the right')
P['king-axe'] = long('the MINOTAUR KING', 'THE DOUBLE AXE', 'ONE huge double axe: a thick straight dark wooden shaft, its upper part bound with dark leather, an old bronze cap at the end; a long square steel socket with one plain angular maze line cut into it; two enormous wide crescent blades of worn pitted grey steel with long pointed horns and a bright cutting edge with old notches. The sizes of blades and shaft against each other are exactly those of image 1.', AXE, 'the end of the shaft at the left, the axe head at the right')
P['hero-axe'] = long('the MINOTAUR HERO', 'THE ONE-HANDED DOUBLE AXE', 'ONE short double axe: a straight wooden shaft bound with dark leather, an iron cap at the end; an iron socket; two wide crescent blades of dark worn steel with pointed horns and a bright cutting edge. The sizes of blades and shaft against each other are exactly those of image 1.', AXE, 'the end of the shaft at the left, the axe head at the right')
P['hero-standard'] = upright('the MINOTAUR HERO', 'THE STANDARD', 'a long straight rough dark wooden pole; near its top a crossbar of rough wood bound on with leather; on the very top an old bronze skull of a bull with wide horns; from the crossbar hangs, by leather loops, a three-cornered banner of heavy evenly worn BLUE cloth (#2F5FA8) with ragged edges, its point down; on it one large plain white painted bull head seen from the front. The banner hangs straight and nearly flat, with few soft folds, in front of the pole; no light spot on it.', '(1) strict FRONT, the banner flat to the camera; (2) exactly from the LEFT side, edge-on: the crossbar is seen end-on, the banner is a narrow slightly waved strip in front of the pole, the bronze skull in profile; (3) exactly from BEHIND: the pole runs in front of the banner, which shows the same white bull head on its back.')
P['shaman-staff'] = upright('the MINOTAUR SHAMAN', 'THE STAFF', 'a long dark gnarled wooden staff, a little uneven but straight as a whole, thicker than a man\'s wrist; three worn steel rings under the head; on top a real bleached bone skull of a bull with a long narrow face, cracked, with two short dark horns ringed in gold; in both eye holes glows a small orange ember, no flames.', '(1) strict FRONT, the face of the skull to the camera; (2) exactly from the LEFT side, the skull in profile, its nose to the LEFT edge of the picture; (3) exactly from BEHIND, the back of the skull.')
for n, t in P.items():
    assert len(t) < 9900; open(f'{D}{n}.txt', 'w').write(t); print(n, len(t))
