---
id: T589
title: Sounds of attacks, those of WBC2
status: review
implementer: claude
reviewer: claude
branch: claude/T589-attack-sounds
depends_on: [T584]
area: [gameplay]
scope: [unreal/**, content/effects/attack-sounds.json, reverse-engineering/notes/**, tasks/T589-attack-sounds.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Watch a battle, set Attacks in the panel of F9 to your taste, and say which sound tires or does not fit.
---

## Goal

The owner (2026-12-27): make the sounds of attacks, starting with those of Warlords 2.

## Requirements

1. Each unit and tower sounds as in WBC2: by its weapon, by what it strikes, and by the missile that arrives.
2. A slider "Attacks" in the panel of F9.
3. A large battle stays pleasant: no distortion, no hundred copies of one sound, music and voices still heard.
4. What the player cannot see is not heard.

## Implementer report

- The rule was read from the code of WBC2 (`reverse-engineering/notes/sounds.md`, "Sounds of a fight"); the numbers
  of all 144 units are in `content/effects/attack-sounds.json`.
- `Game/Sound/WarClash` listens to blows and strikes. At most 24 sounds at once, the same one not twice within
  0.07 s, each a little higher or lower, softer when many sound and when far from the view, from its side of the screen.
- The 35 recordings are brought to one loudness, measured without deep bass, as a television gives them.
- Attacks stand at 50, so they can be made louder.
- Ours, not of WBC2: towers sound as a bow, the mortar as fire, and only the rampart and its gate (T578) count as wood;
  how WBC2 marks a wooden building was not found.
- Not made: sounds of deaths and of buildings.

## Acceptance checks

- [x] `Sound.Attack.Fight` and `Sound.Attack.Crowd` failed with the sounds switched off, and pass now; `Whose`, `Fog`.
- [x] Recorded, 100 against 100 and 500 against 500 with music and voices: no sample cut, peaks 0.47 and 0.46.
  The fight alone is near -31 dB, as the music; the large one near -26 with it.
- [x] Picture of the panel with six sliders, `~/Projects/warlords-media/tests/t589/`.
- [ ] Heard by the owner. No agent can hear.

## Review

Own review only; no independent critic ran.
