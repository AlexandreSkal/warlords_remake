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

- **No picture exists yet.** Option A was asked once on 2026-12-24 at 10:53;
  Codex refused it (429, image limit), open again at 19:02:40 the same day.
  B and C were not sent: the limit is of the account. Canva has no credits
  (T226); the Blender image tool costs money and Blender was closed.
- Done: the prompts, in `art/concepts/daemons/daemon/`. `option-prompt.txt`
  holds the rules of all three; `@OPTION@` is replaced by `option-<x>.txt`.

| Slot | Title for the Hub | Idea |
|---|---|---|
| `option-a` | Asa Pintada | Closest to WBC2: oxblood hide, no horns, bat wings with a broad blue band of war paint, blue kilt, brass mask on the belt, whip with a hooked blade |
| `option-b` | Ceifador Pálido | Lean, ash grey, long horns swept back, black vulture wings, long blue mantle, war scythe |
| `option-c` | Grilhão Partido | Heaviest: charcoal hide, ram's horns, short thick wings, iron collar and broken chains, blue sash and kilt, cleaver sword |

### Look proposed for the race (no `style.json` yet)

- An old people of the deep hot places, seen as living animals, not spirits.
  Scorched leather, black hammered iron, dull brass, bone, smoke-stained cloth.
- The Daemon is 2.60 m to the top of the skull, about 7.5 heads tall: rhinoceros
  hide, back muscles that could carry wings, legs with the knees forward.
- Team blue #2F5FA8 in big areas seen from above; leather #4A3226, iron
  #2E2C2B, brass #7A6233, bone #CDBF9F, soot #1F1B19.
- Avoid: flames, lava, glowing eyes, pentagrams, runes, skulls, gore, spikes.

### Open points for the owner, later

- The unit flies in WBC2; the prototype removed it (`content/balance/units/daemon.json`).
  The battle prompt shows one in low flight. Wings need bones outside the shared
  humanoid skeleton, and so do the whip of A and the chains of C.

### Next

0. **First rewrite the prompts** (T233, owner, 2026-12-24): they follow the old
   rule, three different ideas and WBC2 only as role and outline. Make
   `art/concepts/daemons/aade/wbc2-details.md` and the options Fiel, Nosso estilo
   and Moderna ("The three options" in `art/pipeline/README.md`). The ideas and
   titles of B and C above no longer apply.
1. For each option, in its own scratch folder: `infantry.png` (Dwarf Infantry
   `concept/character` v006 front), `lord.png` (Dwarf Lord v002 front),
   `wbc2.png` (reference sheet `common/daemon.png`), `battle.png` (Dwarf
   Berserker v002 `in-game.png`) and `prompt.txt`, then
   `codex exec --skip-git-repo-check -s workspace-write -i infantry.png -i lord.png -i wbc2.png -i battle.png -- - < prompt.txt`
2. Review each picture, add it with prompt, provider and verdict, title the
   slots, merge as review and stop.

## Review

Nothing to review yet.
