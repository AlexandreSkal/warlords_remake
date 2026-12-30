# Multi-agent workflow

How work is split between agents. Who does what is set by the active
profile (`agents/profiles/`, named in `AGENTS.md`). This file describes the
flow, which is the same for every profile. Codex is the default. The owner
can open a Claude session by hand (`profiles/claude-manual.md`); nothing
switches between agents automatically.

## Task files

One file per task in `tasks/`, named `T<number>-<slug>.md`, from
`tasks/TEMPLATE.md`. The file is the contract between coordinator,
implementer and reviewer. Status lives in its front matter:

`todo` → `in-progress` → `review` → (`changes` → `in-progress` →) `done`

`blocked` is used when a dependency or an owner decision is missing.
`retired` closes a task that will not be done (owner decision); the file
keeps a `## Retired` note with the reason. The coordinator never picks it.

## Visibility

Task files are served on the LAN by the Hub task board without sign-in.
Never put secrets, tokens, passwords or one-time codes in them.

## Flow

1. **Plan.** The coordinator reserves the number ("Task numbers") and writes the task file: goal, file scope,
   acceptance checks, dependencies. It commits it on `main`.
2. **Dispatch.** The coordinator starts the implementer on branch
   `<implementer>/T<n>-<slug>` in its own worktree, with the task file as
   the prompt. Status → `in-progress`.
3. **Implement.** Test first (`tdd` skill), then code. The implementer
   commits on the branch, pushes it, and appends a report to the task file
   (changed files, failing then passing test output, blockers).
   Status → `review`.
4. **Review.** The reviewer checks out the branch on `pc-gamer`, runs all
   tests, regenerates data if the task touches extractors, and starts the
   critic on the diff. Findings go into the task file under `## Review`.
5. **Close.** No blocking findings → merge into `main` with `--no-ff`,
   update `PROGRESS.md` in the merge commit, status → `done`, push, then
   `agents/finish-task.py T<n>` ("When a task is done"). Otherwise
   status → `changes` and back to step 3.

## Validation and critics

Front matter fields (see `tasks/TEMPLATE.md`) drive review:

- `validation`: `unit` → test suites (`npm test` in `hub/`,
  `python3 -m unittest` in `reverse-engineering/scripts/`); `e2e` →
  `npm run test:e2e` in `hub/` (Playwright, headless); `manual` → the
  reviewer describes the check and its result.
- `critics`: role files in `.claude/agents/`. Under profile-2 the Codex
  reviewer uses them as checklists; under profile-1 they run as Claude
  subagents:

  | Area | Critic |
  |---|---|
  | simulation, engine, multiplayer | `critic-architecture` |
  | gameplay, balance, design content | `critic-gameplay` |
  | Hub or game UI | `critic-ui` |
  | extractors, reference and design data | `critic-data` |
  | Hub input, agents, runner, secrets | `critic-security` |
  | anything else | `game-critic` |

- A `blocking` finding or a red gate sends the task to `changes` and
  increments `attempts`. Past `max_attempts` the task is `blocked`.
- `needs_owner_approval: true` stops before merge, even when green.

## Parallel work

- Tasks can run at the same time when neither depends on the other and
  their file scopes do not overlap. The coordinator checks this when
  dispatching.
- Each running task has its own worktree and its own implementer session.
- A file belongs to one open task at a time. If two tasks need the same
  file, the second one lists the first under `depends_on`.
- Merges happen one at a time; the reviewer rebases the next branch if
  needed before merging.

## Task numbers

`agents/new-task.sh <claude|codex> <slug>` reserves the next number and creates the branch and the worktree
`../warlords-T<n>`; it prints the three in one line (T549). Never pick a number by looking: on 2026-12-27 two sessions took
the same one four times and mixed their files.

- `--no-worktree` reserves only the number, for a task file whose work comes later. Whoever does that work creates branch
  and worktree with `agents/add-worktree.sh`, with the number of the file.
- If the command fails, or `add-worktree.sh` does, stop: never go on in a folder that exists. It belongs to another session.
  Before the first commit, check that `git branch --show-current` is your branch.
- A number is never used again; gaps are fine. The reservations are in `.git/warlords-tasks/reserved` of the primary checkout.
- It works for the sessions of `pc-gamer`. Another clone sees only what was pushed.
- Tests: `cd agents && python3 -m unittest test_new_task`.

## When a task is done

Every finished task takes its leftovers with it (owner, 2026-12-30; T660). A worktree is 7 to 18 GB. As soon as the task is
`done` on `main`, merged and pushed, whoever closed it runs, from the primary checkout:

    agents/finish-task.py T<n>            removes ../warlords-T<n>, the local branch and ~/.cache/warlords-T<n>
    agents/finish-task.py T<n> --check    only says what would go
    agents/finish-task.py --done          the same for every worktree whose task is done

- **Only `done` or `retired`.** A task in `review` keeps its worktree, because the owner may ask for changes. When the owner
  approves, set `done`, commit, push and clean in the same turn. `--review` cleans one in review when the owner asks for it:
  the branch stays, and `agents/add-worktree.sh ../warlords-T<n> <branch>` brings the folder back.
- It deletes nothing when work is not committed, merged or pushed, when a process works in the folder, or when an ignored file
  (`Content/`, `SourceArt/`) exists only there. It says why: solve that, never delete the folder by hand or with `--force`.
- Scratch with a `.blend`, `.glb` or `.fbx` that is not in `~/Projects/warlords-media/` stays. Copy what is worth keeping
  there, then run it again with `--scratch-checked`.
- It never touches `warlords-media/`, the branch on GitHub, or `/tmp`: scratch there follows "Scratch files".
- It compares ignored files by name, not by content: import into the primary checkout before closing the task.
- Tests: `cd agents && python3 -m unittest test_finish_task`.

## Worktrees that take no space

`agents/add-worktree.sh <folder> <branch or commit>` makes a worktree that shares its files with the primary checkout (btrfs
clone): 25 MB instead of 8.5 GB, measured on 2026-12-30 (T661). `new-task.sh` uses it. **Never use `git worktree add` by hand**,
and never put a worktree in `/tmp`: that is memory and cannot share. The files are not links: a change in one side never
reaches the other. Copy `Content/` and `SourceArt/` of Unreal the same way, `cp -a --reflink=always`.

## Backup of the media

`~/Projects/warlords-media/` is not in git. The systemd user timer `warlords-backup` (units in `runner/systemd/`) runs
`agents/backup-media.sh` every day at 13:00, or when the PC is on again, and copies it to the second disk (T661):
`~/Roms/warlords-backup/current`, with what was replaced or deleted in `changed/<date>/`. `last-ok` there says when the last
good copy ended. To bring a file back, copy it from there. It is one PC: it does not help when the PC is lost.
`warlords-media/rescued-2026-12-30/` holds what was worth keeping of 189 old scratch folders, under their old names: look there
when an old task names a file in `~/.cache/warlords-T<n>/`.

## Memory of the PC

The PC has 31 GB for the owner's game and every session. On 2026-12-29 it ran out and Linux killed Unreal four times in 15
minutes. So nobody, Claude or Codex, starts heavy work without the memory it is expected to need (owner, 2026-12-29; T652):

    agents/with-ram.py blender -- blender -b ... -P make_clips.py     a job by name
    agents/with-ram.py 6 -- <command>                                 or its GB
    agents/with-ram.py unreal --check                                 only asks; 0 there is room, 75 there is not

1. **Heavy** is Blender, Unreal, C++ builds, bakes, Ghidra and anything expected to take 2 GB or more. The scripts of
   `unreal/scripts/` that start Unreal ask by themselves; everything else, Blender above all, is started through the command.
   Before opening something it cannot hold, such as a GUI program, use `--check`.
2. **With room it runs at once. Without, it waits**, looking every 15 seconds for 20 minutes, then ends with 75 and has run
   nothing. Run it in the background, with a time limit that counts these 20 minutes.
3. **After a 75, try again in 20 minutes**: start the same command again in the background and do light work meanwhile. After the
   third 75 (an hour) stop, write in the task file what is left to run, and tell the owner.
4. Never close or kill the work of others to make room, never set `WARLORDS_RAM_HELD` by hand and never give a lower number
   to get in.

It counts what others reserved and do not use yet, so two sessions do not take the same memory, and keeps 2 GB free. The
estimates are `JOBS` in the script. Each run writes its real peak to `~/.cache/warlords-ram/peaks.tsv`: when it is far from the
estimate, correct `JOBS`. `WARLORDS_RAM=<job or GB>` before a script of Unreal changes its estimate, for a job known to be
larger or smaller. `build_and_test.sh` with `Warlords` or `Warlords.Game` includes `Hud.Screen.Upgrade` and asks for 22 GB;
when they are never free, run the other tests in parts and say that this one did not run. The windows the owner opens to play
(`play_match.sh`, `play_battle.sh` without `--`) do not wait. Tests: `cd agents && python3 -m unittest test_with_ram`.

## Scratch files

`/tmp` is 16 GB of memory shared by every session. On 2026-12-27 old sessions filled it and the work of others stopped
(T542). So every session, Claude or Codex, deletes its own scratch files when it ends (owner, 2026-12-27; T545):

1. **Keep first.** What the Hub, a README or a next step needs goes to the Hub or to `~/Projects/warlords-media/`: the
   editable `.blend` of the clips too, not only the exports.
2. **Delete after the merge and the push**, before the last message. If the work stops halfway or waits for the owner's
   answer, keep what the next message needs and write its path in the task file.
3. **Only what this session made**: the contents of its own scratch folder and other temporary folders it created, by
   their full path. Never the folder of another session, even an old one, nor a pattern such as `/tmp/claude-*`: only the
   owner asks for that.
4. **Large files go to the disk**, not to `/tmp`: high detail models, bakes and renders in `~/.cache/warlords-T<n>/`, with
   `TMPDIR` in it for Blender. Delete that folder at the end too.

No script, hook or timer deletes by age: the session may still be open.

## Git plumbing (until the GitHub remote exists)

- The Windows clone uses `pc-gamer:Projects/warlords` as `origin`.
- Implementers push only their task branches. `main` is updated only on
  `pc-gamer` by the reviewer.

## Usage limit

Run Codex and the critics through the usage guard. It stops them when Codex
or Claude reaches 60% of a usage window (exit code 75). `--agents codex`
watches only Codex and `--stop-at HH:MM` ends the command at that time
(profile-2 uses `--agents codex --limit 100 --stop-at 05:00`):

    python agents/runner/usage_guard.py status
    python agents/runner/usage_guard.py run --limit 60 -- codex exec ...
