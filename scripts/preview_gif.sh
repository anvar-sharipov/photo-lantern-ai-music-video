#!/usr/bin/env bash
# Make a small looping GIF for the README. Usage: scripts/preview_gif.sh renders/final/clip_v1.mp4 docs/preview.gif [start] [duration]
set -euo pipefail
in="$1"; out="${2:-docs/preview.gif}"; ss="${3:-0}"; t="${4:-6}"
ffmpeg -y -ss "$ss" -t "$t" -i "$in" \
  -vf "fps=12,scale=270:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=96[p];[b][p]paletteuse=dither=bayer" \
  -loop 0 "$out"
echo "saved: $out"
