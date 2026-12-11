#!/usr/bin/env bash
# Cut a piece of a clip. Usage: scripts/trim.sh in.mp4 out.mp4 START DURATION   (e.g. 1.2 5.5)
set -euo pipefail
ffmpeg -y -ss "$3" -i "$1" -t "$4" -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac "$2"
echo "saved: $2"
