---
id: T232
title: Three Daemon options and a proposed look for the race
status: blocked
implementer: claude
reviewer: claude
branch: claude/T232-daemon-options
depends_on: [T159]
area: [art]
scope: [content/art/daemons/aade/**, art/concepts/daemons/daemon/**, tasks/T232-daemon-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: After 19:02 on 2026-12-24 (Codex image limit), answer "continue" in the chat of this run
---

## Goal

Owner request from the Hub Flow (2026-12-24): three clearly different ideas of
the Daemon (WBC2 AADE, elite winged monster, slashing), for the owner to pick
one. Daemons have no style yet, so the options also propose their look.

## Acceptance checks

- [ ] `concept/option-a`, `-b`, `-c`, each with `sheet.png` and `in-game.png`
      and a title, in the main Hub, in review.
- [ ] Each battle picture shows the Dwarf Infantry to compare the size.
- [ ] `node hub/server/art-cli.js validate` reports no problems.

## Implementer report

- Prompts rewritten for the fixed roles of T233: `wbc2-details.md` (parts of the
  original), `sheet-prompt.txt`, `in-game-prompt.txt` and `option-<x>.txt` in
  `art/concepts/daemons/daemon/`. The ideas of the old rule were dropped.
- The owner asked for Nano Banana (2026-12-24): drawn with Antigravity.

| Slot | Title | State |
|---|---|---|
| `option-a` | Fiel: Asa Pintada (VA01) | `sheet.png` in the Hub, `soft_fail`; no battle |
| `option-b` | Nosso estilo | nothing yet |
| `option-c` | Moderna: Corrente Negra (VC01) | `sheet.png` in the Hub, `soft_fail`; no battle |

- **Blocked again**: Antigravity answered 429 at about 12:45, "quota will reset
  after 166h", so 2026-12-31. Its image quota is separate from the one
  `agy usage` shows (48 % left). It redraws by itself: two requests made four
  pictures. The prompts now ask for one only. Codex is back at 19:02.

### Look proposed for the race (no `style.json` yet)

- An old people of the deep hot places, seen as living animals, not spirits.
  Scorched leather, black hammered iron, dull brass, bone, smoke-stained cloth.
- (A keeps the bright red of WBC2; this look is for B.) The Daemon is 2.60 m to the top of the skull, about 7.5 heads tall: rhinoceros
  hide, back muscles that could carry wings, legs with the knees forward.
- Team blue #2F5FA8 in big areas seen from above; leather #4A3226, iron
  #2E2C2B, brass #7A6233, bone #CDBF9F, soot #1F1B19.
- Avoid: flames, lava, glowing eyes, pentagrams, runes, skulls, gore, spikes.

### Open points for the owner, later

- The unit flies in WBC2; the prototype removed it (`content/balance/units/daemon.json`).
  The battle prompt shows one in low flight. Wings need bones outside the shared
  humanoid skeleton, and so do the whip of A and the chains of C.

### Next

1. With Codex after 19:02. In a scratch folder: `portrait.png` and `frames.png`
   (left and right part of the reference sheet `common/daemon.png`, enlarged),
   `infantry.png` (Dwarf Infantry v006 front), `battle.png` (Minotaur
   `option-b` v001 `in-game.png`). Fill `@D@`, `@OPTION@` and `@WEAPON@`, and
   leave out the sentence about the image-generator subagent.
2. Sheet of B, then the battle of A, B and C, each with its own sheet.
   `add --version v001` puts the battle beside the sheet. If the limit allows,
   redo the sheets of A and C as v002 with the faults in their verdicts fixed.
3. Check against `wbc2-details.md`, merge as review and stop.

Since T239 the design of A to follow is VA02 (`option-a` v002, bigger wings, approved; VA03 is the same with a battle montage): use its
sheet for the battle of A, and redo A from it, not from v001. In `sheet-prompt.txt`
leave out "narrow enough for three views to fit" for A: the wings need a wide picture.

## Review

Nothing to review yet.
