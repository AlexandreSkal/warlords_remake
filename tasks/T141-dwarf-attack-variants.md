---
id: T141
title: More attack animations for Dwarf Infantry, to mix in a fight
status: review
implementer: claude
reviewer: claude
branch: claude/T141-dwarf-attack-variants
depends_on: [T137, T140]
area: [art]
scope: [art/models/dwarves/**, art/pipeline/README.md, content/art/dwarves/dwarf-infantry/**, tasks/T141-dwarf-attack-variants.md, PROGRESS.md]
validation: [unit, manual]
critics: [critic-gameplay, game-critic]
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

Owner request (2026-12-22): new attack animations made in Blender with
different movement, so that mixing them makes a fight look dynamic.

## Requirements

1. Four new actions beside `Attack` (overhead chop), each with its own body
   movement:
   - `AttackDiagonal`: step forward, cut from high right to low left.
   - `AttackBackhand`: coil to the left, sweep out to the right.
   - `AttackLeap`: crouch, hop, and slam the axe down on landing.
   - `AttackShieldBash`: step in and punch with the shield.
2. Interchangeable: same frames (1-29) and hit frame (14) as `Attack`, and
   each starts and ends on Idle frame 1. Any order plays without a pop, and
   the choice of clip never changes combat timing.
3. `clips.json` lists the set (`sets.melee`, clip and weight) for the engine
   to draw from.
4. Physical: the blade leads the cut, the wrist bends no more than 65°, feet
   on the ground do not slide, the T137 grip holds, and axe and shield do not
   cut the body or each other. Checked by `verify.py`.
5. Previews per clip and tier, a contact sheet per clip and one video with
   all five attacks in a row. Hub: one animation slot per clip and the mix,
   left in review.

## Acceptance checks

- [x] New checks fail before and pass after; all older checks pass.
- [x] Contact sheets and videos inspected.

## Implementer report

- `make_attack_variants.py` keys the four actions; `build_assembly.py` runs it,
  so the model still rebuilds from sources. `Attack` renders as before.
- `verify.py`: 143 → 265 checks, 0 failures on the full rebuild. The variant
  checks failed first because the actions did not exist. A later check for
  joint jumps failed on the diagonal (32° in one frame) and the leap (86°, the
  elbow flipped as the hand passed the shoulder); both motions were re-keyed.
- Inspected: contact sheets, larger frames of the diagonal and leap, and frames
  sampled from the five-attack video and the leap in tier 2.
- Hub: `animation/attack-diagonal`, `attack-backhand`, `attack-leap`,
  `attack-shield-bash`, `attack-mix` v001 and `rig/body` v004, all in review.
  Hub unit 183/183, browser 154/154.
- Not done: no engine draws from `sets.melee` yet. T134 must re-export the
  dwarf to get the new actions; `sets` in `clips.json` is not an action, so
  code that loops over the file must skip it.

## Review

No independent reviewer ran. Waiting for the owner to approve the merge.
