---
id: T226
title: Human Peasant final concept from option A
status: review
implementer: claude
reviewer: claude
branch: claude/T226-peasant-concept
depends_on: [T223]
area: [art]
scope: [content/art/humans/peasant/**, art/concepts/humans/peasant/**, tasks/T226-peasant-concept.md, tasks/T223-peasant-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: Approve concept/character (VA02) in the Hub, or ask for changes
---

## Goal

The owner picked option A, Mão da Aldeia (Hub button, 2026-12-24): refine it
into `concept/character`, strict front in full detail, with its in-game
picture.

## Acceptance checks

- [x] `concept/character` has `character-front.png` (2048 px, strict front,
      empty hands) and `in-game.png`, linked to `concept/option-a@v001`.
- [x] More blue seen from above than in option A (T223).
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner approves `concept/character`; then mark step `concept`.

## Implementer report

Third run, 2026-12-24 19:04: drawn with Codex ImageGen, in the Hub as VA02.

- Front: first drawing. Whole shoulders and a longer skirt in blue, three
  toggles as in WBC2, boots, belt, knife and patches of option A kept. Drawn at
  1024 x 1536, enlarged to a 1800 px tall figure on 2048.
- Game picture: second drawing; the first kept the wide jerkin and little blue.
  Its blue was toned down by script towards the front. The jerkin still ends a
  little higher than on the front; the front rules.
- Prompts used: `art/concepts/humans/peasant/character-*-prompt.txt`.
- The pick hammer of option A is its own piece in step `gear`.
- No `wbc2-details.md` exists for this unit (options made before T233): checked
  against the option and the WBC2 sheet.
- After the owner approves: mark step `concept`, write
  `content/art/humans/style.json` (proposal in T223).

The two earlier runs below were blocked; their "Next" is done.

Blocked on 2026-12-24: no picture was added to the Hub, because no image
generator is available.

- Codex ImageGen: usage limit reached, resets at 19:02 on 2026-12-24.
- Canva: one front drawn, then "Not enough AI credits" on the upscale; the
  request for the game picture returned no job. The front is Canva media
  `MAHepITALu8` (1264 px). Only a 200 px preview could be read here, below the
  1024 px minimum, and its leather looks mottled. Not used.
- Uploaded to Canva: option A sheet `MAHepHcGhWE`, its battle `MAHepPAlcCU`,
  Dwarf Infantry front `MAHepHMxHuE`.

Decision about option A: more blue from above comes from its own clothes, no new
piece. Narrow jerkin straps leave both shoulders blue, and the blue skirt is
longer. A shoulder cloth (T223) would repeat the Dwarf Infantry.

### Second run (Hub button again, 2026-12-24 09:38)

Still blocked, nothing new in the Hub.

- Codex: one try, same 429 image limit, open again at 19:02.
- Canva: the game picture came out this time, media `MAHepAa8KLg`. Enlarging
  and placing the pictures in a design to export them were both refused: "Not
  enough AI credits". Only previews of 200 px are readable here.
- Judged from the previews: the front `MAHepITALu8` follows the prompt except
  the jerkin straps, still wide, so the shoulders are only partly blue. The
  game picture shows hardly more blue than option A. Neither is checked in
  full size.
- Shortcut: if the owner downloads the front from Canva
  (https://www.canva.com/M/MAHepITALu8) and sends the file, review it in full
  size and use it if it passes. Otherwise follow Next.

### Next

1. Front with `codex exec` in a scratch folder; prompt below. Image 1 is
   `concept/option-a` v001 `sheet.png`, image 2 the Dwarf Infantry
   `concept/character` v006 front. Clean the background, enlarge to 2048.
2. Then the game picture: image 1 is `concept/option-a` v001 `in-game.png`,
   image 2 the new front.
3. Add both to `concept/character` with `--from concept/option-a@v001`, leave
   it in review, merge and stop.
4. After the owner approves: `content/art/humans/style.json` (proposal in T223).

Front prompt:

> Master concept for a 3D game model. Image 1 is the approved human Peasant "Village Hand" in three views. Redraw exactly this man from the strict front: same face, about 25, tired and sunburnt, short messy ginger hair, light stubble; sleeveless pale tan leather jerkin closed with wooden toggles; blue wool tunic under it with wide sleeves to the elbow; bare sinewy forearms; belt with iron buckle; loose ochre trousers with patched knees; soft ankle shoes.
> Image 2 (Dwarf Infantry) is only the standard for photographed film-costume REALISM, heavy worn cloth, dirt, stance and framing. Do not copy his body, face, clothes or beard: he is another race.
>
> CHANGES from image 1:
> - More blue for the game camera: the jerkin has much deeper armholes, its shoulder straps are only a hand wide and sit close to the neck, so BOTH WHOLE SHOULDERS are blue wool. The jerkin ends a hand below the belt and the blue tunic skirt is longer, to just above the knees, full and hanging in a few heavy folds.
> - THREE big wooden toggles with leather loops, evenly spaced from the chest to the belt.
> - BOTH HANDS EMPTY, relaxed and slightly open, natural size, fingers together and clear. No hammer, no tool.
> - The sheathed knife hangs flat and short on the belt at his left hip (right side of the picture), a thick simple shape.
> - Poorer and more used: heavy coarse wool, greyed medium blue (#2F5FA8, a little faded), frayed hem with two small tears and dried mud; jerkin of pale tan leather (#8B6442) rubbed at the edges, sweat dark at the neck, a few long scratches and stains; ochre trousers (#8A6A3C) with one raw linen patch on each knee sewn with big stitches, mud to the shin; scuffed plain leather ankle shoes. Dirt on forearms and face.
> - Surfaces are calm: plain woven wool, plain leather. NO cracks, NO veins, NO speckles, NO mottled pattern.
> - Hair in big clear clumps, close to the head, easy to model.
> - Build: a real lean working man of 1.70 m, 7.5 heads tall, ordinary shoulders, long legs, sinewy arms. Not a bodybuilder, not a hero, not handsome like a model, not a dwarf. Head of natural size.
> - Only the tunic is blue. No armour, no emblem, no hat, no bag.
>
> STRICT FRONT VIEW, camera at chest height, orthographic look, standing straight and symmetrical, head level, eyes to the camera, feet shoulder width apart and level with a clear gap between the legs, both shoes fully visible, arms hanging about 30 degrees away from the body with a clear white gap between arms and body. The figure fills 88 percent of the frame height; clear margin on all sides, nothing cut. Plain pure white background, no floor, no shadow, no text, one figure only, soft neutral even light. Grown-up and serious, not cartoonish, not clean, not a toy.

Game picture prompt:

> Edit image 1, a real-time strategy game scene seen from a camera pitched 38 degrees down. Keep the camera, ground, light, farmhouse, crane, materials, the dwarf, the two skeletons, and the place, size and pose of all six Peasants. Change ONLY the clothes of the six Peasants so that each one is exactly the man of image 2: whole shoulders and sleeves in greyed blue wool, tan jerkin with narrow shoulder straps and three wooden toggles, longer blue skirt to just above the knees all around the body, ochre trousers with a linen patch on each knee, ankle shoes. The man seen from behind and the two fighters hold the pick hammer of image 1; the man with the beam holds only the beam. No blood, no text, no interface, no extra people.

## Review

Self-review by Claude; no independent reviewer ran.
