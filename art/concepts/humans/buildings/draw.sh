#!/usr/bin/env bash
# Option B or C of a Human building with Codex (T607): draw.sh <building> <b|c> <work folder> <original.png> <solid.png> <battle.png>. Exit 75: image limit.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); n=$1 x=$2; mkdir -p "$3/$n-$x"; w=$(realpath "$3/$n-$x")
[ ! -s "$w/in-game.png" ] || exit 0
cp "$4" "$w/original.png"; cp "$5" "$w/solid.png"; cp "$6" "$w/battle.png"
python3 - "$here/option-prompt.txt" "$here/$n/wbc2-details.md" "$x" > "$w/prompt.txt" <<'P'
import re, sys
text, d = open(sys.argv[1]).read(), open(sys.argv[2]).read()
parts = "\n".join(f"{a}. {b}: {c}; {e}." for a, b, c, e in re.findall(r"^\| (\d+) \| (.*?) \| (.*?) \| (.*?) \|$", d, re.M)).replace("**", "")
style, title, what = re.search(rf'^- \*\*{sys.argv[3].upper()}, (.*?), "(.*?)"\*\*: (.*)\.$', d, re.M).groups()
for k, v in dict(NAME=re.match(r"# Human (.*?):", d)[1].upper(), PARTS=parts, TITLE=f'"{title}"', OPTION=what).items():
    text = text.replace(f"@{k}@", v)
print(text)
P
(cd "$w"; timeout 1500 codex exec --skip-git-repo-check -s workspace-write -C "$w" -i original.png -i solid.png -i battle.png - < prompt.txt > log.txt 2>&1) || true
[ ! -s "$w/in-game.png" ] || { echo "$w"; exit 0; }
! grep -q "usage_limit_reached\|hit your usage limit" "$w/log.txt" || { echo "image limit" >&2; exit 75; }
tail -5 "$w/log.txt" >&2; exit 1
