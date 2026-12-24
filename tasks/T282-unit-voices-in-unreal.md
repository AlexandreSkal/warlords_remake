---
id: T282
title: Play the unit voices in Unreal
status: review
implementer: claude
reviewer: codex
branch: claude/T282-unreal-voices
depends_on: [T267]
area: [gameplay, art]
scope: [unreal/**, content/mechanics/unit-voice.json, content/knowledge/audio.md, art/pipeline/voice/README.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Play a match and listen: select, order, train
---

## Goal

The player's own units speak their lines (T267) in the Unreal match (owner,
2026-12-24: "Pode começar, coloca as falas para tocar no Unreal").

## Requirements

1. A selection and an order are answered by one unit: the hero, else the most
   common type. Enemy units, buildings and an empty selection say nothing.
2. Drawn by the weights of WBC2, never the same line twice in a row.
3. One voice at a time. An order cuts a selection line; nothing else cuts.
4. A trained unit says "ready"; a last blow and a conversion by the hero have
   their line.
5. Only sound on the player's own screen: no rule, no die of the match, no
   network.
6. The lines come from the Hub's slot `voice/lines`: the approved version, else
   the newest. `Content/` is not in git, so a script imports them.

## Acceptance checks

- [x] `Warlords.Game.Voice` fails before the code and passes after.
- [x] All of `Warlords` passes.
- [x] In a running match with true clicks, the sound of the game was recorded
      and holds the lines.

## Implementer report

- `Game/Voice/WarVoices.*` (rules, loading, playing), `WarVoicesTest.cpp`; new
  news of the controller: `OnPicked`, `OnAsked`; `AWarScreen` connects them.
- `Voice.Answer`, `Voice.Draw`, `Voice.News` failed with the empty class (no line
  was said) and pass now; all of `Warlords.Game` and `Warlords.RTS` pass.
- `import_voices.py`: 92 lines of ten units; the second run changed nothing.
- `check_voices.sh`: three matches recorded, 20 lines said, 20 found; it fails on
  silence and on the recording of another match. On a busy computer the sound
  stuttered once, by 43 ms.
- After the merge `Record.Match` (T279) failed once in four full runs: the test
  read a unit that memory clean-up had taken. Also on `main` with
  `gc.TimeBetweenPurgingPendingKillGarbage 3`; the test is corrected here.
- Open: how it sounds is for the owner. The meaning of `build` and `cant-build`
  in WBC2 was not read from its code, so they are not played.

## Review
