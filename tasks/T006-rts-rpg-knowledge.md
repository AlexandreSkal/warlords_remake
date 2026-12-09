---
id: T006
title: RTS/RPG expert agent and knowledge base research
status: done
implementer: claude          # research; writes content, not code
reviewer: owner
branch: main
depends_on: []
area: [docs, gameplay]
scope: [content/knowledge/**, .claude/agents/rts-rpg-expert.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: false
---

## Goal

A `rts-rpg-expert` subagent exists, and a first knowledge base covers every
area that makes up an RTS with RPG elements: good practices, lessons from
reference games (Age of Empires and others), risks, and open questions for
Warlords. Pages appear in the Hub once T005 is merged.

## Decisions (owner, 2026-12-08)

- Area list below; 1–2 screens per area in the first pass, deeper on
  request. Pages in English. Location `content/knowledge/<id>.md`.
- Reference games teach mechanics and architecture only; no names, art or
  text from them enter Warlords design content.

## Areas (id: title — group)

Design: `vision-pillars`, `core-loop`, `factions-asymmetry`
Systems: `economy-resources`, `buildings-tech-tree`, `units-combat`,
`heroes-progression` (XP, levels, skills, items), `magic`
World: `maps-world-campaign`, `fog-of-war`
AI and movement: `ai-strategic-tactical`, `pathfinding-group-movement`
Player experience: `rts-ui-ux`, `audio`
Engineering: `simulation-architecture` (ECS, fixed timestep, determinism),
`multiplayer-lockstep-replays`, `performance`, `tools-editor-modding`,
`testing-qa`
Content and production: `art-animation-pipeline` (Blender),
`balancing-data-telemetry`, `production-scope-milestones`

## Page format

Front matter (`title`, `area`, `order`, `status: draft`), then sections:
Summary · Good practices · Lessons from reference games · Common risks ·
Open questions for Warlords · Sources (links).

## Work

1. Write `.claude/agents/rts-rpg-expert.md`.
2. Research in parallel subagents (one per group), each returning pages in
   the format above with sources.
3. Review for consistency, write the pages, commit.

## Acceptance checks

- [ ] Every area has a page with at least 3 sources.
- [ ] `multiplayer-lockstep-replays` and `simulation-architecture` cover
      the Age of Empires lockstep lessons.
- [ ] Each page ends with open questions specific to Warlords.

## Report

2026-12-08 (Claude): `rts-rpg-expert` agent added; 22 draft pages in
`content/knowledge/` (5-10 sources each), researched by 4 parallel
subagents and spot-checked. Known gaps:
- Some sources were read only as search summaries (members-only GDC
  talks, a few press pages); pages say so where it matters.
- `units-combat.md` cites a player forum for WBC2 armor rules; our own
  code-level findings in `reverse-engineering/notes/combat.md` are more
  reliable and should be linked in a second pass.
Pages show in the Hub after T005.
