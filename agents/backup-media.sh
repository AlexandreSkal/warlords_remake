#!/usr/bin/env bash
# Copy ~/Projects/warlords-media (models, rigs, clips: not in git) to the second disk, once a day (T661).
#
#   agents/backup-media.sh        started by the systemd user timer warlords-backup, or by hand
#
# <disk>/warlords-backup/current   the media as it is now; only what changed is copied
#                       /changed   what a run replaced or found deleted, one folder for each run; never deleted by itself
#                       /last-ok   when the last good run ended, files and size
# It refuses to run when the disk is not mounted, or when half of the files are suddenly gone from the media.
set -euo pipefail

media=${WARLORDS_MEDIA:-$HOME/Projects/warlords-media}
disk=${WARLORDS_BACKUP_DISK:-$HOME/Roms}
there=$disk/warlords-backup
die() { echo "backup-media: $*" >&2; exit 1; }
count() { find "$1" -path "$1/.trash" -prune -o -type f -print | wc -l; }

[[ ${WARLORDS_BACKUP_ANY_FOLDER:-} ]] || mountpoint -q "$disk" || die "$disk is not mounted"
[[ -d $media/art ]] || die "$media/art is not there"
mkdir -p "$there/current" "$there/changed"
exec 9>"$there/lock"
flock -n 9 || die 'another copy is running'

now=$(count "$media") before=$(count "$there/current")
(( now * 2 >= before )) || die "the media has $now files and the copy $before: look at it before copying"

run=$there/changed/$(date +%F-%H%M%S)
rsync --archive --delete --backup --backup-dir="$run" --exclude=/.trash/ "$media/" "$there/current/"
echo "$(date '+%F %T') $now files $(du -sh "$there/current" | cut -f1)" | tee "$there/last-ok"
