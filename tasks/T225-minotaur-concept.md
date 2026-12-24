---
id: T225
title: Minotaur final concept from option A
status: blocked
implementer: claude
reviewer: claude
branch: claude/T225-minotaur-concept
depends_on: [T224]
area: [art]
scope: [content/art/minotaurs/minotaur/**, tasks/T225-minotaur-concept.md, tasks/T224-minotaur-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: After 19:02 on 2026-12-24, answer "continue" in the chat of this run
---

## Goal

The owner picked option A, Corrente e Lã (VA01, Hub button, 2026-12-24): refine
it into `concept/character`, strict front in full detail, with its in-game
picture.

## Acceptance checks

- [ ] `concept/character` has `character-front.png` (2048 px, strict front,
      empty hands) and `in-game.png`, linked with
      `--from concept/option-a@v001`.
- [ ] Every Minotaur in the battle holds the flail (VA01 shows a club on one).
- [ ] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner approves `concept/character`; then mark step `concept` and write
      `content/art/minotaurs/style.json` from it (look proposed in T224).

## Implementer report

- **No picture exists yet.** The front was asked once with the prompt below on
  2026-12-24 at 09:26; Codex refused it (429, image limit), open again at
  19:02:39 the same day.
- Asked again at 09:37, when the owner pressed the button a second time: the
  same refusal and the same time. Canva has no credits (T226). Do not try
  before 19:03.
- Done: the choice is committed and step `options` is marked for the owner.
- Next: run the front prompt, review it, clean the white background, enlarge to
  2048; run the in-game prompt with the new front; add both, merge as review.

### Front prompt

References in order: `concept/option-a/v001/sheet.png`, Dwarf Lord
`concept/character/v002/character-front.png`, Dwarf Infantry
`concept/character/v006/character-front.png`.

> Use the built-in image generation tool with the three attached images as references. Make ONE square picture, save it here as front.png, and stop. Do not draw it with code. If the tool refuses because of a usage limit, say so with the exact reset time and stop.
>
> Master concept for a 3D game model of a grown-up, realistic war game.
> Image 1 is the approved Minotaur "Chain and Wool" in three views: redraw exactly this one, from the strict front (its left figure): the same calm heavy bull's head, two thick horns set wide that curve up, ears below them, shaggy dark brown mane over head, neck and upper back; dark brown short coarse coat; open sleeveless blue felt coat from shoulders to hips with a broad band of raw sheep's wool round collar, armholes, front edges and hem; bare hairy chest; wide raw-hide belt with a plain horn buckle; ragged knee-length hide breeches; shaggy lower legs; big cloven hooves; hemp rope wound round the LEFT wrist (right side of the picture).
> Image 2 (Dwarf Lord) is only the standard for stance, framing and calm surfaces. Image 3 (Dwarf Infantry) is only the standard for photographed film-costume realism of cloth, wool and leather. Do not copy their bodies, faces, clothes or gear.
>
> CHANGES from image 1:
> - NO FLAIL, no chain, no weapon. Both hands are EMPTY, relaxed, half open, five-fingered, natural size, dark skin with short hair on the back.
> - Build: a heavy working bull, 2.10 m to the top of the skull, about 7 heads tall, thick neck, high shoulders, deep chest and a thick waist with some fat. Much less chest and stomach muscle definition than image 1: the coat of hair covers it. Not a bodybuilder. Straight human-like legs with the knees forward.
> - Remove completely the network of thin orange cracks, veins and wavy lines that image 1 has over skin, cloth, hide and hooves. Skin is covered by plain short coarse hair in soft clumps, with two or three old pale scars.
> - Coat: thick heavy worn felt, greyed medium blue (#2F5FA8, a little faded), a few heavy folds, soft brown mud stain near the hem, calm surface without pattern.
> - Wool band: dense matted undyed wool (#A89878), dirty, in big flat clumps, a simple thick shape easy to model, not neat little curls.
> - Breeches: thick raw hide (#7A5A3C), a few real folds, plain hand-sewn seam, no modern fly or pockets, a ragged hem with few big tears.
> - Horns: matt bone (#CDBF9F) with dark tips, thick. Hooves plain dark horn, scuffed and muddy.
> - Only the coat is blue. No iron, no rivets, no nose ring, no runes, no skulls, no glowing eyes, no tail.
>
> STRICT FRONT VIEW, camera at chest height, orthographic look, standing straight and symmetrical, head level, looking at the camera, hooves shoulder width apart, level and fully visible, arms hanging about 30 degrees away from the body with a clear white gap between arms and coat and between the legs. The figure with horns fills 88 percent of the frame height, clear margin on every side, nothing cut. Pure white background, no floor, no shadow, no text, one figure only, soft neutral even light. Serious, not cartoonish, not clean, not a toy.

### In-game prompt (not tried yet)

References in order: `concept/option-a/v001/in-game.png`, the new
`character-front.png`, `concept/option-a/v001/sheet.png`.

> Use the built-in image generation tool to EDIT image 1. Make one picture, save it here as in-game.png, and stop. If the tool refuses because of a usage limit, say so with the exact reset time and stop.
>
> Image 1 is the battle to edit. Image 2 is the final Minotaur: the standard for his body, face, coat, breeches, hooves and colours. Image 3 (three views) shows his back and his FLAIL.
>
> Keep the camera, ground, light, the two Dwarf Infantry, the skeletons and every position and pose. Change only the four Minotaurs:
> - Redraw each one as the Minotaur of image 2, same size as now, back as in image 3.
> - Every one holds the same FLAIL of image 3 in the RIGHT hand: short thick wooden grip, five big chain links, dark bronze ball as big as his muzzle with short blunt studs.
> - The one hitting a skeleton now holds a straight club: replace it with the flail, chain taut, ball striking the skeleton's ribs.
> - The left hand is empty, with rope round the wrist. No other weapons, no floating pieces.

## Review

Nothing to review yet.
