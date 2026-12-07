#!/bin/sh
# Put out/DATE/*.mp4 on the `media` branch (one commit, last 7 days only) and print the public URLs.
set -e
cd "$(dirname "$0")"; DATE="$1"; REPO=https://github.com/babajyotish55-blip/babajyotish-videos
W=$(mktemp -d); cd "$W"; git init -q -b media
git fetch -q --depth 1 "$REPO" media 2>/dev/null && git checkout -q FETCH_HEAD -- . 2>/dev/null || true
mkdir -p "$DATE"; cp "$OLDPWD"/out/$DATE/*.mp4 "$DATE/"; cp "$OLDPWD"/out/$DATE/*_cover.jpg "$DATE/" 2>/dev/null || true
for d in $(ls -d 20??-??-?? 2>/dev/null | sort -r | tail -n +8); do rm -rf "$d"; done
printf 'Daily video files (only the last 7 days are kept).\n' > README.md
git add -A && git -c user.name="Baba Jyotish" -c user.email="noreply@babajyotish.com" commit -qm "Videos $DATE"
git push -q -f "$REPO" media
for f in "$OLDPWD"/out/$DATE/*.mp4; do echo "https://raw.githubusercontent.com/babajyotish55-blip/babajyotish-videos/media/$DATE/$(basename "$f")"; done
