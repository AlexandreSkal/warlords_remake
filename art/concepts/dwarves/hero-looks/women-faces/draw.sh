#!/usr/bin/env bash
# Portraits of the Axe Woman with the face the owner approved for her body (T700): draw.sh <letter> <work folder>. Exit 75: image limit.
# `c` first: the others take the quality and the build from it. Replaces the four women of ../dwarf-faces/.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$here/../../../../.." && pwd); x=$1; w=$(realpath "$2"); out=$w/portrait-$x.png
[ ! -s "$out" ] || exit 0
IFS=$'\t' read -r _ third who < <(grep -P "^$x\t" "$here/faces.tsv")
dir=$w/portrait-$x; mkdir -p "$dir"; rm -f "$dir/out.png"
cp "$root/content/art/dwarves/hero-portraits/concept/option-$x/v002/portrait.png" "$dir/old.png"
if [ "$third" = head ]; then
  # Face 3 of the sheet the owner chose from.
  magick "$root/content/art/dwarves/dwarf-hero-axe-woman/concept/body/v005/faces.png" -crop 840x700+1680+0 +repage "$dir/head.png"
  text="head.png is the finished face of this very person, flat lit: the same face, features, age, hair and scar. Paint her, do not change her."; file=head.png
else
  cp "$w/portrait-c.png" "$dir/good.png"; file=good.png
  text="good.png is the finished first portrait of this set: the same build of the head, beauty, quality and light. Clearly another person."
fi
p=$(cat "$here/prompt.txt"); p=${p/@THIRD@/"$text"}; p=${p/@WHO@/"$who"}; printf '%s\n' "$p" > "$dir/prompt.txt"
(cd "$dir"; timeout 540 codex exec --skip-git-repo-check -s workspace-write -C "$dir" -i old.png -i "$file" - < prompt.txt > log.txt 2>&1) || true
[ ! -s "$dir/out.png" ] || { cp "$dir/out.png" "$out"; echo "$out"; exit 0; }
! grep -q usage_limit_reached "$dir/log.txt" || { echo "image limit" >&2; exit 75; }
tail -5 "$dir/log.txt" >&2; exit 1
