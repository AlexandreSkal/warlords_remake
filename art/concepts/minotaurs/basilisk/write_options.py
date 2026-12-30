"""Prompts of the new Basilisk, options B, C and D (T646). Run it again after a change: python3 write_options.py"""
import os
HERE=os.path.dirname(os.path.abspath(__file__))
HEAD="""IMAGE: realistic like a still from a great fantasy film, a real animal photographed; no cartoon, no toy, no text.

SUBJECT: the BASILISK, the beast that turns enemies to stone with its eye. One animal alone, no rider, no armour. A fast, dangerous, BEAUTIFUL predator that you would fear: a great reptile with true anatomy.

REFERENCES
Image 1, small and blurred, is the ORIGINAL of this unit in a strategy game of 2002. Keep its IDEA only: a dark beast like living stone, a pointed head, tall pointed plates on the back, a great red glowing eye on each side, big claws. Its clumsy proportions are NOT kept.
Image 2 is a FINISHED sheet of another unit of the same army: take ONLY its photographed realism, light and white background. Never copy its man, face, clothes or weapon.

PROPORTIONS, the most important part, those of a real giant monitor lizard (Komodo dragon):
- head as long as ONE FIFTH of the body from snout to hip, not more; a clear strong neck between head and shoulders, a little longer than the head
- a long, deep-chested, muscular body that is slim before the hips; strong legs with clear elbow and knee, upper and lower leg of the same length; the belly is well off the ground, by half the height of the body
- the tail as long as head, neck and body together, thick and muscular at the root, evenly tapering, with one easy curve
- the back is as high as the hip of a man, the animal without the tail as long as a horse
- one flowing line from the snout over neck and back to the tip of the tail
"""
TAIL="""
IN ALL: the EYE is its weapon: one on each side, large but fitting in the skull, under a hard frowning brow, deep glowing red with a narrow upright pupil. Mouth closed, a long line of the jaw, two or three teeth seen at most. Five toes with strong curved dark claws. The colour of the team, strong worn BLUE (#2F5FA8), covers the plates of the back named above, so that from above one broad blue band is read; nothing else is blue.

NEVER: a snout like an anteater, a tube or a bird's bill; a huge head; short thick stumps as legs; round lumps, warts or heaps of pebbles on the skin; loose cones or party hats on the shoulders; a fat toad body; a cute look.

PICTURE: a wide sheet, three views of the same animal, all whole, clear white space between them, nothing touches the edge: (1) at the left, the largest, taking half of the width: the exact PROFILE from its left side, it faces the left edge, standing calmly on four legs, so that its proportions are read; (2) three quarters from the front, at its eye level, the head clear; (3) from the front left, the camera pitched 38 degrees down, as in a strategy game, the plates of the back clear. Plain pure white background, no ground, no shadow, flat even light. Calm surfaces, few and large shapes that read from far away. No people, no text, no labels, no logo, no watermark.
"""
OPTIONS={
'b':"""
THIS ONE, "the stone monitor", closest to the original:
- a lean, wedge-shaped head like a Komodo dragon and a crocodile together, flat on top, narrow to a strong blunt point, a bony ridge from the brow to the nostrils
- skin of fine dark grey slate scales, smooth over the muscles; on neck, shoulders and thighs larger flat scales like broken slate that overlap like roof tiles and lie close to the body
- one row of flat three-cornered blades of stone along the middle of the back, each leaning backward, thin like the plates of a Stegosaurus: small behind the head, growing to the shoulders, where a PAIR side by side is the tallest, as high as half the depth of the body, then smaller and smaller to the middle of the tail. All blue, with dark stone edges.
""",
'c':"""
THIS ONE, "the king of serpents", closest to the myth, where the basilisk is the little king with a crown:
- a noble head of a viper and a dragon: broad jaws at the back, narrow muzzle, heavy brow; round the back of the skull a CROWN of six long bony horns, swept backward, the middle ones longest
- a longer, strong, serpent-like neck carried raised in a gentle S, the head higher than the back
- smooth near-black scales with a cold stone-grey belly of broad plates like a snake
- from the crown down the neck, along the back to the middle of the tail one unbroken crest of thin backward-leaning blades, highest over the shoulders, all blue. The horns of the crown stay bone and black.
- slim, long and athletic, the tail long like a whip
""",
'd':"""
THIS ONE, "the living rock", the heaviest, a beast like a walking fortress:
- the build of a crocodile with the high strong legs of a big cat; powerful shoulders, higher than the hips
- a short, deep, armoured head like a snapping turtle and a dragon: a hooked hard upper lip, heavy angular brow plates, massive jaw
- back and flanks carry large flat angular plates of real dark basalt, fitted edge to edge like the armour of an Ankylosaurus, with fine glowing red cracks between a few of them near the eyes only; smooth folded grey skin at the joints, throat and belly
- TWO parallel rows of broad backward-leaning stone blades from the neck to the hips, close together, that join into one row on the tail; the pair on the shoulders is the tallest. All blue, with dark stone edges.
"""}
for k,t in OPTIONS.items(): open(f'{HERE}/option-{k}-sheet.txt','w').write(HEAD+t+TAIL)
