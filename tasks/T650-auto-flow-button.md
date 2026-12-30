---
id: T650
title: A Hub button that does everything from the concept to Unreal, with a reviewer agent
status: review
implementer: claude
reviewer: claude
branch: claude/T650-auto-flow-button
depends_on: []
area: [hub, infra]
scope: [hub/**, .claude/agents/art-reviewer.md, agents/profiles/claude-manual.md, art/pipeline/README.md, AGENTS.md, PROGRESS.md, tasks/T650-auto-flow-button.md]
validation: [unit, e2e]
critics: [critic-security, critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on: owner
owner_action: Press "Do everything" on one unit and look at what the reviewer approved
---

## Goal

Owner (chat, 2026-12-29): a button in the Hub that has every step finished by itself after the review of a reviewer agent, from
the concept to Unreal, with effects, audio and picture.

## Decisions

- One chat for the whole unit, not one for each stage: nothing in the Hub starts a chat by itself, and it survives a restart.
- The reviewer is a subagent started anew for each result, so it does not know the opinion of the maker.
- The press writes the permission into `art.json` (`auto`); `approve --by reviewer` needs it and a reason, kept on the version.
- It goes on from where the unit is. It runs alone on the unit. Units and buildings (all levels), not screens.
- Two failed new versions of the same thing stop it there. Each Tripo model once, again only after a refusal.
- The base prompt of a race stays the owner's: the run uses the draft and says so.

## Acceptance checks

- [x] Only a paired device starts it, and nothing else runs on the unit meanwhile.
- [x] Without the press, without a reason or on a hard failure the reviewer cannot approve.
- [x] The orders name only what is left, for each level of a building.
- [x] From the phone: press, follow, and read what the reviewer approved.
- [ ] A real unit goes from the concept to Unreal (the owner presses).

## Implementer report

2026-12-29. First red: `Cannot find module server/auto-run.js`. Then Hub: 397 unit tests pass; the browser suite ran whole with 239 passing
and one failing, the new test for a unit without art, which picked a race with nothing free; mended and run again with its file, both
pass. The orders were also built for every unit and building of the real content, without starting a chat. No real run was made: agents
do not press Flow buttons.

## Review

No independent critic ran.
