#!/usr/bin/env python3
"""Prompts of the building sites, the levels of the White Tower and the walls of the High Elves (T664).
<building>/stage-<1|2>{,-sides,-in-game}-prompt.txt, white-tower/level-<2..5>{,-sides,-in-game}-prompt.txt, walls/*.txt.
write_stages.py jobs <media folder> <first|second>   prints the queue: tag|prompt|output|references"""
import os,sys
from write_buildings import B,SEEN,FAM,ALL,H
NAMES=list(B)
CRANE='exactly ONE medieval treadwheel crane of heavy pale timber at the RIGHT of the building seen from the front, close to it: braced foot, mast, slanted jib, one rope with a net of cut stones, a wooden treadwheel at its foot'
STOCK='pale cut stones in two neat square stacks in one row at the front left, squared timber in one straight pile beside them, a clear swept way to the entrance; no heaps, no debris'
# what stands in stage 1 (a third of the work) and in stage 2 (two thirds)
SITE={
'white-tower':('the full round footing of the tower with the feet of its four buttresses and the two sloping walls beside the steps; on it the first courses of pale stone, waist high, an open ring with trodden earth inside; the lower round step laid; two squared posts mark the door; one low trestle with planks along the front left',
 'the round tower stands to two thirds of its height, open at the top, dark inside; buttresses, steps and sloping walls finished; the pointed stone arch of the door stands, still bare stone with a timber support inside and no door leaves; the window is an opening; two level rings of plank walkway on few thick poles round the tower with two straight ladders; NO golden crown: on trestles at the left lie three golden merlon pieces in one row'),
'tree-of-gold':('the tree is GROWN, not built: a young tree of 4 m with a trunk as thick as a man is tall, ten short young roots that begin to spread in a star, a small round crown of a few golden-yellow leaves; round it a ring of trodden earth with pegs and string that shows how far the roots will go; three straight timber props hold the trunk; two of the five standing stones stand, without paint, the others lie in one row',
 'the same tree at two thirds of its final size: thick twisted trunk, ten long roots, a crown of bare branches with golden-yellow leaves only on their inner half; in the trunk the oval opening of the door with its frame of plain wood, no door leaf; plank walkway on few thick poles round the trunk with one straight ladder; the five standing stones stand in their ring, still without blue paint'),
'healer':('the round platform laid in pale stone with its two steps, in its middle the round hole of the lower basin, dry, of bare stone without golden rim; at the four corners only the lowest two courses of the sloping stone legs, knee high, cut off flat, bare pale stone, no slate, no green, not standing up; no upper basin, nothing of gold',
 'platform and steps finished, the lower basin with its golden rim but DRY; the four sloping legs stand to full height, bare stone without slate faces, held by a timber centring in the middle; the upper basin is NOT there: it stands dry on a wooden cradle on the ground at the left, bare stone; a level plank walkway on few thick poles round the legs with one ladder'),
'shooting-range':('the long field levelled and strewn with earth, no white lines; round it in the final outline the footing of the low wall, one course of pale stones, with its round end; two pairs of pegs with string across the field; the posts of the targets stand, without targets',
 'the low wall finished along both long sides, half high at the round end with a stepped edge, without blue signs; TWO of the five golden hoops stand over the round end, held by three timber props, the other hoops lie flat in one stack at the left; the wooden rail stands without targets; no golden spheres, no white lines'),
'merchant':('the footings of the three round towers and of the short walls between them, the complete outline; on them the first courses of pale stone, waist high, open rings with trodden earth inside; the round step laid; two squared posts mark the door; one low trestle with planks along the front left',
 'the two side towers stand to three quarters, the tall middle tower to half of its final height, all open at the top and dark inside; the pointed stone arch of the door in bare stone with a timber support inside, no door leaves; the narrow windows are openings; short walls without roofs; one level ring of plank walkway on few thick poles round the middle tower and one at each side tower, two ladders; NO roof, NO golden crowns: the golden spire lies on a wooden cradle at the left'),
'dragon-shrine':('the round basin as a shallow dug pit with a clean edge, floor of pale flat stones, DRY; round it the first course of the large wall blocks, knee high; the feet of the four corner posts, no higher than the wall, flat on top; in the middle the square foot of the tall stone; NOTHING of gold anywhere, no spheres',
 'the round basin wall finished in bare stone, DRY, no blue band; the four corner posts stand, without spheres and leaves; the tall tapered stone stands in the middle to its full height, plain, without golden signs, with a plank walkway on four thick poles and one ladder round it; NO crescent, NO claws: the golden crescent lies on a wooden cradle at the left'),
'tower-of-the-moon':('the footing in the outline of eight round shafts like a flower, wide at the foot, on it the first courses of pale stone, waist high, open with trodden earth inside; two squared posts mark the door; one low trestle with planks along the front left',
 'the bundle of eight shafts stands to the height of the terrace, about half of the final height, open at the top and dark inside, windows are openings; the pointed arch of the door in bare stone with a timber support, no leaves; NO terrace parapet, NO upper storey, NO roof; two level rings of plank walkway on few thick poles with two ladders; the golden spire lies on a wooden cradle at the left'),
'dragonstone':('the lowest of the three six-sided steps laid, bare stone; round it in the shape of a horseshoe, open in front, the first course of the wall blocks, knee high; pegs with string mark the middle; the opening of the horseshoe is as wide as the steps, it points to the viewer in views (1) and (2) and AWAY from the viewer in view (3), where the closed round back of the wall is nearest',
 'the three six-sided steps finished in bare stone without gold or blue; the short round stone block stands in the middle, bare, inside a plain timber frame; the horseshoe wall at full height at the back, falling in clean steps to one course at its two ends; NO claws, NO crescent, NO spheres: the large golden crescent lies on a wooden cradle at the left'),
'high-elf-tower':('the round footing with the first courses of pale stone, waist high, an open ring with trodden earth inside; two squared posts mark the door; one low trestle with planks along the front left',
 'the slim round tower stands to two thirds of its height, open at the top and dark inside, without golden bands; the small pointed door frame in bare stone with a timber support, no leaf; two level rings of plank walkway on few thick poles with two ladders; NO roof, NO blue ring; the golden spire lies on a wooden cradle at the left')}
EDGE='Unfinished walls END IN STONES: the open top is a clean stepped edge of single squared pale limestone blocks, seen from above as two stones thick with mortar between. Never torn, melted or crumbling.'
def site(u,s):
    a0='NOTHING BLUE yet: the team colour comes last.'
    code,n,what,size,_=B[u]; tree=u=='tree-of-gold'
    edge='NOTHING IS BUILT OF STONE HERE: no wall, no ring of masonry, no foundation, no steps of stone. The tree grows out of plain trodden earth; the only stones are the five standing stones.' if tree else EDGE
    crane=CRANE.replace('a net of cut stones','one of the standing stones hanging in straps') if tree else CRANE
    stock='squared timber in one straight pile at the front left; no cut stones, no heaps, no debris' if tree else STOCK
    return f'''SUBJECT: a CONSTRUCTION STAGE of the {n} OF THE HIGH ELVES, {what}, for a dark, realistic, grown-up fantasy real-time strategy game. A real, well-run medieval building site by master masons: believable and ORDERLY.

REFERENCE
Image 1 is the FINISHED building, three views. The unfinished one has the same footprint, materials, stones and size; only less of it stands.

{FAM}
THIS IS STAGE {s} OF 3, {'FOUNDATION, one third of the work' if s==1 else 'HALF BUILT, two thirds of the work'}: {SITE[u][s-1]}.
{edge}
CRANE: {crane}.
STOCK: {stock}.
{'NOTHING BLUE AND NOTHING OF GOLD yet: no golden spheres, no golden bands, only bare stone, earth and timber.' if s==1 and not tree else a0}
Size: about {size} when finished; a man is 1.85 m. Few big clear shapes that read from high above.

FOR ALL: {ALL}

PICTURE: a wide sheet, three views of the same site side by side, same scale, not touching, everything whole with a margin: (1) front at eye level; (2) front from the game camera, 38 degrees down; (3) back from the same camera, 38 degrees down. The crane is in all three: at the right in (1) and (2), at the left in (3). Plain pure white background, no ground, no people, no shadow, flat even light, no text, no labels, no logo.
'''
def straight(n,what,seen,extra,when='FINISHED'):
    return f'''SUBJECT: four straight elevations of {what} of the {n} of the High Elves for a 3D game model: the SAME object four times.

REFERENCES
Image 1 is the DESIGN, three views of it: draw exactly this, every part, number, place, proportion, material and colour, not more finished and not less. Its third view shows the back.
Image 2 shows four elevations of the same building when it is {when}: take from it the ORDER and DIRECTION of the four figures and how steps, entrance, buttresses and walls look in profile. What image 1 does not have is not drawn.

FOUR FIGURES in one row, from left to right, on one ground line, exactly the same scale and height, every edge at the same height in all four:
(1) strict FRONT;
(2) the side seen when standing at its OWN LEFT, its front pointing to the LEFT edge of the picture: {seen[0]};
(3) strict BACK;
(4) the side at its OWN RIGHT, its front pointing to the RIGHT edge of the picture: {seen[1]}.
{extra}
Orthographic elevations like an architect's drawing, camera level at half height: no perspective, not from above, no top surfaces seen. What stands on the left in the front stands on the right in the back.

PICTURE: a wide sheet, everything whole with a margin, clear white space between the figures. Plain pure white background, no ground, no people, no shadow, flat even light. Photographed realism with worn materials, calm surfaces. No text, no labels, no lines.
'''
ENTRY='the entrance and its steps stand out in profile at the LEFT edge','the entrance and its steps stand out in profile at the RIGHT edge'
def site_game(u,s):
    code,n,what,size,_=B[u]
    return f'''SUBJECT: the building site of the {n} of the High Elves in our strategy game.

REFERENCES
Image 1 is the DESIGN of the site, three views: the site in the picture looks exactly like it, seen as in its second view, not more finished and not less.
Image 2 is a picture of our game with the FINISHED building: take from it exactly the camera (38 degrees down), the ground, the light and the size and place of the building. The soldiers in it do NOT appear.
Image 3 shows the BUILDERS, the Wisps: hovering glass balls in a golden frame with a blue cap, as big as a man's chest. Take only them from it.

{'The building has exactly THREE towers: one at the left, one in the middle, one at the right.' if u=='merchant' else 'The wall is a HORSESHOE: at the front, towards the viewer, it is WIDE OPEN, as wide as the steps in the middle.' if u=='dragonstone' else ''}
PICTURE: wide 16:9. The site stands whole in the middle on trodden earth, wide open ground round it. Five Wisps of image 3 hover at chest height and higher round the walls, each at a job: each holds one squared stone or one beam in the air by a thin thread of pale light. There is exactly ONE crane, close to the building at its right; no crane at the left. No people. Overcast daylight, bright and even, soft shadows. Photographed realism. No other building, no interface, no text, no logo.
'''
# ---- levels of the White Tower: each keeps the level below
KEEP='the whole tower of image 1 stays as it is, stone by stone: round body, buttresses, steps, blue arch, door, golden spheres, window, and its wide golden crown'
L2='ON its roof stands a second, narrower round storey of the same pale stone, two thirds as wide, 5 m high, with one narrow dark window at the left and one small pointed door of dark planks in a wooden frame that opens on the terrace behind the first golden crown; it ends in a second, smaller golden crown of the same old golden merlons with a row of small golden balls under it'
L3='over the second crown a wide eight-sided pointed roof of warm orange-brown wooden shingles that covers the second roof, on it a tall golden twisted spire'
L4='two small round turrets of pale stone hang on stone brackets at the second storey, over the first crown: one at the front LEFT, a little lower, one at the back RIGHT, a little higher; each has one narrow dark window, a steep pointed roof of orange-brown shingles and a thin golden spire'
L5='a third slim round turret of pale stone rises behind the main roof, at the back right, higher than the main spire: narrow dark windows, a steep pointed roof of orange-brown shingles, a golden spire; it is the highest point of the whole keep'
LEVELS={2:([L2+', with a flat stone floor and a wooden trap door'],20),3:([L2,L3],24),4:([L2,L3,L4],24),5:([L2,L3,L4,L5],28)}
BACK={5:'WHERE THE TURRETS ARE IN VIEW (3), FROM BEHIND: left and right change places. The tallest turret and the turret of the back right stand at the LEFT of the picture, nearest to the viewer; the low turret of the front left stands at the RIGHT, half hidden behind the tower. All spires are whole, with white space above them: draw the keeps a little smaller.\n'}
def level(l):
    parts,h=LEVELS[l]
    return f'''SUBJECT: the WHITE TOWER OF THE HIGH ELVES at LEVEL {l} of 5, the main keep of the race raised higher, for a dark, realistic, grown-up fantasy real-time strategy game.

REFERENCES
Image 1 is the keep at LEVEL {l-1}, three views, finished and approved: the SAME building, same camera, same stones, same layout of the sheet.
Image 2 is the ORIGINAL of level {l} in a strategy game of 2002, enlarged: it shows which parts are added and where. Its bright green is worn BLUE here, its grey shadow is not a part.

{FAM}
WHAT STAYS: {KEEP}.
WHAT STANDS ABOVE IT AT THIS LEVEL, all of it:
'''+'\n'.join('- '+p for p in parts)+f'''
{BACK.get(l,'')}Nothing else is added. Size: 10 x 8 m on the ground as before, now {h} m high; the door is 2.5 m high. Another outline than level {l-1} at first sight.

FOR ALL: {ALL}

PICTURE: a wide sheet, three views of the same building side by side, same scale, not touching, everything whole with a margin above the highest spire: (1) front at eye level; (2) front from the game camera, 38 degrees down; (3) back from the same camera, 38 degrees down. Plain pure white background, no ground, no people, no shadow, flat even light, no text, no labels, no logo.
'''
def level_game(l):
    return f'''SUBJECT: the WHITE TOWER of the High Elves at level {l} in our strategy game.

REFERENCES
Image 1 is the DESIGN of the building at level {l}, three views: the building in the picture looks exactly like it, seen as in its second view.
Image 2 is a picture of our game with the same keep at level 1: take from it exactly the camera (38 degrees down), the ground, the light, the soldiers and the size and place of the foot of the building. The camera stands only a little further away, so that the higher building is whole, with a wide strip of empty grass above its highest spire.

PICTURE: wide 16:9. The keep of image 1 stands whole in the middle, {LEVELS[l][1]} m high, the five soldiers before it as in image 2, a man of 1.85 m less high than its door. Overcast daylight, bright and even, soft shadows. Photographed realism. No other building, no interface, no text, no logo.
'''
# ---- the walls: pieces, sizes and rules of common/walls, look of the High Elves
WALL=['square blocks at both ends, at the corner and at both sides of the gate, higher than the wall, each with merlons all round, a flat stone floor on top and ONE small door of dark planks with golden straps at its foot, through which archers go in and up',
 'between the blocks straight wall sections with a BROAD flat walkway of stone flags on top, wide enough for a man to walk and stand, between two rows of merlons: thick square merlons on both long sides',
 'stone steps on the walkway up to every block, so that a man can walk along the whole wall and over it',
 'the merlons of old soft gold on pale stone, as the crown of the White Tower, with a row of small golden balls under the edge of the blocks only',
 'on each section two shallow pointed niches, in each a small golden crescent, points up',
 'a broad band of worn BLUE enamel in thin golden edges near the foot along the whole wall and the blocks: the colour of the team',
 'the gate as wide as two sections: a flat stone lintel with merlons and one large golden crescent in its middle, two leaves of dark planks with golden straps',
 'on the two blocks beside the gate one round golden bowl with a small real fire each']
WREF='''Image 1 is the WALL OF ANOTHER PEOPLE of our game, in the same view. It gives the LAYOUT AND THE PIECES, which must stay exactly: number, place, width, height and shape of blocks, sections, walkway, steps, doors and gate, the arm that goes back at the right, the camera.
Image 2 is the White Tower of the High Elves: it gives the LOOK: pale sand-white limestone, old gold merlons, blue, dark planks with golden straps.'''
wall_parts='PARTS, all of them:\n'+'\n'.join('- '+p for p in WALL)
walls={
'sheet':f'''SUBJECT: the STONE WALL AND GATE OF THE HIGH ELVES, for a dark, realistic, grown-up fantasy real-time strategy game. Archers climb this wall and fight from its top.

REFERENCES
{WREF}

{FAM}
{wall_parts}
No anvils, no iron, no grey stone, no round towers, no roofs.
Size: a block is 4 x 4 m and 5 m high, the walkway lies 3.2 m above the ground; a door is 2 m high.

FOR ALL: {ALL}

PICTURE: wide 16:9, one line of wall as in image 1, whole with a margin, gate SHUT. Plain pure white background, no ground, no people, no shadow, flat even light, no text, no logo.
''',
'in-game':f'''SUBJECT: the stone wall and gate of the High Elves in our strategy game, with archers on top.

REFERENCES
Image 1 is the DESIGN of the wall: every stone, merlon, crescent, band and door exactly like it.
Image 2 is a picture of our game with the wall of another people: take from it exactly the camera (38 degrees down), the place and size of the wall, the open gate with the trodden way through it, the scale of the men. Its grey wall and its dwarves do NOT appear.
Image 3 is the DESIGN of the soldiers, the Longbow of the High Elves, three views of the same man.

PICTURE: wide 16:9. The wall of image 1 with its gate OPEN, both leaves swung inwards. THREE Longbows of image 3 stand ON the walkway between the merlons, feet on the flags, bows drawn towards the viewer's right: one on the left part, one on the right part, one on the arm that goes back. One Longbow walks up the steps to a block. One goes into the small door at the foot of the left block, two walk through the gate. A man is 1.85 m. Grass and trodden earth, overcast daylight, bright and even, soft shadows. Photographed realism. No interface, no text, no logo.
''',
'slots':f'''SUBJECT: a selected wall of the High Elves in our strategy game: its places for archers are marked.

REFERENCES
Image 1 is the DESIGN of the wall: every stone, merlon, crescent and band exactly like it.
Image 2 is a picture of our game with the wall of another people, selected: take from it EXACTLY the camera, the ground, the layout of the wall (a long straight part without gate, a block at each end, the arm that goes back) and the marks: flat coloured fields on the walkway, green, red, red with a man, in the same number and order. Its grey wall and its dwarves do NOT appear.
Image 3 is the DESIGN of the soldiers, the Longbow of the High Elves.

PICTURE: wide 16:9. The scene of image 2 with the wall of image 1. On every RED field stands one Longbow with his bow, on the walkway between the merlons; the GREEN fields are empty. Two Longbows stand on the ground before the left door. Bright overcast daylight. Photographed realism. No interface but the fields and the thin white outline, no text, no logo.
''',
'stage-1':f'''SUBJECT: the building site of the stone wall and gate of the High Elves, STAGE 1 OF 3, the foundation.

REFERENCE
Image 1 is the FINISHED wall: same line, same places, same camera, same pale stones; only less of it stands.

THIS STAGE: the complete footing of blocks, sections and gate in pale stone, on it the first courses, knee to waist high; the blocks are open square rings. Where the gate comes the way is open between two low jambs. LOW trestles with planks before two of the sections. Cut stones in two neat square stacks and one straight pile of squared timber in front. No crane, no merlons, no gold, no blue, no doors.
{EDGE}
{ALL}

PICTURE: wide 16:9, the line whole with a margin. Plain pure white background, no ground, no people, no shadow, flat even light, no text, no logo.
''',
'stage-2':f'''SUBJECT: the building site of the stone wall and gate of the High Elves, STAGE 2 OF 3, half built.

REFERENCE
Image 1 is the FINISHED wall: same line, same places, same camera, same pale stones; only less of it stands.

THIS STAGE: blocks and sections stand to three quarters of their height; the walkway is laid on the left part only; the small doors are openings with a timber support; the gate has its two jambs and a timber centring where the lintel comes, no leaves; plank walkways on few thick poles along the front of the wall, two straight ladders. A row of four golden merlons lies on a trestle in front beside one stack of cut stones. No crane, no merlons in place, no crescents, no fire, no blue.
{EDGE}
{ALL}

PICTURE: wide 16:9, the line whole with a margin. Plain pure white background, no ground, no people, no shadow, flat even light, no text, no logo.
''',
'pieces':f'''SUBJECT: straight elevations of the PIECES of the stone wall of the High Elves for a 3D game model.

REFERENCE
Image 1 is the DESIGN of the wall: every stone, merlon, crescent, band, door and gate exactly like it.

SIX FIGURES, each alone, not touching, two rows of three, all in one scale:
upper row: (1) the gate between its two blocks, strict FRONT, shut, with the two golden fire bowls; (2) one corner block, strict front, with its small door; (3) one straight wall section of 4 m, strict front, two niches with crescents;
lower row: (4) the gate between its two blocks, strict BACK; (5) the section CUT ACROSS and seen from its end: two merlons, between them the broad flat walkway, the body under it; (6) a block seen from the side with the stone steps that go down from it to the walkway of a section.
Orthographic elevations like an architect's drawing: camera level, no perspective, not from above.
{ALL}

PICTURE: wide 16:9, everything whole with a margin and clear white space between. Plain pure white background, no ground, no people, no shadow, flat even light, no text, no labels.
'''}
def write(p,t):
    os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'w').write(t)
if __name__=='__main__':
    for u in NAMES:
        n=B[u][1]; seen=SEEN.get(n,ENTRY)
        for s in (1,2):
            write(f'{H}/{u}/stage-{s}-prompt.txt',site(u,s)); write(f'{H}/{u}/stage-{s}-in-game-prompt.txt',site_game(u,s))
            write(f'{H}/{u}/stage-{s}-sides-prompt.txt',straight(n,f'the building site, stage {s} of 3,',ENTRY,'NO CRANE in any of the four figures. LEAVE OUT the crane, the stacks of stone, the timber pile and everything that lies on the ground: only the building itself and the scaffold that touches it.'+(' All four are seen LEVEL FROM THE GROUND: this field is flat and low, so in every figure only the outside of the low wall, the posts and what stands above the wall are seen, NEVER the earth of the field; front and back are low and wide.' if u=='shooting-range' else '')))
    for l in LEVELS:
        p=f'{H}/white-tower/level-{l}'; write(p+'-prompt.txt',level(l)); write(p+'-in-game-prompt.txt',level_game(l))
        t=' The small turret of the front left stands nearer to the {} edge, that of the back right nearer to the {} edge.' if l>3 else '{}{}'
        write(p+'-sides-prompt.txt',straight('WHITE TOWER',f'level {l}',[SEEN['WHITE TOWER'][0]+t.format(*(('left','right') if l>3 else ('',''))),SEEN['WHITE TOWER'][1]+t.format(*(('right','left') if l>3 else ('','')))],'Every storey, crown and roof line at the same height in all four. The round stone steps before the door are seen in profile in BOTH side views: they stick out on the ground beyond the wall and the golden sphere.','at LEVEL 1, lower: its whole body stays the same'))
    for k,t in walls.items(): write(f'{H}/walls/{k}-prompt.txt',t)
    if sys.argv[1:2]==['jobs']:
        M=sys.argv[2].rstrip('/'); R=M+'/refs'; second=sys.argv[3]=='second'
        def job(tag,prompt,refs): print(f'{tag}|{H}/{prompt}-prompt.txt|{M}/{tag}.jpg|'+' '.join(refs))
        if not second:
            job('walls-sheet','walls/sheet',[R+'/wall-sheet.jpg',R+'/white-tower-sheet.jpg'])
            job('white-tower-level-2','white-tower/level-2',[R+'/white-tower-sheet.jpg',R+'/BKE1.jpg'])
            for u in NAMES:
                for s in (1,2): job(f'{u}-stage-{s}',f'{u}/stage-{s}',[f'{R}/{u}-sheet.jpg'])
        else:
            for k,r in (('in-game',['wall-in-game','longbow-sheet']),('slots',['wall-slots','longbow-sheet']),('stage-1',[]),('stage-2',[]),('pieces',[])): job('walls-'+k,'walls/'+k,[R+'/walls-sheet.jpg']+[f'{R}/{x}.jpg' for x in r])
            for l in LEVELS:
                if l<5: job(f'white-tower-level-{l+1}',f'white-tower/level-{l+1}',[f'{R}/white-tower-level-{l}.jpg',f'{R}/BKE{l}.jpg'])
            for l in LEVELS:
                job(f'white-tower-level-{l}-sides',f'white-tower/level-{l}-sides',[f'{R}/white-tower-level-{l}.jpg',f'{R}/white-tower-sides.jpg']); job(f'white-tower-level-{l}-in-game',f'white-tower/level-{l}-in-game',[f'{R}/white-tower-level-{l}.jpg',f'{R}/white-tower-in-game.jpg'])
            for u in NAMES:
                for s in (1,2): job(f'{u}-stage-{s}-sides',f'{u}/stage-{s}-sides',[f'{R}/{u}-stage-{s}.jpg',f'{R}/{u}-sides.jpg']); job(f'{u}-stage-{s}-in-game',f'{u}/stage-{s}-in-game',[f'{R}/{u}-stage-{s}.jpg',f'{R}/{u}-in-game.jpg',f'{R}/wisp-sheet.jpg'])
    else: print('written')
