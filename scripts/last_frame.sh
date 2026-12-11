#!/usr/bin/env bash
# Extract the last frame of a clip to use as the start frame of the next segment (Extend / Frames to Video).
# Usage: scripts/last_frame.sh renders/raw/segment_01.mp4 frames/last_frame_seg01.png
set -euo pipefail
in="$1"; out="${2:-frames/last_frame.png}"
ffmpeg -y -sseof -0.1 -i "$in" -frames:v 1 -update 1 "$out"
echo "saved: $out"
