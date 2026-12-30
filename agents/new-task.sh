#!/usr/bin/env bash
# Reserve the next task number, never the same one twice, with its branch and worktree (T549).
#
#   agents/new-task.sh <claude|codex> <slug>                  prints: T550 claude/T550-slug /home/.../warlords-T550
#   agents/new-task.sh <claude|codex> <slug> --no-worktree    prints: T550     (a task file to be done later)
#
# Looking for the number and taking it happen under one lock in the common git folder, so it works from any worktree of
# this machine. A number is never given back: a skipped one is fine. On an error nothing is printed on standard output.
set -euo pipefail

die() { echo "new-task: $*" >&2; exit 1; }
g() { git "$@" 9>&-; }                                      # git may leave a process behind: it must not hold the lock

[[ $# -ge 2 && $# -le 3 ]] || die 'usage: new-task.sh <claude|codex> <slug> [--no-worktree]'
agent=$1 slug=$2 only_number=${3:-}
[[ $agent == claude || $agent == codex ]] || die "the agent is claude or codex, not '$agent'"
[[ $slug =~ ^[a-z0-9]+(-[a-z0-9]+)*$ ]] || die "the slug has small letters, digits and single hyphens, not '$slug'"
[[ -z $only_number || $only_number == --no-worktree ]] || die "unknown option '$only_number'"

common=$(git rev-parse --path-format=absolute --git-common-dir) || die 'run it inside the repository'
primary=$(dirname "$common")
git rev-parse --quiet --verify main:tasks >/dev/null || die 'this repository has no tasks/ on main'
store=$common/warlords-tasks
mkdir -p "$store"

# Branches pushed from another clone. Without the network, those already known have to do.
remote=$(GIT_TERMINAL_PROMPT=0 timeout 15 git ls-remote --heads origin 2>/dev/null) || echo 'new-task: origin does not answer, going on without it' >&2

exec 9>"$store/lock"
flock -w 60 9 || die 'another session holds the lock for more than a minute'

used() {
  printf '%s\n' "$remote"
  g for-each-ref --format='%(refname)' refs/heads refs/remotes
  g ls-tree --name-only main tasks/
  g worktree list --porcelain | sed -n 's/^worktree //p' | while IFS= read -r tree; do
    printf '%s\n' "${tree##*/}"
    [[ ! -d $tree/tasks ]] || ls "$tree/tasks"
  done
  for folder in "$primary"-T*; do printf '%s\n' "${folder##*/}"; done
  [[ ! -f $store/reserved ]] || cat "$store/reserved"
}
last=$(used | grep -oE '(^|[/-])T[0-9]{3,5}([^0-9]|$)' | grep -oE '[0-9]+' | sort -n | tail -1) || die 'no task number found'
printf -v number 'T%03d' $((10#$last + 1))
branch=$agent/$number-$slug
folder=$primary-$number
printf '%s %s %s\n' "$number" "$agent/$slug" "$(date '+%F %T')" >>"$store/reserved"

if [[ $only_number ]]; then echo "$number"; exit; fi

[[ ! -e $folder ]] || die "$folder exists already"
g branch --no-track "$branch" main >&2 || die "cannot create the branch $branch"
if ! "$(dirname "${BASH_SOURCE[0]}")/add-worktree.sh" "$folder" "$branch" >&2 9>&-; then
  # Take away only what this run made: a folder on another branch belongs to someone else.
  if [[ $(git -C "$folder" branch --show-current 2>/dev/null) == "$branch" ]]; then g worktree remove --force "$folder" >&2 || true; fi
  g branch -D "$branch" >&2 || true
  die "cannot create the worktree $folder; do not work in it"
fi
echo "$number $branch $folder"
