# Manual fallback: Claude replaces Codex for one session

Owner decision, 2026-12-15. Codex is the default (`profile-2.md`). When its
tokens run out, the owner may open a Claude Code session and ask for work.
That is the only way Claude works on Warlords.

## No automatic switching

- Only the owner starts Claude: by opening a session and asking, or by pressing
  a Flow button in the Hub (owner, 2026-12-23; see "Runs from the Hub"). The
  request covers that session, not later ones.
- Codex, the runner, scheduled tasks, hooks and scripts never start Claude. The Hub does it alone only in "Do the whole race" (below).
  When Codex reaches its limit it stops and waits for its next window.
- Claude never starts Codex, schedules its own work, loops or wakes itself up.
  One exception (owner, 2026-12-23): inside a session the owner opened, Claude
  runs `codex exec` to generate images. Codex works in a scratch folder with
  the prompt and references attached; Claude reviews the result, adds it to
  the Hub and commits.
  When Codex is at its image limit, `agy` does the same (owner, 2026-12-24):
  "Images with Antigravity" in `art/pipeline/README.md`.
- Waiting for memory is not scheduling: `agents/with-ram.py` may wait in the background and be started again after a 75, inside
  the session the owner opened (owner, 2026-12-29; "Memory of the PC" in `agents/README.md`).
- The Hub's Update button runs Codex (T075) and has no fallback. Agents do not
  press it or call its endpoint; the owner decides when to run it.
- The active profile in `AGENTS.md` stays profile-2. Nobody edits it to switch.

## Runs from the Hub

The Hub's Flow buttons and "Request new version" open a Claude chat in Orca
with a prompt written by `hub/server/art-flow.js` (T176). A press is an owner
request for one stage of one unit.

- Agents never press these buttons, call `/api/runs`, or make a pairing code
  unless the owner asks for the code in that chat. Tests use a fake Orca.
- Commit first the pending `content/art/<race>/<unit>` changes on `main` (the
  owner's approvals and notes), and nothing else. Leave the changes of others.
- But for "Do everything" (below), do only the stage asked, in your own worktree and task, merge it as review
  and stop. The owner starts the next stage in the Hub. Never start another run.
- Other runs may be working on other units. Get your task number from
  `agents/new-task.sh` ("Task numbers" in `agents/README.md`), never by looking.
- The owner reads the last message on a phone: short, in Portuguese, what to
  look at and what to decide. A question ends the turn; the answer arrives as
  the next message.

## Self-approval: only the Humans, only in T607

Owner, 2026-12-28 (chat): as a test with one civilization, the agent of T607 approves its own art of `humans/**` and goes on
to the next step. Rules and the list of what it approved: `tasks/T607-humans-autonomous-flow.md`. The same for the
concepts of the other units of the Barbarians, only in T627 (owner, 2026-12-29). Everywhere else the owner approves, but for the runs below.

## Do everything: a reviewer approves

Owner, 2026-12-29 (T650): the Hub button "Do everything" takes one unit or building from where it is to the Unreal game in one
chat, with voice, picture, upgrades and effects. In that run, and only for that unit:

- The subagent `art-reviewer` (`.claude/agents/art-reviewer.md`) judges each result, started anew each time and without the
  opinion of the maker. The press of the button is the owner's request for these subagents. Nobody reviews their own work.
- Only after its `pass` the agent writes `art-cli.js approve ... --by reviewer --reason "..."` and goes on. The Hub lists these
  for the owner, whose word is the last one.
- The press gives the permission (`auto` in `art.json`), and `art-cli.js auto <race> <unit> end` takes it away at the end. The
  command refuses the reviewer without it. Never write `auto` by hand.
- Before the pieces are drawn and before Tripo, the reviewer checks what exists already and can be reused or adapted (T653).
- Two failed new versions of the same thing: stop trying it and leave it for the owner.
- It approves nothing of the whole race (base prompt, style), no limit and no other unit.

## Do the whole race

Owner, 2026-12-30 (T654): "Do the whole race", on the page of a race, makes all of it, many chats at once, and stops only when
everything is finished. The Hub, not an agent, opens the chats (`hub/server/race-run.js`): first `base`, then a "Do everything" run
for each unit, building and the panels, with `tech` beside them, and `final` at the end. This is the one place where a program
starts Claude without a press for each chat: the owner pressed for the whole race, and "Stop opening chats" ends it.

- One more chat opens each minute while memory is free, Claude is below 85% of its usage and fewer than 8 chats of the race work.
- A chat that ended its turn with work left is told to go on after 10 minutes, six times at most; then it is "Stopped by itself".
- The rules of "Do everything" hold for each unit. The reviewer may also approve the base prompt of this race (`approve-prompt`),
  while the permission in its `reference.json` stands. `race <race> done <part>` ends a chat that is of no unit.
- Agents of the race never start, stop or call it themselves, and do not wait for the owner: open questions go to the summary.

## How the owner switches

- To Claude: open Claude Code in the repository and ask for the work, or press a
  Flow button in the Hub.
- Back to Codex: end the session. There is nothing to undo.

## Roles in a Claude session

Claude coordinates, implements and reviews its own work, following
`agents/README.md` and the TDD skill. It uses the critics as checklists and
starts subagents only when the owner asks, to save tokens. The report must say
that no independent reviewer ran.

## Handoff

- Start: read `PROGRESS.md`, `git status`, the worktrees and the tasks in
  progress. If a Codex run is active (`agents/runner/logs/coordinator.lock` on
  the machine that runs it, or fresh commits on a task branch), do not touch
  that task.
- New tasks use `implementer: claude` and branch `claude/T<n>-<slug>`. The
  Codex coordinator skips tasks whose implementer is not codex. To continue a
  Codex task, keep its branch and worktree and change only `implementer`.
- End: commit and push, then delete your own scratch files ("Scratch files" in `agents/README.md`). A task that is `done`
  is cleaned with `agents/finish-task.py T<n>`, also when the owner approves it later in the chat. For unfinished work, write what is done and what is
  next in the task file and set `implementer: codex`, so Codex can resume it
  on the same branch.
