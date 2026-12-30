#!/usr/bin/env python3
"""Prompts of the T-poses, views and loose gear of the High Elves (T632): <unit>/{views,mount,gear}-prompt.txt. Image 1 is the finished sheet of the unit."""
import os
from write_prompts import U,H
END='''PICTURE: a wide sheet. Orthographic look, camera at chest height, not from above, no perspective. The figures do not touch each other, clear white space between them; everything is whole inside the picture. Plain pure white background, no floor, no shadow, no text, no labels, no lines, soft neutral even light. Photographed realism with worn materials; calm surfaces, no network of cracks.
'''
def man(u,who,skip,out,extra='',sex='man'):
    parts='\n'.join('- '+p for i,p in enumerate(U[u]['parts']) if i not in skip)
    he,his='him his'.split() if sex=='man' else 'her her'.split()
    return f'''SUBJECT: turnaround sheet of {who} for a 3D game model: the SAME {sex} four times, in T-POSE, standing, empty hands. One adult {sex}.

REFERENCES
Image 1 is the APPROVED DESIGN, three views of {he}: draw exactly this {sex}, {his} face, hair, body, clothes, armour, materials and colours.
Image 2 gives ONLY layout, pose and camera of the four figures: same places, same size, same order. Never copy its person, build, hair, paint or clothes.

THE {sex.upper()}, the same in all four figures:
{parts}{extra}
LEAVE OUT: {out}.

FOUR FIGURES in one row, from left to right, on one ground line, same height; top of the head, shoulders, belt, hem and soles at exactly the same heights, arms of the same length:
(1) strict FRONT, looking at the camera, arms straight out horizontally at shoulder height.
(2) exact profile from the LEFT side of the body, facing the LEFT edge of the picture. The near arm is raised to shoulder height and points straight AT THE CAMERA, seen end-on: the open hand, foreshortened, lies in front of the shoulder and hides it in part. The arm does NOT hang down. The far arm is hidden behind the body. The legs are exactly one behind the other: only ONE leg and one foot are seen.
(3) exactly from BEHIND, arms straight out, no face.
(4) exact profile from the RIGHT side of the body, facing the RIGHT edge of the picture, the near arm raised and pointing straight AT THE CAMERA as in (2), only ONE leg and one foot seen.
Hands open and flat, palms DOWN, four fingers straight and together, thumb apart pointing forward, five fingers on each hand. Legs straight, feet shoulder width apart, a clear white gap between the legs in (1) and (3). Shoulder armour lies on the raised arms without going through them.

{END}'''
def beast(who,parts,out,views,stand,guide=True):
    g='Image 2 gives ONLY layout, pose and camera of the three figures: same places, same size, same order. Never copy its animal, colours, armour, mail or leg cloths.\n' if guide else ''
    return f'''SUBJECT: turnaround sheet of {who} for a 3D game model: the SAME one {views[0]} times.

REFERENCES
Image 1 is the APPROVED DESIGN, three views of it: draw exactly this one, its build, parts, materials and colours.
{g}
PARTS, the same in every figure:
{chr(10).join('- '+p for p in parts)}
LEAVE OUT: {out}.

FIGURES, on one ground line, same scale, every part at the same height in all of them:
{views[1]}
{stand}

{END}'''
THREE=('three','(1) exact profile from ITS LEFT side, it faces the LEFT edge of the picture; (2) strict FRONT, the head straight to the camera; (3) exactly from BEHIND. In one row, from left to right.')
HORSE='Neutral stand: neck up, head level, mouth closed, the four legs straight and apart, clear white gaps between them; in (1) all four legs are seen, near and far ones a little apart. The body is symmetrical: left and right side alike.'
def gear(who,items):
    n=len(items)
    return f'''SUBJECT: ONLY THE LOOSE GEAR of {who}, as objects for a 3D game model. No person, no animal, no hand, nothing else.

REFERENCE
Image 1 is the APPROVED DESIGN: copy each piece exactly as it is there, never the person.

PIECES, {n} of them:
{chr(10).join(f'{i+1}. {t}' for i,t in enumerate(items))}
Where a hand was, the grip is whole and empty.

PICTURE: a wide sheet, the {n} pieces in clearly separate columns from left to right, in this order, each standing upright, and for each piece its views side by side, the same height, with wide white space between everything. Orthographic look, no perspective, no tilt. Every piece fills 85 percent of the height of the picture and is whole. Plain pure white background, no floor, no shadow, flat even light. Photographed realism with worn materials; calm surfaces, no cracks. No text, no labels, no logo.
'''
P={}
D=lambda u,skip:[p for i,p in enumerate(U[u]['parts']) if i not in skip]
P['longbow','views']=man('longbow','the LONGBOW, the archer of the High Elves',{6,10},'the bow, the quiver, the arrows; the strap over the breast stays')
P['longbow','gear']=gear('the LONGBOW of the High Elves',['the BOW: slim dark wooden longbow with a leather grip and brown leather bindings at the ends, the string tight. Two views: exact side view (the whole curve and the string), and front view, edge-on, as a thin line.','the QUIVER: long brown leather case with a pale golden crescent, six arrows with white feathers in it. Two views: its flat outer face, and its side.'])
P['moonguard','views']=man('moonguard','the MOONGUARD, the general of the High Elves',{0,8,9},'the bow, the quiver, the arrows and the helmet: the head is bare, in its place smooth pale gold hair combed back to the nape and long pointed ears','\n- a long narrow calm face about forty years old, no beard')
P['moonguard','gear']=gear('the MOONGUARD of the High Elves',['the HELMET: close steel helmet with the golden mask over brow and cheeks and two tall pointed upright golden horns of metal like ears, empty, dark inside; NO ears of a person on it, only a narrow slot at each side where they come through. Three views: strict front, exact left side, back.','the BOW: slim dark steel recurve bow, the string tight. One view: exact side view with the whole curve.','the QUIVER: steel case with grey arrows. One view: its flat outer face.'])
P['mystic','views']=man('mystic','the MYSTIC, the spellcaster of the High Elves',{3,7},'the shoulder strap, the satchel and the bag','\n- the wide sleeves hang down a little from the raised arms; the robe hangs straight and shows the feet')
P['mystic','gear']=gear('the MYSTIC of the High Elves',['the SATCHEL: flat grey leather satchel with its long brown strap with silver studs, the strap hanging closed above it. Two views: front and exact side.','the BAG: small brown leather bag with a flap. Two views: front and exact side.'])
P['iceguard','views']=man('iceguard','the ICEGUARD, the spearman of the High Elves',{8},'the spear')
P['iceguard','gear']=gear('the ICEGUARD of the High Elves',['the SPEAR: very long, thin, reddish brown wooden shaft, a slim leaf-shaped silver steel point, a small steel cap at the lower end. Two views: the broad face of the point to the camera, and edge-on.','the POINT alone, much larger, with the first piece of the shaft. Two views: broad face, and edge-on.'])
P['high-elf-hero','views']=man('high-elf-hero','the HERO of the High Elves, a lady who leads the army',{4,6,7},'the sword, the standard and the cloak','\n- the long hair falls behind the shoulders','woman')
P['high-elf-hero','gear']=gear('the HERO of the High Elves',['the SWORD: long slim straight steel blade with a leaf-shaped guard. Two views: flat, and edge-on.','the STANDARD: tall dark wooden pole with a crossbar, the half-round banner of worn BLUE cloth with one large pale crescent moon hanging straight down from it, a golden crescent with the points up on the top. Three views: strict front, exact side, back.','the CLOAK: long narrow cloak of worn BLUE cloth with thin silver lines, pointed below, hanging as on shoulders, empty. Two views: its back, outer side, and exact side.'])
P['dragon-knight','views']=man('dragon-knight','the DRAGON KNIGHT, standing on the ground without his horse',{0,2,3,4,5,6,7},'the horse, the shield, the sword, its scabbard and the helmet: the head is bare, with smooth pale gold hair to the nape and long pointed ears','\n- close silver steel leg armour and steel boots, a short skirt of fine mail over the hips\n- a long narrow calm face, no beard')
P['dragon-knight','mount']=beast('the HORSE of the DRAGON KNIGHT, in its armour, without a rider',D('dragon-knight',{0,1,2,3}),'the rider, the shield, the sword',THREE,HORSE)
P['dragon-knight','gear']=gear('the DRAGON KNIGHT of the High Elves',['the SHIELD: tall kite shield with a straight top, wide white border, field worn BLUE, no sign. Three views: strict front, exact side, back with a leather strap and a grip.','the HELMET: silver steel with cheek pieces and the thick short crest of worn BLUE horse hair, empty, dark inside; NO ears on it, only a narrow slot at each side where the ears of the wearer come through. Two views: strict front and exact left side.','the SWORD: long slim steel blade with a golden hilt. One view: flat.'])
P['titan-high-elf','views']=man('titan-high-elf','the RIDER of the TITAN of the High Elves, standing on the ground without his dragon',{0,2,3,4,5,6},'the dragon, the reins, the sword and the helmet: the head is bare, with long smooth silver hair and long pointed ears','\n- close silver steel leg armour with golden knees, steel boots\n- a long old noble face, no beard')
P['titan-high-elf','mount']=beast('the DRAGON of the TITAN of the High Elves, without its rider',D('titan-high-elf',{0,1}),'the rider and the reins',('three','above, over the full width: (1) strict FRONT with the wings wide open and stretched out flat to both sides like in a T-pose, both whole; below, side by side: (2) exact profile from ITS LEFT side, facing the LEFT edge of the picture, the wings lifted straight up, one exactly behind the other; (3) exactly from BEHIND, the wings wide open as in (1).'),'Neutral stand on four straight legs with clear gaps, neck stretched forward and a little up, mouth closed, tail straight back. Two wings, four legs. The body is symmetrical.',False)
P['titan-high-elf','gear']=gear('the RIDER of the TITAN of the High Elves',['the HELMET: closed silver steel helmet with two short ears and the long curved plume of worn BLUE feathers, empty. Three views: strict front, exact left side, back.','the SWORD: long steel sword with a golden hilt. Two views: flat, and edge-on.'])
FLY=('four','above, side by side: (1) strict FRONT, the wings wide open and stretched out flat to both sides, both whole; (2) exactly from BEHIND, the wings the same; below, side by side: (3) exact profile from ITS LEFT side, facing the LEFT edge of the picture, the wings stretched out straight toward and away from the camera, so that the near one is seen edge-on; (4) seen straight from ABOVE, the head to the top of the picture, the wings wide open, the whole tail.')
P['wyvern','views']=beast('the WYVERN of the High Elves',D('wyvern',set()),'nothing, but no rider and no saddle',FLY,'Neutral pose: neck forward and a little up, mouth closed, tail straight back, the two legs straight down under the body. Two wings, two legs. The body is symmetrical.',False)
P['phoenix','views']=beast('the PHOENIX of the High Elves',D('phoenix',set()),'flames, glow, smoke',FLY,'Neutral pose of level flight: neck forward, beak closed, tail straight back, the two legs hanging straight down with half open claws. Two wings, two legs. The body is symmetrical.',False)
P['unicorn','views']=beast('the UNICORN of the High Elves',D('unicorn',set()),'saddle, bridle, rider',THREE,HORSE)
for w in ('wisp','ancient-wisp'):
    P[w,'views']=beast('the '+w.upper().replace('-',' ')+' of the High Elves',D(w,set()),'glow, rays, sparks, any stand',('four','in one row, from left to right: (1) strict FRONT; (2) exactly from its LEFT side; (3) exactly from BEHIND; (4) exactly from its RIGHT side.'),'The bands and the crystal stand exactly upright; the bands are at the places that belong to each side.',False)
P['scorpion','views']=beast('the SCORPION, the siege engine of the High Elves',D('scorpion',set()),'people, ground',('four','two rows. Above: (1) strict FRONT, the points of the bolts to the camera; (2) exact profile from ITS LEFT side, the bolts point to the LEFT edge of the picture. Below: (3) exactly from BEHIND; (4) exact profile from ITS RIGHT side, the bolts point to the RIGHT edge of the picture.'),'It stands level on its wheels and feet. In a strict side view only ONE wheel is seen, the far one hidden behind it.',False)
# Shared parts (T645): the horse is the bare one of all civilizations, so what these two add to it is drawn apart.
P['dragon-knight','tack']=gear('the HORSE of the DRAGON KNIGHT, all taken off the horse',['the MASK: smooth pale steel head armour of the horse with two upright steel wings in place of its ears, empty, dark eye holes, the leather bridle and reins on it. Two views: strict front and exact left side.','the MAIL: cover of fine steel mail for neck and breast with ragged lower edge, a leather strap round it and a pale golden leaf-shaped plate in front, hollow, as if on an invisible horse. Two views: strict front and exact left side.','the SADDLE: brown leather saddle with girth and two stirrups. One view: exact left side.','the CLOTH: worn BLUE cloth for the back and croup of the horse with a pale golden edge and pointed lower corners, as if on an invisible horse. Two views: exact left side and back.'])
P['unicorn','gear']=gear('the UNICORN of the High Elves, all taken off the animal',['the HORN: one long straight horn twisted like a rope, ivory with dark brown grooves, a clean round foot. One view: exact side.','the COLLAR: broad collar of worn BLUE cloth for the root of the neck with one round golden bell, closed, hollow, as if on an invisible neck. Two views: strict front with the bell, and exact left side.','the BEARD: small pointed tuft of pale sandy hair. One view: exact side.'])
if __name__=='__main__':
    for (u,k),t in P.items(): open(f'{H}/{u}/{k}-prompt.txt','w').write(t)
    print(len(P),'prompts')
