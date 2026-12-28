# How to make or redo a special effect

The way the fire of the Dragon was made (T536). Chats about effects started in the Hub follow it. How effects work in the
code: "Effects" in `unreal/NOTES.md`.

## 1. See what is wrong before changing anything

Film the effect as it is with `unreal/scripts/film_effects.sh <folder> <scene>`, put frames side by side and name the fault in
words. The old fire: round soft clouds, one yellow, nearly opaque, no filaments, no smoke. Each fault is one thing to fix.
Read the owner's note, the approved pictures of the unit and `content/art/<race>/style.json` for the colours.

## 2. Choose the technique

| The effect is | Use |
| --- | --- |
| Gas: fire, smoke, magic mist | A simulation in Blender, played as a film on a card. Noise in a shader looks like a cloud |
| Many small things: drops, sparks, clods | Puffs of `UWarEffects::Puff`, moved by the shader |
| What stays on the ground | A stain (`UWarEffects::Stain`) |
| The path of something fast | A trail |

An effect is made of layers: the main shape, small bright pieces (sparks), what it does to its target, smoke, light on the
ground, and the mark it leaves. One layer alone looks artificial.

## 3. Simulate and pack (gas)

1. `unreal/scripts/blender/make_fire.py`: a jet, a ball that boils or a standing flame. Try the shape at 96 to 112 cells, which takes seconds;
   go to 160 to 224 cells only when the shape is right. Two seeds, so that two units never burn alike.
2. `unreal/scripts/blender/pack_fire.py`: a sheet of pictures with light, heat and what covers in red, green and blue. No colour
   in the sheet: the shader gives it by heat, so it is tuned without simulating again. What burns on is packed as a loop.
3. The texture must never stream (`never_stream`), or the game shows a blurred copy.

## 4. Tune in the game camera

Only a film of the real scene counts, at the width of the game (about 1700 cm), not the sheet or the editor. Change, run
`scripts/headless.sh scripts/ue/make_effects.py`, film 75 to 130 frames, look at 16 frames side by side and 4 large. What to look for:

- Colours: dark at the edge, the pale colour only in the heart. A large pale area reads as a lamp, not as fire.
- Joints: it touches where it leaves the unit and where it hits. Film the mouth or hand from near (`FX_LOOK`) over several frames. When it does
  not fit, measure the clip first: the head of the Dragon looked 41 degrees past its own fire, and no change of the fire could hide that (T586).
- A soft fade near other things (`Room` in `fx_puff_look.ush`) also eats the effect where it leaves the body. Keep it to a few cm there.
- Things that repeat: no pop when a layer starts, no round front of a second jet inside the first, no hard flat foot of a flame.
- Sizes vary: many small, few large. The same size everywhere looks like a stamp.
- Light on the ground is felt, not seen as a disc.
- The unit under it can still be read, and the effect is not wider than what it hurts.

## 5. Check and show

1. Tests `Warlords.Game.Effects`, then all of `Warlords.Game`. No rule of the match changes for a look.
2. The cost with `unreal/scripts/time_battle.sh` when nothing else is running.
3. The film and the still of the entry in `content/effects/library.json`, for review. The owner decides; every answer is
   one more round from step 4, or from step 2 when the technique itself is wrong.
