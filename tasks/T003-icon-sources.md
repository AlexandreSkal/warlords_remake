---
id: T003
title: Find icon sources for items, spells, hero abilities and skills
status: retired
implementer: claude          # research / RE task, runs on pc-gamer
reviewer: owner
branch: main               # notes only
depends_on: []
area: [data]
scope: [reverse-engineering/notes/sprites.md, tasks/**]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: false
---

## Goal

Know which game graphics show items, individual spells, hero abilities and
hero skills, and how each record maps to a cell. Output is a mapping table
in `reverse-engineering/notes/sprites.md` that T004 implements.

## Context

- Hub tables with no icons today: items (24), hero abilities (116), hero
  skills (10); spells only show their school icon.
- Candidate sheets in `extracted/xcr/GlobalPict/`:
  - `IconList.BMP` 2560×96: 80 columns × 3 rows of 32×32 command/spell
    icons (normal, highlighted, disabled), no mapping known.
  - `SkillIcons.bmp` 340×174: mixed sheet, includes small item-type and
    skill icons.
  - `Powerups<Race>.bmp` 2700×180 (90×90 cells): building improvement art,
    not items. Useful for building `improvements` instead.
  - `SpellButtons*.bmp`, `SpecButtons*.bmp`: empty button frames, no icons.
- A web search found no published WBC2 item icon set. Outside images may
  be used only if they match the format and resolution of the game's own
  icons (owner's rule).

## Work

1. Find in the executable (Ghidra/REA) how `IconList.BMP` and
   `SkillIcons.bmp` cells are indexed for spells, items, abilities, skills.
2. Write the mapping (record → sheet, cell rectangle) in `sprites.md`,
   stating confidence and evidence (function addresses).
3. Create T004 for Codex with the confirmed mapping, or close this task
   with "no source" for the kinds that have none.

## Report

2026-12-08 (Claude): partial. Findings in `notes/sprites.md`.
- Items: no icons in the game (text-only). Closed as "no source".
- Hero attributes / skill / stat icons: in `SkillIcons.bmp` via 7 `IM_*`
  images; rect decoding of `War4Int.xci` records still needed.
- Spells / commands: `IconList.BMP`, index chosen in code; mapping
  needs Ghidra work on the draw call that uses bitmap 183.
- Building improvements: `Powerups<Race>.bmp` cells (candidate).
Next: decode `IM_*` rects, then Ghidra for IconList; then write T004.

## Retired (2026-12-14)

Owner asked to retire open tasks and prioritise the Hub and Game structure
redesign (T040-T045). Reason: Needs Claude + Ghidra; Claude is not used under profile-2. Reopen as a new task if icons are still missing.
