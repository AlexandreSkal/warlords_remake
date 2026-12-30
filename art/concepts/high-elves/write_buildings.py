#!/usr/bin/env python3
"""Parts and prompts of the High Elf buildings (T632): <building>/{wbc2-details.md,sheet-prompt.txt,in-game-prompt.txt,sides-prompt.txt}."""
import os
H=os.path.dirname(os.path.abspath(__file__))
FAM='''THE FAMILY, the same for every building of this people: pale sand-white hewn limestone in small irregular courses, worn and rain-streaked; old soft gold bands, spheres and twisted spires with dark corners; roofs of warm orange-brown wooden shingles in eight flat slopes; doors of dark brown planks with golden straps. Old and cared for. Team colour one worn medium blue (#2F5FA8), only where the parts below say so; nothing else is blue.
'''
ALL='Realistic materials like a photograph of a real old building used for centuries: rain streaks, dust, chips, mud at the foot. Wear follows use and weather, no crackle pattern over everything. No cartoon, no toy, no filigree, no letters, no glow, no magic light.'
def sheet(n,what,size,parts):
    return f'''SUBJECT: the {n} OF THE HIGH ELVES, {what}, for a dark, realistic, grown-up fantasy real-time strategy game.

REFERENCES
Image 1 is the ORIGINAL building of a strategy game of 2002, enlarged. This is the DESIGN TO FOLLOW: whoever knows the old game must recognise it at once: same parts, same number, same places, same proportions. Its bright green or bright blue is the team colour: worn BLUE here. Its grey shadow is not a part.
Image 2 is a finished sheet of another people of our game: take ONLY its photographed realism, white background and the layout and cameras of the three views. Never copy its building.

{FAM}
PARTS, all of them, the same in every view:
'''+'\n'.join('- '+p for p in parts)+f'''
Size: about {size}; a door is 2.5 m high.

FOR ALL: {ALL}

PICTURE: a wide sheet, three views of the same building side by side, same scale, not touching, everything whole with a margin: (1) front at eye level; (2) front from the game camera, 38 degrees down; (3) back from the same camera, 38 degrees down. Plain pure white background, no ground, no people, no shadow, flat even light, no text, no labels, no logo.
'''
def game(n,size):
    return f'''SUBJECT: the {n} of the High Elves in our strategy game.

REFERENCES
Image 1 is the DESIGN of the building, three views: the building in the picture looks exactly like it, seen as in its second view.
Image 2 is a picture of our game with a building of another people: take from it exactly the camera (38 degrees down), the grass and earth, the light and the scale of people to building. Its building and its people do NOT appear here.
Image 3 is the DESIGN of the soldiers, the Longbow of the High Elves, three views of the same man.

PICTURE: wide 16:9. The {n} stands whole in the middle, {size}, with wide open ground of trodden earth and short grass round it. Five Longbows of image 3 stand and walk before it at the right scale: a man of 1.85 m is less high than a door. Overcast daylight, soft shadows. Photographed realism. No other building, no interface, no health bars, no text, no logo.
'''
# What each side drawing must show: the first White Tower lost its steps and swapped its window and shield.
SEEN={
'WHITE TOWER':('the round steps, one sloping wall with its golden sphere and the edge of the blue arch stand out at the LEFT edge; the golden sphere in the wall is seen near the left; NO window','the round steps, the other sloping wall with its golden sphere and the edge of the blue arch stand out at the RIGHT edge; the dark window is seen near the right; NO golden sphere in the wall'),
'TREE OF GOLD':('the plank stair and the edge of the door frame stand out from the trunk at the LEFT; no door seen from the front','the plank stair and the edge of the door frame stand out from the trunk at the RIGHT; no door seen from the front'),
'HEALER':('the two steps stand out at the LEFT between the feet of the sloping piers','the two steps stand out at the RIGHT between the feet of the sloping piers'),
'SHOOTING RANGE':('the whole LONG side wall with its blue signs: the open end at the LEFT, the round end with the golden hoops and the targets at the RIGHT','the whole LONG side wall with its blue signs: the open end at the RIGHT, the round end with the golden hoops and the targets at the LEFT; the table stands behind this wall near the open end','seen level from the ground, as low and wide as the back: the open end with its two golden spheres on the wall ends, the table behind the left one, far behind them the three targets under the golden hoops; the field is only a thin line, its white lines are NOT seen'),
'MERCHANT':('ONE lower side tower stands in front of the tall middle tower and hides its foot; the blue arch and the step stand out a little at the LEFT','the other lower side tower stands in front of the tall middle tower and hides its foot; the blue arch and the step stand out a little at the RIGHT'),
'TOWER OF THE MOON':('the golden arch of the door stands out a little at the LEFT edge of the foot','the golden arch of the door stands out a little at the RIGHT edge of the foot'),
'DRAGON SHRINE':('the golden crescent on top is seen on its EDGE, thin; the golden signs are on the face that points LEFT and are not seen','the golden crescent on top is seen on its EDGE, thin; the golden signs are on the face that points RIGHT and are not seen'),
'DRAGONSTONE':('the golden crescent on top is seen on its EDGE, thin; the wall is open at the LEFT, where one block with a golden sphere ends it, and closed at the RIGHT','the golden crescent on top is seen on its EDGE, thin; the wall is open at the RIGHT, where one block with a golden sphere ends it, and closed at the LEFT'),
'TOWER':('the golden frame of the door stands out a little at the LEFT edge of the foot','the golden frame of the door stands out a little at the RIGHT edge of the foot'),
}
def sides(n,parts):
    return f'''SUBJECT: four straight elevations of the {n} of the High Elves for a 3D game model: the SAME building four times.

REFERENCE
Image 1 is the DESIGN, three views of it: draw exactly this building, every part, number, place, proportion, material and colour. Its third view shows the back.

PARTS, the same in every elevation:
'''+'\n'.join('- '+p for p in parts)+f'''

FOUR FIGURES in one row, from left to right, on one ground line, exactly the same scale and height, every edge, band and roof line at the same height in all four:
(1) strict FRONT{': '+SEEN[n][2] if len(SEEN[n])>2 else ''};
(2) the side seen when standing at the building's OWN LEFT, that is with its front pointing to the LEFT edge of the picture: {SEEN[n][0]};
(3) strict BACK;
(4) the side at its OWN RIGHT, its front pointing to the RIGHT edge of the picture: {SEEN[n][1]}.
Orthographic elevations like an architect's drawing, camera level at half the height of the building: no perspective, not from above, no top surfaces seen. What stands on the left in the front stands on the right in the back. Everything that stands out in front (steps, arch, stair, wall ends) is still seen from the side, in profile.

PICTURE: a wide sheet, everything whole with a margin, clear white space between the figures. Plain pure white background, no ground, no loose things, no people, no shadow, flat even light. Photographed realism with worn materials, calm surfaces, no cracks pattern. No text, no labels, no lines.
'''
B={}
B['white-tower']=('BKE0','WHITE TOWER','the main keep of the race','10 x 8 m on the ground, 14 m high',[
 'one thick round tower of pale stone that grows narrower upwards','a wider flat top with a battlement of old golden merlons all round and a row of small golden balls under it, a wooden trap door in the stone floor of the roof','ONE tall pointed arch of worn BLUE painted stone round a double door of dark planks with golden straps, in front','a round stone step of two levels before the door','two low sloping stone walls at both sides of the steps, each with a golden sphere at its end','one golden sphere in the wall above the door, one narrow dark window at the left','four curved stone buttresses like shark fins round the foot at the sides and the back'],)
B['tree-of-gold']=('BATG','TREE OF GOLD','the barracks: a huge ancient living tree where infantry and cavalry are trained','14 x 10 m on the ground, 15 m high',[
 'one huge old tree with a very thick, short, twisted pale grey-brown trunk','a broad round dense crown of large pointed golden-yellow leaves, real autumn leaves, not metal','ten long thick pale roots that spread on the ground in all directions like the arms of a star','in the trunk in front a small oval door of red-brown wood in an old golden frame, 2 m above the ground','a narrow wooden stair with a few steps from the door down over the roots','five upright rounded standing stones of brown stone, as high as a man, in a wide ring round the tree, each with a broad ragged band of worn BLUE paint'])
B['healer']=('BPHE','HEALER','a house of healing with two basins of water, one above the other','8 x 8 m on the ground, 7 m high',[
 'a low round platform of pale stone with two steps in front and an old golden ring set in its floor','in the middle of the platform a large round basin of clear green-blue water in a broad golden rim','above it, held high, a second smaller round basin of water in a rim of stone and gold','in the middle of the upper basin a golden snake twisted round a short pole','four great sloping stone legs like the arms of an X that stand far out on the ground at the corners and lean in to carry the upper basin, their flat faces of olive-green slate in stone edges','two golden spheres on the platform at the left and the right','a broad band of worn BLUE enamel round the outside of the upper basin: the colour of the team'])
B['shooting-range']=('BASR','SHOOTING RANGE','a long open field for archers, where also the scorpions are built','14 x 9 m on the ground, wall 1 m high, hoops 5 m high',[
 'a long flat field of trodden pale earth with one round end and one open straight end, six straight white lines across it','a low thick wall of pale stone round both long sides and the round end','signs of worn BLUE paint on the outside and top of the walls: simple crescents and leaf curves, no letters','five golden spheres on the wall: two at the round end, two at the open end, one in the middle of a side','over the round end a cage of five thin tall golden hoops that cross each other','at the round end three red and white round archery targets on a wooden rail','two wooden posts with straw dummies in grey cloth before the targets','one small wooden table with a bow at the open end, beside the wall'])
B['merchant']=('BPME','MERCHANT','the trading house','12 x 8 m on the ground, 14 m high',[
 'in the middle a slim round tower of pale stone with a tall eight-sided pointed roof of orange-brown shingles, wide at the eaves, with small golden drops under the edge and a golden twisted spire on top','at the left and at the right one lower thick round tower with a flat top, golden merlons and a wooden trap door','each side tower has two golden bands with a row of narrow dark windows between them','short straight stone walls with small sloping shingle roofs join the side towers to the middle','in front, at the foot of the middle tower, ONE tall pointed arch of worn BLUE painted stone round a double door of dark planks with golden straps','a small round stone step before the door'])
B['dragon-shrine']=('BPDS','DRAGON SHRINE','a holy basin where knights and guards swear to hunt dragons','10 x 10 m on the ground, 9 m high',[
 'a round basin of dark green-blue water inside a thick low wall of large pale stone blocks','four tall stone posts in the wall, at the corners, each with a golden sphere on top and a golden leaf sign on its face','in the middle of the water a tall pale stone, narrower towards the top, with four simple golden signs of leaves and crescents one above the other, no letters','round the top of the stone golden claws that hold it, with a ring of small pale blue-white stones','on the very top a large golden crescent, points up, held by a golden dragon claw','a broad band of worn BLUE enamel round the outside of the basin wall: the colour of the team'])
B['tower-of-the-moon']=('BPMT','TOWER OF THE MOON','a temple tower','8 x 8 m on the ground, 18 m high',[
 'one tall tower whose body is a bundle of eight round shafts of pale stone, wider and sloping at the foot','three thin wavy golden bands round the whole body','at two thirds of the height a wide terrace whose edge follows the shafts like a flower, its parapet of worn BLUE painted stone all round: the colour of the team','above the terrace a narrower round storey with tall pointed dark windows and a golden band','a very tall eight-sided steep roof of orange-brown shingles with small pointed gables at its foot, a golden twisted spire on top','narrow pointed dark windows in the shafts','in front a pointed arch of old gold round a double door of dark planks with golden straps'])
B['dragonstone']=('BPDI','DRAGONSTONE','an altar where wyverns are called and magic is studied','14 x 12 m on the ground, 8 m high',[
 'an altar of three six-sided steps of pale stone, one on the other, the upper edges golden','the side faces of the middle step are worn BLUE enamel: the colour of the team','on the upper step six small golden round signs','in the middle a short thick round stone block held by six long golden claws like a hand','above it a ring of small pale blue-white stones, and a golden dragon claw that holds a very large golden crescent, points up, with a few plain engraved curves','round the altar a low thick wall of large pale stone blocks in the shape of a horseshoe, open in front, a golden ragged line along its upper edge','at each of the two ends of the wall a golden sphere'])
B['high-elf-tower']=('BWTM','TOWER','the defence tower of the race, from which magic is shot','6 x 6 m on the ground, 15 m high',[
 'one slim straight round tower of pale stone','a golden band near the foot; below the roof two golden bands with a row of narrow dark windows between them','the lower of the two upper bands is a broad ring of worn BLUE enamel: the colour of the team','a wide eight-sided pointed roof of orange-brown shingles that stands out far over the wall','thin golden half rings round the eaves like open handles, eight of them','a golden twisted spire on top','in front a small pointed door of dark planks in a golden frame at the ground'])
if __name__=='__main__':
    for u,(code,n,what,size,parts) in B.items():
        p=f'{H}/{u}'; os.makedirs(p,exist_ok=True)
        for f,t in (('sheet',sheet(n,what,size,parts)),('in-game',game(n,size)),('sides',sides(n,parts))): open(f'{p}/{f}-prompt.txt','w').write(t)
        open(p+'/wbc2-details.md','w').write(f'# {u}: parts of the WBC2 original ({code})\n\nFrom `{code}.RLE` or its icon. One view only: the back is ours. Where the original shows no team colour, the blue band is ours too.\nSize {size}, from the footprint of WBC2 with cells of 2 m; the height is a proposal.\n\n'+'\n'.join('- '+x for x in parts)+'\n')
    print(len(B),'buildings')
