# Writes the sheet and battle prompts and the lists of parts of the units of the Orcs (T633). Run from the repository.
import os, subprocess
W = subprocess.run(['git', 'rev-parse', '--show-toplevel'], capture_output=True, text=True, check=True).stdout.strip()
base = subprocess.run(['node', 'hub/server/art-cli.js', 'prompt', 'orcs', '--draft'], cwd=W, capture_output=True, text=True, check=True).stdout.strip()
image = [l for l in base.split('\n') if l.startswith('IMAGE')][0]
FIRST = 'Image 3 is a FINISHED sheet of another army of the same game: take ONLY its photographed realism, light, white background, layout and the camera of the three views. Never copy its man, face, clothes, paint or weapon.'
KIN = 'Image 3 is the FINISHED sheet of the common Orc warrior of the same people: take its realism, light, white background, layout, camera of the three views, and the same race: skin, tusks, ears, materials. This one is another being with his own body, clothes and weapon, named below.'
REF = '''REFERENCES
Image 1, small and blurred, is the ORIGINAL of this unit in a strategy game of 2002. Its DESIGN is kept: every part, shape and weapon named below. Only the quality is new: real anatomy, real materials.
Image 2 shows the same original from eight sides in the game; what is bright green or bright blue there is the colour of the team, for us worn blue (#2F5FA8).
'''
ONE = 'three views of the same {} side by side in one row, same scale, evenly spaced over the full width: (1) strict front at eye level; (2) from the front, the camera pitched 38 degrees down, as in a strategy game; (3) from behind, the same camera pitched 38 degrees down.'
SIDE = 'three views of the same {} side by side in one row, same scale, evenly spaced over the full width: (1) three quarters from the front left at eye level, turned to the left of the picture; (2) from the front left, the camera pitched 38 degrees down, as in a strategy game; (3) from behind right, the same camera pitched 38 degrees down.'
JOINTS = 'Look at every joint and strap: hands close truly round what they hold, bands sit on the upper arm or the wrist, never on an elbow; two arms, two hands of five fingers, two ears. '


def sheet(what, parts, views, kin=KIN, people=True):
    return (base if people else image) + f'\n\nSUBJECT: {what}\n\n{REF}{kin}\n\nPARTS, all of them must be there and the same in every view:\n' + '\n'.join('- ' + p for p in parts) + f'''

PICTURE: a wide sheet, {views} The figures fill the height of the picture with a small margin; everything is whole, nothing touches the edge or its neighbour. {JOINTS}Plain pure white background, no ground, no shadow, flat even light. Photographed realism, calm surfaces, few and large shapes that read from far away. No other people, no extra weapons, no text, no labels, no logo, no watermark.
'''


CAP = 'a close cap of thick leather painted worn BLUE that covers skull and nape and hangs down behind to the upper back; the long green ears come out through two slits'
U = {
    'orc': dict(kin=FIRST, views=ONE.format('orc'),
        what='the ORC, the common warrior of the horde, heavy infantry. One adult male in his prime.',
        parts=['the body and face of the PEOPLE above, tall ears, two thick tusks', CAP,
               'a short mantle of the same worn BLUE leather over both shoulders, cut into three or four ragged points that hang over the upper arms, the same behind',
               'a sleeveless coat of dark grey pitted iron mail, tight over chest and hard belly, down to the upper third of the thigh, with a ragged lower edge; large plain rings',
               'one broad brown leather strap from his right shoulder to the left hip, and a broad brown leather belt with a big square dull iron buckle',
               'bare thick green arms and bare legs, one strip of dirty cloth round the right wrist',
               'low heavy shoes of brown leather with a rolled edge, to the ankle',
               'weapon in the RIGHT hand: a one-handed curved broad sword, a heavy scimitar that grows WIDER toward the end and is cut off in a hooked point, as long as his arm, pitted grey steel with nicks on the edge, a round iron disc as guard, a short wooden grip; it points down beside his leg, clear of the body. The LEFT hand is an empty fist, no shield'],
        battle='Six Orcs charge from the left toward the right against six skeleton warriors as in image 2: broad curved swords raised or in the middle of a blow, one Orc is seen from behind with his blue cap and mantle. At the left two spear throwers of image 2 run after them, for size: the Orc is a little taller and much broader than they are.'),
    'goblin': dict(views=ONE.format('goblin'),
        what='the GOBLIN, the small quick cousin of the Orc, light infantry. One young male, only 1.35 m high, reaching to the chest of an Orc. For this unit the body is lean: thin, wiry, bent, no belly.',
        parts=['a bent, hunched, wiry small body: narrow shoulders, long thin sinewy arms that reach to the knees, thin strong legs with bent knees, large hands and feet; about 5.5 heads tall, a large head',
               'a cunning narrow face: long jaw with a row of crooked fangs from below, short flat nose, amber-red eyes, very long pointed ears; skin yellow-green',
               'a tight old brown leather cap to the nape',
               'a sleeveless tight jerkin of ochre-brown raw leather with big stitches, closed high at the neck, a dirty dark brown scrap of fur round the throat',
               'on EACH shoulder a stiff leather flap painted worn BLUE, and between them on the upper back a square BLUE leather patch, so that blue is well seen from above and behind',
               'a black leather belt with a big dull iron buckle, below it short breeches of the same ochre leather, cut high on the thigh, plain and decent',
               'bare green legs and big bare feet with black nails',
               'weapon in the RIGHT hand: a long wooden CLUB as long as his leg, thin at the grip and swelling to a thick leaf-shaped flat head like a heavy paddle, dark red-brown wood, chipped; it hangs beside his leg, clear of the body. The LEFT hand is empty, fingers half closed'],
        battle='Nine Goblins swarm in a loose crowd from the left toward the right against four skeleton warriors as in image 2, clubs swinging, some jump, one is seen from behind with his blue shoulders and patch. At the left two spear throwers of image 2 run after them, for size: a Goblin reaches only to the chest of the men.'),
    'goblin-shaman': dict(views=ONE.format('goblin'),
        what='the GOBLIN SHAMAN, the lightning caller of the horde. One old clever male goblin, 1.40 m high, straighter than the common goblin, sinewy, dignified and sly. An invented creature: nothing of a people that lives today.',
        parts=['a small wiry old goblin: large head, long sinewy arms, wrinkled yellow-green skin with pale spots; a broad old face with a flat nose, two tusks from the lower jaw, red glowing small eyes, long pointed ears, a few long grey hairs on the neck',
               'on the head a cap of brown leather sewn on a small beast skull bone, and out of it stands upright and wide like an open hand a tall ragged FAN of about nine big crow feathers and thin bones tied with sinew, worn BLUE with dark ragged tips, as tall as his face is long; it is seen just as well from behind',
               'on EACH shoulder a stiff leather flap painted worn BLUE, and a square BLUE leather patch on the upper back',
               'a sleeveless tight jerkin of ochre-brown leather, on the breast a cord with one yellow-green rough crystal',
               'a black leather belt with a big dull iron buckle, short breeches of ochre leather cut high on the thigh',
               'from the belt in front hangs a narrow APRON made of about nine pale bones, each as broad as a hand, tied one under the other like a ladder with dark cord, down to the knee',
               'bare green legs, big bare feet with black nails',
               'in the RIGHT hand, upright on the ground, a STAFF as high as the tip of his feathers: a rough dark red-brown wooden pole, a little bent, near the top three rings of pale bone and a wrap of cord; no crystal, no skull on it. The LEFT hand is empty, half open'],
        battle='Two Goblin Shamans stand at the left behind four Orcs of image 3 with curved swords, raise their staffs, and a bright blue-white bolt of lightning falls from the dark air among five skeleton warriors as in image 2 and jumps between them. Two spear throwers of image 2 stand beside them, for size: a Shaman reaches to their chest without the feathers.'),
    'kobold': dict(views=ONE.format('kobold'),
        what='the KOBOLD, the digger, builder and carrier of the horde, who also works in the mines. One adult male. No warrior: strong, slow, patient, sullen. For this unit the head and the back differ from the Orc.',
        parts=['a huge rounded hunched BACK and mighty sloping shoulders, the highest point of the body is the back behind the neck; standing he is 1.75 m, as broad as two men; very long, enormously thick arms with big clawed hands that hang down to the shins; short thin bowed legs, large flat feet',
               'a SMALL bald head that sits LOW in front of the chest, below the line of the shoulders, on a short thick neck: heavy brow, tiny deep eyes, flat nose, wide mouth with crooked yellow fangs from below, very small torn ears close to the skull',
               'thick dull olive green skin, darker on the back, with a row of about seven blunt dark bony knobs along the spine from the neck to the belt, and some flat warts',
               'only one piece of clothing: a wrapped cloth of coarse worn BLUE wool round the hips with a ragged lower edge to the middle of the thigh, all around, held by a hemp rope',
               'stone dust, mud and old scars; no weapon, no jewellery, no shoes; both hands are empty and half closed'],
        battle='Six Kobolds work at a building place in the middle: two carry a long raw tree trunk on their backs, one drives a pointed post into the ground with a heavy stone mallet, one drags a sack, one carries a big stone before his belly, one ties a post with rope. A frame of raw pointed posts and a heap of red mud bricks lie there. At the left two spear throwers of image 2 keep watch, for size.'),
    'ogre': dict(views=ONE.format('ogre'),
        what='the OGRE, the heavy club man of the horde. One adult male, 2.6 m high, enormously fat and strong. For this unit the skin is not green and he has no tusks and no long ears: he is another kind.',
        parts=['a gigantic heavy body like a barrel: very broad round shoulders, huge firm round belly, arms as thick as the thigh of a man, short thick legs; about 5.5 heads tall, a small head without a neck',
               'thick dark slate-blue grey skin, like the hide of an old elephant, wrinkled at the joints',
               'a broad dull brutal face with a wide closed grim mouth, flat nose, small orange-red eyes under a heavy brow, small round ears',
               'black ropy matted hair in thick strands to the jaw on all sides',
               'a sleeveless tunic of rough grey-white raw hide with short bristles, tight over chest and belly, to the upper thigh, held by a hemp rope; worn BLUE cloth sewn on both shoulders as broad caps that hang over the upper arm',
               'loose BLUE cloth breeches, torn off under the knee, seen below the tunic',
               'on both wrists a brown leather band with blunt iron studs',
               'big shapeless shoes of brown hide, tied with cord',
               'weapon in the LEFT hand: a huge wooden CLUB like a whole tree root, as long as his leg, thin at the grip, the head as thick as his own head and shoulder, set all over with about twenty-five pale pointed stone spikes; it hangs down beside his leg, clear of it. The RIGHT hand is a big empty fist'],
        battle='Two Ogres wade into eight skeleton warriors as in image 2, one swings his spiked club in a wide low arc and three skeletons fly apart, the other lifts the club over his head. Four Orcs of image 3 run beside them and two spear throwers of image 2 stand at the left, for size: an Orc reaches to the breast of an Ogre.'),
    'troll': dict(views=ONE.format('troll'),
        what='the TROLL, the living catapult of the horde, who throws rocks. One adult male, 2.9 m high, slow, ancient, dull and dangerous. For this unit the body is that of a troll: no ears like an orc, no clothes but one cloth.',
        parts=['a mountain of a body: a gigantic hunched back that rises behind the head like a hill, shoulders wider than he is high to the belt, very long massive arms with huge hands to below the knee, thick short legs like tree trunks, broad flat feet with stumpy toes',
               'thick mossy green-ochre hide like bark and stone, darker with coarse short black bristles over shoulders and back, and about twelve big smooth ochre lumps like river stones grown into the skin of chest, arms and shoulders',
               'a small head set low before the shoulders, without neck: heavy brow, tiny dark eyes, broad flat nose, and a wide dark brown leathery mouth and chin from which two long thick straight white tusks stand up',
               'only one piece of clothing: a broad band of worn BLUE cloth round the hips with one large ragged flap in front to the knee and one behind to the back of the knee',
               'in the LEFT arm, held against the hip with the open hand under it, one round rough brown-grey BOULDER as big as his own head and jaw. The RIGHT hand hangs open and empty',],
        battle='Three Trolls stand at the left, one holds a boulder high over his head, one has just thrown his, one bends to pick up a stone; two boulders fly through the air and one bursts among seven skeleton warriors as in image 2 at the right. Four Orcs of image 3 and two spear throwers of image 2 stand near them, for size: an Orc reaches only to the belly of a Troll.'),
    'wolfrider': dict(views=SIDE.format('rider on the same wolf'),
        what='the WOLFRIDER, the cavalry of the horde. One adult male Orc of the common warriors on a giant wolf. The Orc sits deep behind the shoulders of the wolf, his legs bent round its ribs.',
        parts=['the Orc: the body and face of the PEOPLE above, a little leaner', CAP,
               'a short mantle of worn BLUE leather over both shoulders, cut into ragged points',
               'a sleeveless coat of dark grey pitted iron mail to the upper thigh, one broad brown strap across the chest, a broad brown belt with an iron buckle',
               'bare green arms and legs, brown leather shoes to the ankle',
               'in the RIGHT hand, raised, a one-handed curved broad sword that grows wider toward the end, pitted grey steel, round iron disc as guard',
               'on the LEFT forearm a round SHIELD of thick planks with a face of pale worn hide and a broad rim of rough brown wood, as wide as his chest, no sign on it',
               'the WOLF: as large as a small horse, a dire wolf with a massive head, thick neck, high heavy shoulders and a back that slopes down; rough shaggy fur of dark blue-black grey, darker on the back, grey on the belly; bared white fangs, red-brown gums, amber eyes, torn ears, a thick bushy tail',
               'no saddle: only one raw hide with fur as a pad and one broad leather girth, and a thick leather strap round the neck of the wolf that the rider can hold; no bridle, no armour on the wolf'],
        battle='Five Wolfriders run in a loose pack from the left toward the right against five skeleton warriors as in image 2: one wolf leaps on a skeleton, the riders swing their curved swords, one is seen from behind with his blue cap. At the left two spear throwers of image 2 run after them on foot, for size.'),
    'gobshooter': dict(people=False, views=SIDE.format('machine'),
        what='the GOBSHOOTER, the war machine of the orc horde: a gigantic crossbow on two wheels that shoots GOBLINS. One machine with one goblin on its seat. It is 4 m long and 3.4 m wide at the bow; the wheels are as high as the chest of a man.',
        kin='Image 3 is the FINISHED sheet of the GOBLIN of the same people: the goblin on the machine looks exactly like that, without his club; take also its realism, light and white background.',
        parts=['a long heavy straight BEAM of dark brown oak lying level, plated with black pitted iron: rows of thick round nail heads and lozenge plates on both sides, on top a deep groove between two black iron rails along the whole length',
               'at the FRONT end, across the beam, a huge BOW of pale tan horn and wood, bound in thick rings of raw rope near the middle on both sides, its two arms curved, with a round knob at each tip; its span is as wide as the machine is long, seen from above like a wide open arch',
               'a thick twisted hemp STRING from both tips back to the seat, drawn tight into a V',
               'at the front under the beam ONE axle with TWO heavy solid wheels: disc of brown planks, a broad black iron tyre with nails, a big iron hub',
               'the REAR end of the beam rests on the ground: a narrow black iron tail foot with a winch of two gear wheels and a crank',
               'on the rear third of the beam, on the string, a small rough SEAT like a shovel with a high back of orange-brown leather, open to the front',
               'on it sits ONE goblin, small, yellow-green, long ears, brown leather cap, ochre leather jerkin, blue shoulder flaps, feet forward, both hands on the edge of the seat, a mad proud grin',
               'colour of the team, worn BLUE: the shoulder flaps and back patch of the goblin, and one broad BLUE cloth nailed over the back of the seat; nothing else is blue'],
        battle='Two Gobshooters stand at the left with their bows toward the right, each with a waiting goblin beside it; ONE goblin flies high through the air with spread arms and legs toward a group of eight skeleton warriors as in image 2, where the one before him has just struck in a cloud of dust and thrown four of them down. Three Orcs guard the machines and two spear throwers of image 2 stand near, for size.'),
    'giant': dict(views=ONE.format('giant'),
        what='the GIANT, the general of the horde, who breaks gates and takes castles. One adult male, 3.8 m high, twice as high as a man, proud and terrible. For this unit the head has no tusks and no long ears: he is another kind.',
        parts=['a gigantic heavy body with natural weight: broad shoulders, thick arms and legs, a hard round belly; about 7 heads tall, a small head for his size; deep moss green skin, darker than an orc, old scars',
               'a broad hard face with a grim wide mouth, flat broken nose, dark deep eyes, a heavy jaw; rough black strands of hair to the shoulders',
               'a low cap of dented old GOLD from which two very long, thin, curved red-brown HORNS with dark tips rise to the sides and up, together wider than his head three times',
               'a breast and belly plate of beaten old GOLD, dull, dented, scratched, that covers chest, belly and back like a barrel',
               'two very large round shoulder plates of the same gold, wide over the arms, each with a row of five short upright horn spikes along the outer edge',
               'a broad sash of worn BLUE cloth round the waist under the plate, below it a short skirt of dark grey mail to the upper thigh',
               'on both wrists a broad band of worn BLUE leather with pale bone studs and a golden edge',
               'tall boots of brown hide to the knee with a wide turned-down cuff',
               'weapon in the LEFT hand: a long heavy MACE, the shaft of dark wood wound with worn BLUE leather, a golden knob at the lower end, at the upper end a great dark iron BALL, larger than his head, with about twenty thick short spikes; it points obliquely down before his thigh, the ball clear of the body. The RIGHT hand is empty, half open'],
        battle='ONE Giant in the middle, enormous, swings his spiked mace in a wide low arc through nine skeleton warriors as in image 2, four of them fly apart, the others step back. Behind him at the left five Orcs of image 3 follow, and two spear throwers of image 2, for size: an Orc reaches only to the belt of the Giant.'),
    'titan-orc': dict(views=SIDE.format('rider on the same beast'),
        what='the TITAN of the Orcs, the lord of all hordes: a colossal old Orc who sits on an ancient armoured lizard, with a war banner between two horned skulls on his back. Rider and beast together are as high as a house of two floors and as long as a ship.',
        parts=['the RIDER, one enormous old Orc, as broad as he sits high, the body and face of the PEOPLE above, more tusks than others: four from the lower jaw, a long dark chin; he sits cross-legged and calm on the back of the beast, both big hands rest closed on the bone grip in front of him, no weapon',
               'on his head a round iron cap, and in front of it across the brow a long pale curved BONE like a yoke with upturned points, wider than his head three times',
               'a sleeveless jerkin of thick ochre-brown leather; two huge round shoulder plates of pitted grey iron with thick nails; a wide skirt of rust-red hide over his legs',
               'on his back two long dark wooden POLES that rise from his belt in a wide V, high over his head; on top of each a great pale horned beast SKULL that looks forward, with a small red ember light in the eye holes',
               'between the poles, tied with cords, a large pointed BANNER of worn BLUE cloth with ragged edges; on it, painted by hand, one black sun: a black disc with a ring of ragged white rays; the same in front and behind',
               'the BEAST: a gigantic low, broad, ancient lizard like a crocodile, four strong bent legs with long claws, a very long pointed closed snout, a long thick tail that ends in a thin point; its hide is heavy folded plates like dark grey weathered stone and iron',
               'along its back one row of big blunt three-cornered plates of ochre amber horn: one before the rider, a big one behind him, then four smaller ones down the tail'],
        battle='ONE Titan in the middle, colossal, the lizard strides from the left to the right, the blue banner with the black sun high above; a pale grey light goes out from the beast and four of the nine skeleton warriors before it, as in image 2, are turned to grey stone in the middle of a step, the others flee. At the left six Orcs of image 3 and two spear throwers of image 2 cheer, for size: an Orc reaches only to the shoulder of the lizard.'),
    'orc-hero': dict(views=ONE.format('orc'),
        what='the ORC HERO, a young warlord who leads an army and carries its standard. One adult male, 1.95 m high, stronger and prouder than the common Orc, stands straighter.',
        parts=['the body and face of the PEOPLE above, in his best years: broad chest, less belly, a sharp clever look, two great tusks, one with an iron ring',
               'a close cap of beaten old GOLD over skull and nape, out of the crown stands one short thick tail of coarse black hair; long green ears',
               'a wide collar and two broad round shoulder plates of the same dull dented old gold, over chest, upper back and shoulders',
               'under it a coat of dark grey pitted iron mail to the upper thigh; on the belly and hips, over the mail, a tall belly plate of three overlapping bands of iron painted worn BLUE, ending in a blunt point; the back shows plain mail and a leather strap',
               'both arms in heavy plates of iron painted worn BLUE: round upper arm piece, elbow cup, broad forearm piece, three simple shapes each',
               'bare green thighs; boots of dark brown hide to the knee, bound crosswise with straps, their feet covered by a shoe of BLUE painted iron',
               'in the RIGHT hand, pointed obliquely down beside the leg, a curved broad sword of dark grey steel that grows wider toward the end, as long as his arm and hand, round iron guard',
               'in the LEFT hand, upright on the ground, his STANDARD, half as high again as he: a rough wooden pole with a crossbar tied to it, on top a small dark horned skull; from the crossbar hangs a broad banner of worn BLUE cloth, its lower edge torn into three points, on it, painted by hand, one black sun: a black disc with a ring of ragged white rays; the same on both sides'],
        battle='ONE Orc Hero in the middle holds his blue standard with the black sun high in the left hand and points forward with his broad curved sword. Behind him seven Orcs of image 3 follow with raised swords; at the right seven skeleton warriors as in image 2 hold their shields up. Two spear throwers of image 2 stand at the left, for size.'),
}
BATTLE = '''SUBJECT: a battle of our strategy game with {what}

REFERENCES
Image 1 is the DESIGN of this unit, three views of the same one: every one in the picture looks exactly like this.
Image 2 is an approved picture of our game: take from it exactly the camera (38 degrees down), the dark muddy ground with tufts of grass, the low warm light, the long shadows and the size of the people. {others}

PICTURE: wide 16:9, the camera, ground, light and scale of image 2. {scene} All are small in the picture, as in image 2, and clearly read from far away. Photographed realism, natural proportions, every hand holds its weapon truly. No interface, no health bars, no blood, no text, no logo, no watermark.
'''
if __name__ == '__main__':
    for u, d in U.items():
        d = dict(d); scene = d.pop('battle'); p = f'{W}/art/concepts/orcs/{u}'; os.makedirs(p, exist_ok=True)
        text = f'T633 {u} sheet\n' + sheet(**d); assert len(text) < 10000, u
        open(f'{p}/sheet-prompt.txt', 'w').write(text)
        kin = 'Image 3 is the common Orc: the other Orcs in the picture look like that.' if u != 'orc' and 'Orc' in scene else ''
        open(f'{p}/battle-prompt.txt', 'w').write(f'T633 {u} battle\n' + BATTLE.format(what=d['what'], others=kin, scene=scene))
        open(f'{p}/wbc2-details.md', 'w').write(f'# {u}: parts of the WBC2 original, as we draw them\n\nFrom the WBC2 reference sheet. What the small picture does not show clearly is a guess of ours.\n\n' + '\n'.join('- ' + x for x in d['parts']) + '\n')
        print(u, len(text))
