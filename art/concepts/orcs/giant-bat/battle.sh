#!/usr/bin/env bash
# Draw the two bats of a battle picture again: battle.sh <empty work folder> <battle.png> <sheet.png> <guide-battle.png>
set -euo pipefail; here=$(cd "$(dirname "$0")" && pwd); mkdir -p "$1"; cp "$2" "$1/battle.png"; cp "$3" "$1/sheet.png"; cp "$4" "$1/guide-battle.png"; cp "$here/battle-prompt.txt" "$1/prompt.txt"; cd "$1"
codex exec --skip-git-repo-check -s workspace-write -C "$1" -i battle.png -i sheet.png -i guide-battle.png - < prompt.txt > log.txt 2>&1
