#!/usr/bin/env bash
# Join segments into one clip, scale to 1080x1920 (9:16) and put the track on top.
# Usage: scripts/concat.sh renders/final/clip.mp4 audio/photo-lantern.mp3 seg1.mp4 seg2.mp4 ...
set -euo pipefail
out="$1"; audio="$2"; shift 2
list="$(mktemp)"
for f in "$@"; do printf "file '%s'\n" "$(realpath "$f")" >> "$list"; done
ffmpeg -y -f concat -safe 0 -i "$list" -i "$audio" \
  -map 0:v -map 1:a -shortest \
  -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30" \
  -c:v libx264 -crf 18 -preset slow -pix_fmt yuv420p -c:a aac -b:a 192k "$out"
rm -f "$list"
echo "saved: $out"
