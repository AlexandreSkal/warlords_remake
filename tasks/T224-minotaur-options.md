---
id: T224
title: Three Minotaur options and a proposed look for the race
status: done
implementer: claude
reviewer: claude
branch: claude/T224-minotaur-options
depends_on: [T159]
area: [art]
scope: [content/art/minotaurs/minotaur/**, tasks/T224-minotaur-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

Owner request from the Hub Flow (2026-12-24): three clearly different ideas of
the Minotaur (WBC2 AMIX, crushing infantry), for the owner to pick one. It is
the first unit of the race, so the options also propose its look.

## Acceptance checks

- [x] `concept/option-a`, `-b`, `-c`, each with `sheet.png` and `in-game.png`
      and a title, in the main Hub, in review.
- [x] Each battle picture shows the Dwarf Infantry to compare the size.
- [ ] The battle pictures of A and C match their sheets (blocked, see below).
- [x] `node hub/server/art-cli.js validate` reports no problems.

## Implementer report

- Options by `codex exec`, one run each, with the Dwarf Infantry and the Dwarf
  Lord (realism only), the WBC2 sheet and an approved battle as references.
- A, Corrente e Lã (VA01): closest to WBC2, open blue coat edged with raw wool,
  flail. B, Canga Partida (VB01): long level horns, red shaggy coat, blue kilt,
  half an ox yoke as a two-handed club. C, Testa de Bronze (VC01): bison hump,
  bronze brow plate, blue cloak, stone maul.
- Opinion: B. The long horns and the yoke are his own from far above, he has no
  chain to animate, and he looks like a common soldier. C looks like a leader,
  close to what the Minotaur King will need.
- **Not fixed**: in the battle of A the minotaur who hits holds a club, not the
  flail; in the battle of C the charging one has no weapon and one dwarf has a
  poleaxe. Both edits were tried once and refused: Codex image limit reached,
  it opens again on 2026-12-24 at 19:02. Verdict `soft_fail` on both. The
  sheets are right. Only the picked option needs its battle made again, which
  the concept step does anyway.
- For the final concept: remove the thin wavy pattern on cloth and hide; less
  chest muscle in A.

### Look proposed for the race (no `style.json` yet)

It is written from the first approved unit (`art/pipeline/README.md`, section 1).
Used in all three options:

- Proud herding people of dry highlands. All they own comes from the herd and
  the hills: raw hide, thick wool, horn, bone, rope, rough wood, a little old
  dark bronze. No iron plates, mail or rivets: that is the dwarves.
- 2.10 m to the top of the skull, horns above, about 7 heads tall. Real bull's
  head of natural size, thick neck, high shoulder hump, short coarse hair on the
  whole body, thick waist, not a bodybuilder.
- Human arms and five-fingered hands; straight legs with the knees forward, so
  the shared humanoid skeleton can serve; cloven hooves (WBC2 has human feet on
  this unit and hooves on the King). No tail.
- Blue #2F5FA8 on one large cloth; raw hide #7A5A3C, undyed wool #A89878, old
  bronze #6E5A34, bone #CDBF9F, dark wood.
- Avoid: skulls, runes, nose ring, glowing eyes, shiny metal, cartoon looks.

Sheet and battle rules in the prompts: three views (front, front and back at 38
degrees) on white; four Minotaurs, two Dwarf Infantry (1.40 m) and seven
skeletons (1.70 m) in the approved battle ground and camera.

- Next, after the choice: mark `options`, write `content/art/minotaurs/style.json`
  and make `concept/character`, strict front, empty hands.

## Review

The owner picked option A, Corrente e Lã (VA01), on 2026-12-24; T225 follows.
Self-review by Claude; no independent reviewer ran.
