#!/usr/bin/env bash
# Portraits with dwarf faces (T601): draw.sh <letter> <work folder>. Exit 75: image limit.
# The work folder holds wbc2-dwarves.png and the pictures named in faces.tsv; l to q need the finished b or c first.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$here/../../../../.." && pwd); x=$1; w=$(realpath "$2"); out=$w/portrait-$x.png
[ ! -s "$out" ] || exit 0
IFS=$'\t' read -r _ third sex who < <(grep -P "^$x\t" "$here/faces.tsv")
dir=$w/portrait-$x; mkdir -p "$dir"; rm -f "$dir/out.png"; cp "$w/wbc2-dwarves.png" "$dir/wbc2.png"
cp "$root/content/art/dwarves/hero-portraits/concept/option-$x/v001/portrait.png" "$dir/old.png"; args=(-i old.png -i wbc2.png)
case $third in
  -) cp "$root/content/art/dwarves/hero-portraits/concept/option-i/v002/portrait.png" "$dir/good.png"; args+=(-i good.png)
     text="good.png is another dwarf of this set that is right: the same quality, realism and proportions of the head, only with a heavier brow and nose and a bigger beard. Clearly another person." ;;
  *.png) cp "$w/$third" "$dir/head.png"; args+=(-i head.png); text="head.png is the finished head of this very person, flat lit: keep the bones, features, hair and scars." ;;
  *) cp "$w/portrait-$third.png" "$dir/good.png"; args+=(-i good.png)
     text="good.png is the finished first portrait of this body: the same bone structure of the people, quality and light. Clearly another person." ;;
esac
race=$(node -e 'const s=JSON.parse(require("fs").readFileSync(process.argv[1]));console.log(s.face.filter(e=>e.name!=="Beard"||process.argv[2]==="male").filter(e=>e.name!=="Women"||process.argv[2]==="female").map(e=>e.name+": "+e.value).join(". "))' "$root/content/art/dwarves/style.json" "$sex")
p=$(cat "$here/prompt.txt"); p=${p/@THIRD@/"$text"}; p=${p/@RACE@/"$race"}; p=${p/@WHO@/"$who"}; printf '%s\n' "$p" > "$dir/prompt.txt"
(cd "$dir"; timeout 900 codex exec --skip-git-repo-check -s workspace-write -C "$dir" "${args[@]}" - < prompt.txt > log.txt 2>&1) || true
[ ! -s "$dir/out.png" ] || { cp "$dir/out.png" "$out"; echo "$out"; exit 0; }
! grep -q usage_limit_reached "$dir/log.txt" || { echo "image limit" >&2; exit 75; }
tail -5 "$dir/log.txt" >&2; exit 1
