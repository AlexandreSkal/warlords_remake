---
id: T654
title: A Hub button that makes a whole race, many chats at once
status: review
implementer: claude
reviewer: claude
branch: claude/T654-whole-race-button
depends_on: [T650, T652, T653]
area: [hub, infra]
scope: [hub/**, agents/profiles/claude-manual.md, AGENTS.md, PROGRESS.md, tasks/T654-whole-race-button.md]
validation: [unit, e2e]
critics: [critic-security, critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on: owner
owner_action: Press "Do the whole race" on the page of the Daemons
---

## Goal

Owner (chat, 2026-12-30): a button that starts the flow of everything for a whole race, for example the Daemons: base, units,
buildings and tech tree, in parallel as far as Tripo and the PC allow, and that stops only when all is finished.

## Decisions

- The Hub holds the queue, not a chat: it costs no tokens, survives a restart and never forgets an item.
- Order: base prompt and style, then the Keep, then what others are made from, then the rest. The other buildings wait for the
  approved concept of the Keep. The tech tree goes beside the art.
- Room: memory (`agents/with-ram.py`), Claude usage (`usage_guard.py`, 85%), 8 chats, and two places left for the owner. Tripo
  cannot be asked from the Hub: each chat makes one model at a time and waits when Tripo is busy.
- A chat that gives up leaves its item for the owner and the race goes on; a new press tries those again.
- The reviewer may approve the base prompt of this race, because the owner does not want it to stop.

## Acceptance checks

- [x] Base first, then in parallel up to the limit, the last look at the end, then nothing more.
- [x] No room: nothing opens, and the page says why. Restart: goes on. Stop: opens nothing more.
- [x] Cut off half way: told to go on. Gave up: left for the owner.
- [ ] A real race (the owner presses).

## Implementer report

First red: the module was missing. The queue is tested with a race of paper and a clock of its own, and once through the Hub with
a fake Orca. The items of the Daemons were read from the real content without starting a chat. On the tree with `main` merged in: 413 unit tests and 244 browser tests, all passed. The menu test failed at times before that: `art-picture.spec.js` left a sheet without a race in the shared fixture folder; fixed here.

## Review

No independent critic ran.
