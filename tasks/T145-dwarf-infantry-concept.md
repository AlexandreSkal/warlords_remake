---
id: T145
title: New Dwarf Infantry concept that reads in the RTS camera
status: review
implementer: claude
reviewer: claude
branch: claude/T145-dwarf-infantry-concept
depends_on: []
area: [art]
scope: [agents/profiles/claude-manual.md, art/pipeline/README.md, content/art/dwarves/dwarf-infantry/**, art/concepts/dwarves/dwarf-infantry/game-view/**, art/pipeline/styles/dwarves.md, tasks/T145-dwarf-infantry-concept.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Confirm the light-model rules (Tripo and Blender) and the Hub organisation from the other chats; then approve v005 and start the 3D.
---

## Goal

Owner request (2026-12-23): bring the Dwarf Infantry closer to the WBC2 unit
without a literal copy, so it reads from the RTS camera (T143). Concept only;
no 3D until the owner closes the concept.

## Requirements

1. A larger round hat in the WBC2 manner instead of the helmet, with more of
   the face visible.
2. A bigger, wider shield.
3. The same kind of axe, a bit bigger.
4. Owner feedback on v001: shorter legs; hat no bigger (from above only the
   hat would show); axe size is right; replace the generic diamond shield
   with a real shield-wall type, a tall rectangle with oval corners (scutum).
5. Concept views from the game camera: from behind at 38 and 32 degrees,
   and from the front at 38, so the owner can judge the set.
6. Owner feedback on v002: still a bit cartoonish. Same idea, but a sturdier,
   more serious dwarf, in the spirit of Gimli in The Lord of the Rings; game
   views must show the new concept, not the old 3D model.
7. Owner (2026-12-23): always three versions of a concept, considerably
   different, each a reimagining of the WBC2 unit; one is chosen or refined,
   then a full-detail concept, then 3D. Codex generates the images and Claude
   may start it for that.
8. Our own emblem (anvil) and the Dwarf style guide.

## Acceptance checks

- [x] v001 in the Hub, status review, honest verdict.
- [x] v002 in the Hub with the shorter legs and the scutum.
- [x] Views of the concept from the front and from behind at about 38 degrees
      (v003; the 32 degree view was left out, it barely differs).
- [x] Three clearly different, realistic options (A, B, C) made by Codex,
      each with the front and the two game views.
- [x] Owner chose option A, the Veteran, with a smaller hat and fuller beard.
- [x] Options D, E and F: natural proportions, worn gear, dark palette, each
      with a battle scene at the game angle.
- [x] Owner chose option E with three changes: wider with shorter legs, a
      clearer team blue, fewer tears and strips.
- [x] Full size version: 2048 px (enlarged from 1254), white background,
      83 % fill: `concept/character` v004.
- [x] Owner feedback on v004: front without axe and shield (they are
      separate models, and the shield was held by its rim), rougher clothes.
- [ ] Owner approves `concept/character` v005 and `concept/option-e1` v002.
- [ ] Style guide row for the Dwarf Infantry updated to the approved design.

## Implementer report

- v001: wide round hat, face visible, blue cowl, bigger axe, large square
  shield carried as a diamond with the anvil on a blue centre. Only the
  200 px preview is stored; the 1264 px original is Canva media
  `MAHelaJrjWg`.
- Option B (padded leather miner's hat with iron strips, upright square
  shield) was not generated: two requests returned no job, and the upscale of
  v001 reported "Not enough AI credits".
- v002: requirement 4 done in the front view (Canva media `MAHelZipcbI`,
  200 px preview stored). Open flaw: the boss covers the anvil.
- Game views not generated: four Canva requests returned no job. To go on in
  any generator, attach the v002 front image for the design and
  `art/concepts/dwarves/dwarf-infantry/game-view/guide-*.png` for the camera
  angle (the current model, rendered at that pitch). Prompt for the back:

  > The dwarf of the first image seen from the camera of the second image:
  > from behind and above, pitched 38 (or 32) degrees down. The second image
  > gives only the angle and stance, not the design. Hat, blue cowl, short
  > legs, axe in the right hand (right side of the picture), scutum on the
  > left arm facing away from the camera, so its curved wooden inside, rim
  > and a strip of blue edge show. White background, flat light, one figure.
- v003: one sheet with three views of the same dwarf (Canva media
  `MAHelZ7v6xA`, 1 sheet = 1 request, which keeps the design consistent).
  Sturdier, and the gear sits in the hands, but attaching v002 kept its
  bright blue and the boss over the anvil. Angles are the generator's, so
  only near 38 degrees.
- Next version, refused twice by Canva: attach only `guide-back38.png`, not
  an earlier concept. Prompt:

  > Photorealistic film costume reference sheet, three full-body views of the
  > SAME dwarf, white background, flat light: front at eye level; front from
  > high above, camera pitched 38 degrees; back from the same height. Like a
  > real actor in a live-action epic fantasy film, serious, not cartoon, no
  > oversized head, hands or boots. Heavy veteran, 4.5 heads, barrel chest,
  > broad sloping shoulders, short sturdy legs, weathered scarred skin, dense
  > dark auburn beard to the belt with two braids and iron rings. Low round
  > hat of dark fur and leather with an iron band. Knee-length chainmail,
  > leather jerkin, dented steel shoulders and vambraces, wide belt, fur
  > boots, short dusty dark blue wool mantle. Broad single-bladed axe. Scutum
  > with rounded corners, iron rim, chipped dark blue paint, one large black
  > anvil, no boss; bare wooden inside seen from behind. Muted colours.
- Options A, B and C (slots `option-a`, `option-b`, `option-c`), generated by
  three parallel `codex exec` runs, about 12k tokens and one minute each.
  Prompts are in the manifest. They replace v001-v003 as the direction.
- Next: the chosen option as a full-detail `character-front`, made by Codex.
- Owner (2026-12-23): units must be designed for the RTS camera, not as a
  perfect close-up model; the reference game shows shapes, not faces. Slots
  `option-a1` (detailed), `option-a2` (rts), `option-a3` (lowpoly) are the same dwarf at
  three detail levels.
- Pasted at 70 px on the T143 ground, detailed and rts look almost the same;
  lowpoly is the brightest and most cartoonish. So close-up detail is wasted
  there. Proposal: the shapes of rts with slightly more worn materials.
- The current model has 25,227 triangles with gear; the guide's target for
  infantry is 3,000-6,000. Fewer triangles do not remove texture noise: the
  concept and the texture must be simple too.
- Owner (2026-12-23) on `option-a1` to `a3`: still cartoonish and too squat,
  the beard is too big. Use the beard of option C, and its hat or no hat,
  since this is a starting unit. Look for a grown-up war RTS feel, as in
  War for Westeros and Battle for Middle-earth II.
- What makes it look like a toy: 4.5 heads or fewer, round even volumes,
  clean bright steel and blue, stiff front pose, flat light on white. The
  film Gimli was a tall actor shot at a smaller scale: a strong man's body
  made shorter, not squashed. Battle for Middle-earth II portraits: brown,
  dark iron, leather, hard faces, almost no bright colour.
- Options D (bare head), E (sheepskin hat) and F (bald, 6 heads): the toy
  look is gone. At game size D and F read as humans; E keeps the dwarf
  outline. In all three the team blue is too weak for an RTS.
- Proposal: E, slightly wider with shorter legs, and a clearer blue shoulder
  cloth. Then update the style guide (proportions, palette, team colour).
- Final: `option-e1` (three views and battle) and `character` v004 (master
  front). A first front and battle were rejected: axe and blue too strong,
  dwarves squashed again. What fixed it was giving sizes in the prompt: 5.2
  heads, dwarf 1.40 m beside a 1.70 m skeleton, axe blade as big as the head.
- After approval: update `styles/dwarves.md` (proportions, palette, blue,
  Dwarf Infantry row), then body T-pose, axe, shield (front and back) and hat
  as separate pieces, then 3D at 3,000-6,000 triangles.
- `character` v005 (no gear, empty hands) and `option-e1` v002 (three views,
  axe, shield front and back, battle). The shield has a forearm strap and a
  hand grip; use the separate axe, not the larger one on the three views.
- Sizes (owner, 2026-12-23), to settle later when models are imported: dwarves
  a little shorter than humans, a skeleton as tall as a human, an orc taller
  than a human but not by much. Scenes so far assume dwarf 1.40 m and
  skeleton 1.70 m.
- **On hold (owner, 2026-12-23; lifted by T155 the same day):** no modelling until the owner confirms two
  results from other chats: the Tripo and Blender rules for light models, and
  the Hub organisation. Read both before starting.
- Proposal for the 3D: model body, hat, axe and shield apart, then join them
  in Blender into one skinned mesh with one skeleton and one texture set, and
  export one mesh per gear combination (2 armour x 2 weapon tiers = 4).
  Heroes keep loose pieces. Measure 200-400 units joined against separate in
  Unreal before making it a rule. The rules from the other chat win if they
  differ.
