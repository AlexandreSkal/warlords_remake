# Multi-agent workflow

How work is split between agents. Who does what is set by the active
profile (`agents/profiles/`, named in `AGENTS.md`). This file describes the
flow, which is the same for every profile.

## Task files

One file per task in `tasks/`, named `T<number>-<slug>.md`, from
`tasks/TEMPLATE.md`. The file is the contract between coordinator,
implementer and reviewer. Status lives in its front matter:

`todo` → `in-progress` → `review` → (`changes` → `in-progress` →) `done`

`blocked` is used when a dependency or an owner decision is missing.

## Flow

1. **Plan.** The coordinator writes the task file: goal, file scope,
   acceptance checks, dependencies. It commits it on `master`.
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
5. **Close.** No blocking findings → merge into `master` with `--no-ff`,
   update `PROGRESS.md` in the merge commit, status → `done`. Otherwise
   status → `changes` and back to step 3.

## Parallel work

- Tasks can run at the same time when neither depends on the other and
  their file scopes do not overlap. The coordinator checks this when
  dispatching.
- Each running task has its own worktree and its own implementer session.
- A file belongs to one open task at a time. If two tasks need the same
  file, the second one lists the first under `depends_on`.
- Merges happen one at a time; the reviewer rebases the next branch if
  needed before merging.

## Git plumbing (until the GitHub remote exists)

- The Windows clone uses `pc-gamer:Projects/warlords` as `origin`.
- Implementers push only their task branches. `master` is updated only on
  `pc-gamer` by the reviewer.
