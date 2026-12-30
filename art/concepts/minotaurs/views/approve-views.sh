#!/usr/bin/env bash
# T-pose, gear and views approved by the owner in the chat, 2026-12-29 ("o restante esta ok"): all but the Basilisk (T646)
set -e; cd "$(git rev-parse --show-toplevel)"; export HUB_ART_MEDIA_DIR=$HOME/Projects/warlords-media
a(){ node hub/server/art-cli.js "$@"; }
u(){ n=$1 v=$2; shift 2; for p in "$@"; do a approve minotaurs $n concept $p $v; a approve minotaurs $n views $p $v; done; for s in gear views; do a step minotaurs $n $s --author claude; done; }
u minotaur v002 body flail
u minotaur-king v001 body axe
u minatour-hero v001 body axe standard
u horned-skull v001 body staff
u titan-minotaur v001 body wheel bearer
a validate
