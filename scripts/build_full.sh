#!/usr/bin/env bash
# The music video WITHOUT ads: all finished parts + the song from 0:00. Joined frame by frame (timestamps renumbered, one held first frame).
# Usage: bash scripts/build_full.sh OUT.mp4
set -e
cd "$(dirname "$0")/.."
OUT=${1:?output file}; [ ! -e "$OUT" ] || { echo "$OUT exists, choose a new name"; exit 1; }
PARTS=(part01_dawn_sport_v7 part02_city part03_chorus1 part04_sunset_v2)
TAIL=renders/edits/part05_sing.mp4; TAIL_AT=1498   # singing shots 05F + 05G start at this frame of the song
L=$(mktemp renders/edits/list_XXXX); trap 'rm -f "$L"' EXIT
for p in "${PARTS[@]}"; do echo "file '$p.mp4'"; done > "$L"
# concat demuxer: every part starts where its own sound ends, this is the approved timing (lip sync)
ffmpeg -nostdin -v error -n -f concat -safe 0 -i "$L" -i audio/photo-lantern.mp3 -i "$TAIL" -i renders/edits/part06_dance.mp4 -i renders/edits/part07_neon.mp4 -filter_complex "[0:v]fps=24,setpts=N/24/TB,tpad=start=1:start_mode=clone,trim=end_frame=$TAIL_AT,setsar=1[a];[2:v]setpts=N/24/TB,setsar=1[b];[3:v]setpts=N/24/TB,setsar=1[c];[4:v]setpts=N/24/TB,setsar=1[d];[a][b][c][d]concat=n=4:v=1:a=0[v]" \
  -map "[v]" -map 1:a -shortest -r 24 -c:v libx264 -crf 17 -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart "$OUT"
ffprobe -v error -show_entries stream=codec_type,nb_frames,duration -of compact "$OUT"
