# Prompts of the view sheets of the other units (T630)
import os
D=os.path.dirname(os.path.abspath(__file__))+'/'
END='''PICTURE: a wide sheet. Orthographic look, camera at chest height, not from above, no perspective. The figures do not touch each other, clear white space between them; everything is whole inside the picture. Plain pure white background, no floor, no shadow, no text, no labels, no lines, soft neutral even light. Photographed realism with worn materials; calm surfaces, no network of cracks.
'''
def man(unit,who,parts,out,left,back,right):
    return f'''SUBJECT: turnaround sheet of {who} for a 3D game model: the SAME man four times, in T-POSE, standing, empty hands. One adult man.

REFERENCES
Image 1 is the APPROVED DESIGN, three views of him: draw exactly this man, his face, hair, body, paint, clothes, materials and colours.
Image 2 gives ONLY layout, pose and camera of the four figures: same places, same size, same order. Never copy its person, build, hair, paint or clothes.

THE MAN, the same in all four figures ("left" and "right" are his own):
{parts}
LEAVE OUT: {out}.

FOUR FIGURES in one row, from left to right, on one ground line, same height; top of the head, shoulders, belt, hem and soles at exactly the same heights, arms of the same length:
(1) strict FRONT, looking at the camera, arms straight out horizontally at shoulder height.
(2) exact profile from HIS LEFT side: he faces the LEFT edge of the picture. His near arm is raised to shoulder height and points straight AT THE CAMERA, so that it is seen end-on: the open hand, foreshortened, lies in front of the shoulder and hides it in part. The arm does NOT hang down. The far arm is hidden behind the body. The legs are exactly one behind the other: only ONE leg and one foot are seen. {left}
(3) exactly from BEHIND, arms straight out, no face. {back}
(4) exact profile from HIS RIGHT side: he faces the RIGHT edge of the picture, the near arm raised and pointing straight AT THE CAMERA as in (2), only ONE leg and one foot seen. {right}
Hands open and flat, palms DOWN, four fingers straight and together, thumb apart pointing forward, five fingers on each hand. Legs straight, feet shoulder width apart, a clear white gap between the legs in (1) and (3).

{END}'''
def horse(who,parts,out):
    return f'''SUBJECT: turnaround sheet of {who} for a 3D game model: the SAME horse three times, without a rider, standing still.

REFERENCES
Image 1 is the APPROVED DESIGN: draw exactly this horse, its build, head, coat, mane, tail and hooves, materials and colours. Never draw the man.
Image 2 gives ONLY layout, pose and camera of the three figures: same places, same size, same order. Never copy its horse, colours, armour, mail or leg cloths.

THE HORSE, the same in all three figures:
{parts}
LEAVE OUT: {out}.

THREE FIGURES in one row, from left to right, on one ground line, same height; ears, back, belly and hooves at the same heights:
(1) exact profile from ITS LEFT side, it faces the LEFT edge of the picture;
(2) strict FRONT, the head straight to the camera;
(3) exactly from BEHIND, the tail hanging in the middle.
Neutral stand: neck up, head level, mouth closed, the four legs straight and apart, clear white gaps between them; in (1) all four legs are seen, near and far ones a little apart. The body is symmetrical: left and right side alike.

{END}'''
def spear(who,head,shaft):
    return f'''SUBJECT: ONLY THE SPEAR of {who}, as an object for a 3D game model. No person, no horse, no hand, nothing else.

REFERENCE
Image 1 is the approved design: copy the spear that the man holds upright in his right hand, never the man or the horse.

THE SPEAR: {shaft} {head} Where the hand was, the shaft is plain wood. The proportions of the spear are exactly those of image 1.

PICTURE: two views of the SAME spear, lying exactly horizontal, one above the other, the points to the right, both ends on the same two vertical lines, wide white space between them: (1) above, the broad face of the head flat to the camera; (2) below, the spear turned 90 degrees around its own shaft, the head seen exactly edge-on: a slim lens shape, about a third as thick as it is broad. Orthographic look, no perspective, no tilt. Each spear is 92 percent of the width of the picture and is whole. Plain pure white background, no floor, no shadow, flat even light. Photographed realism with worn materials; calm surfaces, no cracks. No text, no labels, no logo.
'''
P={}
P['thrall-views']=man('thrall','the THRALL, a worker of the Barbarians','''- a broad, very heavy body: thick neck, sloping massive shoulders, big arms, a strong round belly over hard muscle, thick legs; much wider than the man of image 2; bare skin with stone dust and old scars, no paint anywhere
- a tired, hard, clean-shaven face, straight black hair cut roughly to the nape, a dark leather band round the forehead, tied behind
- a wrapped cloth of coarse worn BLUE wool round the hips with a frayed hem, in front to the upper third of the thigh; behind, ONE long flap of the same cloth down to the hollow of the knees; a twisted rope as belt, knotted at his LEFT hip, its two ends hang there
- dark brown strapped leather sandals to the ankle, bare shins''','every tool; nothing in the hands, no cuffs, no fur','The knot and the hanging ends of the rope are on this hip; the long flap hangs behind, seen edge-on.','The long blue flap hangs in the middle to the hollow of the knees; the rope ends hang at the LEFT side of this figure.','No knot and no rope ends on this hip; the long flap hangs behind, seen edge-on.')
P['rider-views']=man('rider','the RIDER of the Barbarians, standing on the ground without his horse','''- strong and lean, thick black hair to the nape, clean-shaven, a broad stroke of BLUE across the eyes, the eyes themselves clearly seen in it
- his own RIGHT half of chest, belly, back and shoulder, down to the middle of the right upper arm, is painted flat worn BLUE with one hard vertical edge in the middle of the body; the left half is bare skin
- one broad gold band on the LEFT upper arm only; dark leather cuffs on BOTH wrists; no necklace
- a short loincloth of brown hide like a kilt, all around the hips to the upper third of the thighs, plain leather belt; bare thighs and knees
- a cuff of white fur under each knee, below it brown hide wraps bound crosswise down to simple closed hide boots''','the horse, the saddle, the reins and the spear','This is the UNPAINTED side: bare skin below the face; the gold band is on this near upper arm.','The blue covers the RIGHT half of the back, at the RIGHT side of this figure, with a hard edge along the spine; the gold band is on the arm at the LEFT side of this figure.','This is the PAINTED side: blue on chest, ribs, back, shoulder and the upper half of the near upper arm; no gold band.')
P['titan-views']=man('titan','the TITAN of the Barbarians, standing on the ground without his horse','''- an enormous bare muscular torso, wider and heavier than the man of image 2, old scars, skin burnt by the sun
- a closed helmet of heavy old golden bronze, dented, with narrow eye openings, nose guard and cheek plates that hide the face, and a high curved crest of stiff horse hair, dull wine-brown with pale tips, from the brow to the nape
- ONE broad stroke of worn BLUE paint slanting across the chest, from his RIGHT shoulder down to his left lower ribs as in image 1; on the back one broad stroke as in the third view of image 1
- a broad embossed gold band on BOTH upper arms, dark leather cuffs on both wrists
- a dark red-brown hide loincloth like a kilt, all around the hips to the middle of the thighs, with a rolled leather belt; brown hide wraps bound crosswise on the shins, open leather sandals''','the horse, the wings and the spear','The gold band is on the near upper arm; the crest is seen from the side in its full curve.','The crest runs down the middle of the back of the helmet.','The gold band is on the near upper arm.')
P['rider-horse']=horse("the RIDER'S HORSE of the Barbarians",'''- a sturdy white-grey stallion with a strong neck, pale sandy brown rough mane and tail, long sandy brown hair round all four hooves
- a simple brown leather bridle; the reins are short and lie on the neck, close to it, joined on the withers
- a plain thick saddle of brown hide and fur, tied with one girth
- one long saddle cloth of worn BLUE wool under the saddle, hanging down alike on both sides to a little below the belly, frayed hem, no pattern''','the man, the spear, any stirrup or metal armour')
P['titan-horse']=horse("the TITAN'S HORSE of the Barbarians, WITHOUT its wings",'''- a huge powerful cream-white stallion with a warm golden tint, darker legs from the knees down, dark hooves
- a short stiff cream mane with dark brown streaks, a long cream tail with ONE band of worn BLUE paint round its middle
- plain smooth shoulders and back: no wings, no feathers, no stumps, no holes''','the man, the wings, the spear, saddle, bridle, reins and every other gear')
P['dog-views']='''SUBJECT: turnaround sheet of the WAR DOG of the Barbarians for a 3D game model: the SAME beast three times, standing still.

REFERENCE
Image 1 is the APPROVED DESIGN, three views of it: draw exactly this beast, its build, head, fur, spots, plates, tail and colours.

THE BEAST, the same in all three figures: the build of a huge spotted hyena crossed with a wolf: high heavy shoulders, thick neck, back sloping down to lower hindquarters, long strong legs with big paws and dark claws; short coarse red-brown fur with many dark brown spots, darker feet; long wolfish muzzle, lips drawn back over white fangs, the jaws a little open; small round upright ears; red-amber eyes; a row of exactly SEVEN thick, short, overlapping horny plates standing in ONE line along the middle of the spine from the back of the head to the middle of the back, painted worn BLUE; a thick bushy brown tail that hangs down behind, free of the legs.

THREE FIGURES in one row, from left to right, on one ground line, same scale; shoulders, back, belly and paws at the same heights:
(1) exact profile from ITS LEFT side, it faces the LEFT edge of the picture, neck and head straight forward in line with the body;
(2) strict FRONT, the head straight to the camera, the plates seen one behind the other above the head;
(3) exactly from BEHIND, the tail hanging in the middle, the plates in one line above.
Neutral stand: the four legs straight and apart, clear white gaps between them; in (1) all four legs are seen, near and far ones a little apart. The body is symmetrical.
The side view fills about half of the width of the picture.

'''+END
P['titan-wing']='''SUBJECT: ONLY ONE WING of the winged horse of the TITAN, as an object for a 3D game model. No horse, no man, nothing else.

REFERENCES
Image 1 is the APPROVED DESIGN: take the feathers, colours and paint of its wings exactly.
Image 2 shows ONLY how a wide open wing of such a horse is shaped, seen from the front. Never copy its horse or its colours.

THE WING: the LEFT wing of the horse, wide open and stretched out flat, broad and powerful, about 2.3 times as long as it is wide; a strong feathered arm along the upper edge, rows of short cream-white covert feathers below it, then long separate flight feathers, cream-white, towards the tips pale brown and dark; two broad bands of worn BLUE paint across the long feathers, side by side with a cream gap between them, as in image 1. At the root a short round feathered joint, whole and closed, no flesh, no blood, no bone.

PICTURE: two views of the SAME wing, one above the other, same size and same outline, both with the ROOT AT THE LEFT and the tip at the right, the strong arm edge at the top, the long feathers hanging down: (1) above, the OUTER side, flat to the camera; (2) below, the same wing seen from the other side and mirrored so that its root is also at the left: the INNER side, paler, the undersides of the feathers, the two blue bands at the same places but fainter. Clear white space between them; each wing is 80 percent of the width of the picture and is whole.
'''+END.replace('a wide sheet. ','').replace('The figures do not touch each other, clear white space between them; everything','Everything').replace('camera at chest height, not from above, ','')
P['rider-spear']=spear('the RIDER of the Barbarians','A large leaf-shaped head of knapped pale grey-white STONE with broad chipped facets and a sharp point; stone, never metal. Under it a thick binding of red-brown leather cords.','A long straight shaft of dark brown wood, plain and round, the same thickness from end to end, cut flat at the butt.')
P['titan-spear']=spear('the TITAN of the Barbarians','A big leaf-shaped head of dark pitted IRON with a strong middle ridge, worn bright edges and a sharp point, set on the shaft with a socket. Under it a binding of red-brown leather cords.','A long heavy straight shaft of dark brown wood, plain and round, thick, the same thickness from end to end, cut flat at the butt.')
for n,t in P.items(): open(D+n+'.txt','w').write(f'T630 {n}\n'+t); print(n,len(t))
