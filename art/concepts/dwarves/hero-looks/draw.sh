#!/usr/bin/env bash
# Draw one picture with Codex ImageGen: draw.sh <body|portrait|face> <letter> <out folder>. Exit 75: image limit.
# Portraits of a body take its picture from the same out folder, so draw the bodies first. A face is a further portrait of a body, after its first one in the Hub.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); root=$(cd "$here/../../../.." && pwd); kind=$1 x=$2; mkdir -p "$3"; folder=$(realpath "$3"); out=$folder/$kind-$x.png
[ ! -s "$out" ] || exit 0
hero=$root/content/art/dwarves/dwarf-hero/concept/character/v001
work=$(mktemp -d "${TMPDIR:-/tmp}/hero-look-XXXXXX"); trap 'rm -rf "$work"' EXIT
if [ "$kind" = body ]; then
  IFS=$'\t' read -r _ _ text < <(grep -P "^$x\t" "$here/bodies.tsv"); key=@BODY@
  cp "$hero/character-front.png" "$work/hero.png"; cp "$hero/standard.png" "$work/"; args=(-i hero.png -i standard.png)
elif [ "$kind" = face ]; then
  IFS=$'\t' read -r _ _ first text < <(grep -P "^$x\t" "$here/faces.tsv"); key=@WHO@
  cp "$root/content/art/dwarves/hero-portraits/concept/option-$first/v001/portrait.png" "$work/"; args=(-i portrait.png)
else
  IFS=$'\t' read -r _ _ body text < <(grep -P "^$x\t" "$here/portraits.tsv"); key=@WHO@
  magick "$root/content/art/dwarves/citadel-wbc2/upgrade/palace-messenger/v001/drawing.webp" "$work/style.png"; args=(-i style.png)
  case $body in -) ;; hero) cp "$hero/character-front.png" "$work/body.png" ;; *) cp "$folder/body-$body.png" "$work/body.png" ;; esac
  [ ! -e "$work/body.png" ] || args+=(-i body.png)
fi
prompt=$(cat "$here/$kind-prompt.txt"); printf '%s\n' "${prompt/"$key"/"$text"}" > "$work/prompt.txt"
cd "$work"
timeout 900 codex exec --skip-git-repo-check -s workspace-write -C "$work" "${args[@]}" - < prompt.txt > log.txt 2>&1 || true
[ ! -s out.png ] || { cp out.png "$out"; echo "$out"; exit 0; }
! grep -q usage_limit_reached log.txt || { echo "image limit" >&2; exit 75; }
tail -5 log.txt >&2; exit 1
