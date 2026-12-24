---
id: T246
title: Daemon final concept from option A
status: blocked
implementer: claude
reviewer: claude
branch: claude/T246-daemon-concept
depends_on: [T244]
area: [art]
scope: [content/art/daemons/aade/**, art/concepts/daemons/daemon/**, tasks/T246-daemon-concept.md, tasks/T244-daemon-flying.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: After 19:02 on 2026-12-24, answer "continue" in the chat of this run
---

## Goal

The owner picked option A, Asa Pintada (VA04, Hub button, 2026-12-24): refine it
into `concept/character`, strict front in full detail, with its in-game picture.

## Acceptance checks

- [ ] `concept/character` has `character-front.png` (2048 px, strict front,
      empty hands) and `in-game.png`, linked with
      `--from concept/option-a@v004`.
- [ ] Every part of `art/concepts/daemons/daemon/wbc2-details.md`, column
      "A Fiel", is there; no detail of VA04 is lost. The whip is in the battle
      picture only.
- [ ] All daemons of the battle are in the air (owner, T244).
- [ ] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner approves `concept/character`; then mark step `concept` and write
      `content/art/daemons/style.json` from it.

## Implementer report

- **No picture exists yet.** The front was asked once, 2026-12-24 at 13:54;
  Codex refused it (429, image limit), open again at 19:02:39 the same day.
  Antigravity is out until 2026-12-31, Canva has no credits (T226).
- No stand-in was made: VA02 to VA04 are already montages and a 3D study, and
  this picture is the source of all later steps, so it needs a real drawing.
- Done: the choice is committed and step `options` is marked for the owner.
- He always flies in the game, but the front is a neutral standing pose with
  open wings, the pipeline's rule for creatures (it is the source of the model).
  The flight is in the battle picture and later in the clips.
- Next, with `codex exec` in a scratch folder:
  1. `character-front-prompt.txt`; references in order: `option-a/v003/sheet.png`
     (the design of VA04, sharper), the WBC2 `daemon-portrait.png`, Dwarf
     Infantry `character/v006` front.
  2. Check against `wbc2-details.md`, clean the white, enlarge to 2048.
  3. `character-battle-prompt.txt`; references in order: `option-a/v004/in-game.png`,
     the new front, `option-a/v004/sheet.png`, the WBC2 `daemon.png`.
  4. Add both as one version, merge as review.

## Review

Nothing to review yet.
