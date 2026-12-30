# Writes the prompts of the buildings of the Orcs (T633): sheet, battle and four sides, and the levels of the Orchold. Run from the repository.
import os, subprocess
W = subprocess.run(['git', 'rev-parse', '--show-toplevel'], capture_output=True, text=True, check=True).stdout.strip()
LOOK = '''BUILDERS: the Orcs, a crude horde on bad land, in a dark, realistic, grown-up fantasy real-time strategy game.
MATERIALS: raw bark-stripped logs with pointed ends; low walls of dark red mud brick, uneven, bulging, smeared with clay; roofs of ochre-orange straw and hide in thick rough layers; thick pale hemp rope wound round every joint; long curved ivory-coloured horns and tusks of giant beasts; pitted dark iron; rough grey field stones. Real old use: rain streaks, soot, mud at the foot, frayed edges. No cut stone, no fine carpentry, no crackle over everything.
TEAM COLOUR: worn greasy blue (#2F5FA8), only on the parts named below; nothing else is blue.'''
END = 'Photographed realism like a real old building, calm surfaces, few and large shapes that read from far away. No cartoon, no toy look, no people, no text, no labels, no logo, no watermark.'
SUN = 'the sign of the horde, a black sun with a ring of ragged pale rays, painted by hand on worn BLUE'
B = {
    'orchold': dict(code='BKO0', name='the ORCHOLD, level 1, the seat of the warlord and heart of an orc camp', size='10 m wide and 8 m deep, 6 m high, 5 to 6 orcs side by side', parts=[
        'a raised mound of dark grey-brown trodden earth and field stones, knee-high to chest-high, with a flat top: the floor of an open hall; rough boulders at its foot',
        'over the REAR half a big sagging saddle-back ROOF of stitched ochre-orange hides over a ridge log, open at the front like a tent, held by eight thick upright logs with pointed tips and rope windings that stand higher than the edge of the roof',
        'no walls: under the roof one sees the dark earth floor',
        'on the open front half a big fireplace with charred logs',
        'at the front edge a short broad RAMP of raw planks up to the mound, between two thick short round posts wound with rope and two slanted beams as hand rails',
        'beside the top of the ramp two posts with a big pale beast skull on each',
        f'along the right side and front of the mound three short posts, on each a round shield with {SUN}']),
    'battleyard': dict(code='BABY', name='the BATTLEYARD, the barracks where orcs and goblins are trained', size='8 m wide and 7 m deep, the round tower 6 m high', parts=[
        'at the front left a thick squat ROUND TOWER of dark red mud brick, wider at the foot, with small square windows and thick log ends that stick out of the wall under the roof',
        'on it a big round pointed ROOF of ochre-orange straw like a bee hive, with three dark red spiral ropes round it; out of its edge and top grow five large curved ivory HORNS',
        'at the foot of the tower to the front a heavy door of raw planks with two iron bars; over it a broad board of worn BLUE',
        'behind it, joined to the tower, a long low rectangular YARD, twice as long as the tower is wide: a wall of dark red mud brick as high as a man and a half with small square barred openings, a thick log along the top',
        'the yard has no roof but a heavy GRID of crossed ochre logs over the whole of it, a pale bone knob on every crossing; through it one sees the dark sandy floor']),
    'goblin-tower': dict(code='BAGT', name='the GOBLIN TOWER, a shaky lookout and shooting platform', size='4 m wide and 4 m deep, 7.5 m high', parts=[
        'four groups of long thin raw LOGS as legs at the corners, slightly spread at the foot, tied with rope, with a few slanted braces; between them air, no walls, one looks through under the tower',
        'a lower square PLATFORM of dark planks at a little over half of the height',
        'an upper square PLATFORM of planks near the top, with a dark square hatch in its floor and a ladder that comes up through it',
        'the logs go on over the upper platform as posts with sharpened ivory-coloured tips, about ten all around, two crossed rails between them',
        'round the edge of both platforms hang overlapping round old shields of wood and iron like scales',
        f'on the front side of the lower platform three larger round shields side by side with {SUN}',
        'on the front corner of the upper platform a big pale skull of a horned beast']),
    'beast-pit': dict(code='BABP', name='the BEAST PIT, where wolves and beasts are kept', size='7 m wide and 6 m deep, the pit 2.5 m deep, the longest horn 4 m high', parts=[
        'a big oval PIT dug into the ground, seen from above like a bowl of ochre-brown earth with rough steep walls; for the model it stands as a low round wall of earth and planks, knee-high outside',
        'in the rear wall of the pit two low dark tunnel mouths, each with a thick round arch of worn BLUE painted wood: the dens',
        'the floor uneven, trodden, with gnawed bones; on the left at the front a sloping RAMP of grey stones that leads down',
        'round the edge nine thick short round POSTS, and from post to post a heavy sagging iron CHAIN',
        'outside round the edge about twelve huge curved ivory HORNS in groups that point outward and up, the longest at the back']),
    'hovel': dict(code='BPOH', name='the HOVEL, the round hut where the horde lives and keeps its loot', size='5 m wide and 4 m deep, 4 m high', parts=[
        'one round low HUT with a wall of dark red-brown mud between upright dark logs, as high as a man',
        'a very big round pointed ROOF of thick ochre-orange straw that hangs far over the wall like a hat, with four dark red spiral ropes round it, on top a short chimney of old iron',
        'at the front right a crooked door of raw planks with a slanted brace',
        'at the front left on the wall a big round shield of pale hide with a broad cross of four pointed strokes of worn BLUE',
        'at the right two long dark spears lean against the wall, on each hangs a long ragged strip of worn BLUE cloth',
        'round the foot a ring of flat grey field stones, and a short path of loose flat stones before the door']),
    'prison': dict(code='BAPR', name='the PRISON, where captured enemies are kept as slaves and ogres are hired', size='7 m wide and 7 m deep, 7 m high', parts=[
        'in the middle a thick round TOWER of dark red mud brick with rough boulders at its foot, one big barred window high on the front',
        'its upper third is a ring of about eighteen thick ochre LOGS with sharpened tips standing side by side, tied round with two pale ropes; no roof, inside on the floor one sees a broad ring of worn BLUE paint',
        'round the tower under the logs a wreath of curved ivory HORNS that point outward',
        'at four sides, on heavy beams that stick out of the tower, hang four big square CAGES of rusty riveted iron bars and plates, one at the front left, one at the front right, two behind; they are empty, dark inside, a little over the ground',
        'at the front a steep narrow STAIR of red bricks to a low barred door, between two rough pale rocks',
        'on the ground round the front half three rows of short sharp ivory horn SPIKES that stick out of the earth']),
    'shamans-hut': dict(code='BASM', name="the SHAMAN'S HUT, where goblin shamans brew and call the lightning", size='7 m wide and 5 m deep, 5.5 m high', parts=[
        'at the left a round HUT of dark red mud brick, wide at the foot and narrow above like a bee hive, thick log ends sticking out under the roof, one barred square window on the right',
        'a pointed ROOF of ochre-orange straw with dark red spiral ropes; from its top grows ONE enormous curved ivory HORN, as high as the hut itself',
        'a dark plank door with two bone bars, before it a little path of flat pale stones between three big curved horns that stick out of the earth',
        'behind at the right, touching the hut, a great round VAT of red clay with an iron rim, as high as a man, full to the edge with a black bubbling brew with green foam; a small barred fire hole at its foot',
        'at the far right a smaller iron KETTLE on a round stand of curved bones with a wooden crank, joined to the vat by a thick clay pipe; its rim is painted worn BLUE',
        'one long narrow flag of worn BLUE cloth hangs from the great horn']),
    'totem': dict(code='BWTP', name='the TOTEM, a magic guard that strikes enemies from far away', size='3 m wide and 2.5 m deep, 6 m high', parts=[
        'ONE thick straight round POST of dark weathered wood with deep long cracks, as thick as an orc, five times as high as thick',
        'on top of it ONE gigantic pale weathered SKULL of an ogre, half as wide again as the post, with teeth and lower jaw, that looks straight to the front; deep in both eye holes a small red ember light',
        'under the skull round the neck of the post two rings of sharp ivory horn SPIKES that stand out flat to all sides like a collar',
        'in the middle of the post one broad smooth band of worn BLUE paint all around',
        'round the foot six huge curved ivory HORNS that grow out of the ground, point outward and up, up to a third of the height, and a few rough grey stones']),
    'orc-tower': dict(code='BWTO', name='the ORC TOWER, the guard tower of the camp that throws rocks', size='3.5 m wide and deep, 7.5 m high', parts=[
        'ONE thick ROUND TOWER of uneven dark red-brown mud brick, a little wider at the foot, about two and a half times as high as wide',
        'at two thirds of the height a round step with a thick rope and two small barred windows under it',
        'the top part is a broader round DRUM of smeared mud brick with a thick round edge, short log ends stick out below',
        'on top a flat floor of ochre planks a little below the edge, with one square dark iron-framed hatch in the middle',
        'round the drum seven large curved ivory HORNS that point outward and up',
        'round the foot, a hand over the ground, one broad band of worn BLUE paint; a low dark plank door in it at the front']),
    'bone-walls': dict(code='BWE0', name='the BONE WALL of the evil races, in three pieces that lock together', size='the block 2 m wide, 2 m deep and 2.8 m high; the piece of wall 2 m long, 1 m thick and 2.4 m high', wall=True, parts=[
        'the material: old brown bones and earth pressed together into a dense dark mass, all outer edges straight and square, so that pieces fit side by side without a gap',
        'on each long face sunken square panels between short pale leg BONES that stand like pillars; in the middle of each panel ONE big pale weathered SKULL',
        'a thick flat cornice of pressed bones over the panels',
        'the top: a flat bed of pale small skulls, and along both long edges a row of curved ivory HORNS that point up and slightly outward',
        'at the foot, a hand over the ground, one broad straight band of worn BLUE paint round the whole piece at the same height',
        'the BLOCK for ends and corners is square and higher than the wall; the straight WALL piece has two panels on each long face']),
}
LEVELS = {
    2: ('BKO1', 'the same mound; now its left and front face are covered with raw planks and boulders; two rough ladder-like climbing frames of crossed logs lean on the left front in place of the ramp; a rail of logs with rope along the front edge; the roof is larger, on both ends of the ridge a bundle of three pale antler HORNS; under the roof at the right a first low wall of red mud brick with a plank door, and before it a pergola of raw ochre logs; no skull posts; five round shields with the blue sign on the front'),
    3: ('BKO2', 'the open hall has become a house: high walls of dark red mud brick with small square windows under the same great hide roof, which now stands one floor higher; the open terrace of earth before it stays, with the log rail; a broad stair of split logs at the left front; pergola of raw logs over a plank door at the right; antler horns on both ends of the ridge; five round shields with the blue sign on the front'),
    4: ('BKO3', 'the house of level 3, larger: a second lower wing of dark red mud brick with its own hide roof stands at the right front in place of the pergola, with a heavy round-arched plank door; a thick log post holds the open gable of the great roof; along the left stair a row of six big curved ivory HORNS; terrace, log rail, antler horns and five blue shields stay'),
    5: ('BKO4', 'the building of level 4 with two round red mud brick TURRETS that rise out of the great roof, one high at the ridge, one lower in front of it, each with small square windows, log ends and a pointed ochre straw roof like a bee hive, topped by one large ivory horn; everything else stays: right wing with arched door, gable post, horn row along the stair, terrace, rail, antlers, five blue shields; the greatest and most feared house of the horde'),
}
VIEWS3 = '(1) strict front at eye level, no perspective; (2) from the front left corner, the camera pitched 38 degrees down, as in a strategy game; (3) from the back right corner, the same camera pitched 38 degrees down'


def sheet(name, size, parts, views, first, extra=''):
    return f'''{LOOK}

SUBJECT: {name}. Real size {size}; an orc is 1.85 m high, doors are made for him.

REFERENCES
Image 1, small and blurred, is the ORIGINAL building of a strategy game of 2002, seen from its front corner; bright green there is the team colour. Whoever knows the old game must recognise it at once: outline, place and number of the parts stay. Only the quality is new.
{first}{extra}

PARTS, all of them must be there and the same in every view:
''' + '\n'.join('- ' + p for p in parts) + f'''

PICTURE: a wide sheet, three views of the same building side by side in one row, same scale, evenly spaced over the full width: {views}. Everything is whole, nothing touches the edge or its neighbour. Plain pure white background, no ground, no grass, no cast shadow, flat even light. {END}
'''


def four(name, parts, level=''):
    return f'''SUBJECT: the four sides of {name}, for a 3D game model: the SAME finished building four times.

REFERENCE
Image 1 is the DESIGN, three views of it (front, front corner from above, back corner from above): draw exactly this building, its parts, their number, place and size, materials and colours. {level}

PARTS:
''' + '\n'.join('- ' + p for p in parts) + f'''

FOUR FIGURES in one row, from left to right, on one ground line, same scale, foot, eaves and top at exactly the same heights:
(1) the strict FRONT;
(2) its LEFT side: the camera stands at the building's own left (the right hand of someone who looks at its front); the front of the building points to the LEFT edge of the picture;
(3) exactly from BEHIND: left and right are swapped against the front;
(4) its RIGHT side: the front of the building points to the RIGHT edge of the picture.
Each part stands at the place that image 1 shows: a part at the left in the front view is at the right in the back view and hidden or near in the side views.

PICTURE: orthographic elevations, camera at half height, straight on, no perspective, nothing seen from above. Clear white space between the figures; everything whole. No loose props. Plain pure white background, no ground, no shadow, soft neutral even light. {END}
'''


def battle(name, size, scene):
    return f'''SUBJECT: a picture of our strategy game with {name}.

REFERENCES
Image 1 is the DESIGN of the building, three views of it: the building looks exactly like that, seen from its front left corner as in the second view.
Image 2 is an approved picture of our game: take from it exactly the camera (38 degrees down), the dark muddy ground with tufts of grass, the low warm light and the long shadows. Its people are not in this picture.
Image 3 is the common Orc: every orc in the picture looks like that.

PICTURE: wide 16:9, camera, ground and light of image 2. The building stands in the middle on trodden earth, whole, about a third of the picture wide; it is {size}. {scene} The orcs are small, true to that scale. Photographed realism, natural proportions. No other building, no interface, no health bars, no blood, no text, no logo, no watermark.
'''


SCENE = {
    'orchold': 'The fire burns with smoke. Two orcs guard the ramp, five orcs stand around the camp.',
    'battleyard': 'Six orcs with curved swords stand in two rows before the door, two others fight for practice.',
    'goblin-tower': 'One small goblin keeps watch on the upper platform; three orcs walk past the foot.',
    'beast-pit': 'Two giant blue-black grey wolves walk in the pit, two orcs look in from the edge, one orc leads a wolf down the ramp.',
    'hovel': 'Thin smoke comes from the chimney. Three orcs sit before the door, one carries a sack.',
    'prison': 'Two orcs guard the stair, two others walk around it. Nobody hangs in the cages.',
    'shamans-hut': 'Green steam rises from the vat; one small goblin shaman with a staff and a fan of feathers stands beside it, three orcs wait.',
    'totem': 'A thin red light burns in the eyes; four orcs stand near it.',
    'orc-tower': 'Two orcs stand on the top with rocks in their hands, three orcs stand at the foot.',
    'bone-walls': 'It is a longer straight wall of six wall pieces between two blocks, with a corner block and three more pieces that go to the back; five orcs stand behind and before it.',
}
if __name__ == '__main__':
    H = f'{W}/art/concepts/orcs/buildings'
    REST = 'Image 2 is the FINISHED sheet of another building of the same camp: take ONLY its realism, materials, light, white background, layout and the camera of the three views, never its shape.'
    for u, d in B.items():
        os.makedirs(f'{H}/{u}', exist_ok=True); w = lambda n, t: open(f'{H}/{u}/{n}.txt', 'w').write(f'T633 {u} {n}\n' + t)
        views = VIEWS3 if not d.get('wall') else '(1) at the left the square BLOCK from its front corner, the camera pitched 38 degrees down; (2) in the middle one straight WALL piece of the same scale, the same camera; (3) at the right a corner: one block with a wall piece on two sides, the same camera'
        w('sheet-prompt', sheet(d['name'], d['size'], d['parts'], views, REST if u != 'orchold' else ''))
        w('battle-prompt', battle(d['name'], d['size'], SCENE[u]))
        t = four(d['name'], d['parts'])
        if d.get('wall'):
            t = t.replace('the four sides of', 'four elevations of').replace(t[t.index('FOUR FIGURES'):t.index('PICTURE: ')], 'FOUR FIGURES in one row, from left to right, on one ground line, same scale, the blue bands at the same height: (1) the BLOCK, strict front; (2) the WALL piece, strict front of its long face; (3) the WALL piece seen exactly from its short end; (4) the BLOCK seen exactly from its side. The ends of the wall piece are flat and straight.\n\n')
        w('views-prompt', t)
        open(f'{H}/{u}/wbc2-details.md', 'w').write(f"# {u}: parts of the WBC2 original ({d['code']}), as we draw them\n\nFrom `{d['code']}.RLE`, one view only: there is no picture of the back, it is ours.\n\nSize in the match: {d['size']}.\n\n" + '\n'.join('- ' + x for x in d['parts']) + '\n')
    for n, (code, what) in LEVELS.items():
        w = lambda k, t: open(f'{H}/orchold/level-{n}-{k}.txt', 'w').write(f'T633 orchold level {n} {k}\n' + t)
        name = f'the ORCHOLD, LEVEL {n}, the seat of the warlord, raised from the level below on the same plot'
        ext = f'\nImage 2 is our FINISHED sheet of level {n - 1} of the same building: the same plot, size, scale, materials, light, layout and camera of the three views. What image 1 keeps from it stays at the same place.'
        w('sheet-prompt', sheet(name, B['orchold']['size'].replace('6 m high', f'{[0, 6, 6.5, 8, 8.5, 10][n]} m high'), [what], VIEWS3, '', ext.strip()))
        w('views-prompt', four(name, [what]).replace('(front, front corner from above, back corner from above): draw exactly this building, its parts, their number, place and size, materials and colours.', ', all from the front and its corner: draw exactly this building, its parts, their number, place and size, materials and colours. Its back is not shown there: keep it plain and in the same style, the same roof coming down over closed walls of the same material, no second door, no stairs, no shields.').replace('views of it , all', 'views of it, all'))
    print(sorted(os.listdir(H + '/orchold')))
