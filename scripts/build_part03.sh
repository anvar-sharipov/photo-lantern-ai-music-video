#!/usr/bin/env bash
# Part 03: first chorus, moto in different places (0:32.8–0:47.9). Cuts on the beat (~0.72 s).
# Usage: bash scripts/build_part03.sh  -> renders/edits/part03_chorus1.mp4
set -e
cd "$(dirname "$0")/.."
C=renders/raw/04_chorus
START=32.83
OUT=${OUT:-renders/edits/part03_chorus1.mp4}

# file | in | out          track time
CUTS=(
"$C/04A_take1.mp4|0.08|3.68"                # 32.83 desert: drone dives down to him, smirk (5 beats)
"$C/04B_take1.mp4|0.60|3.48"                # 36.43 mountain serpentine: races in, deep lean into the hairpin
"$C/04C_take3.mp4|0.43|4.03"                # 39.31 sea: static on the rocks, wave splash, roars past (5 beats)
"$C/04D_take1.mp4|0.00|1.08"                # 42.91 bridge: girls far behind, catching up (a ghost 3rd girl starts at 1.2 s -> cut)
"$C/04E_take1.mp4|0.00|1.70"                # 44.29 the three together from behind, drone starts rising
"$C/04E_take1.mp4|1.92|4.03"                # 45.99 cut past the pylon morph: drone high above the bridge -> 0:47.9
)

ARGS=(); F=""; i=0; LEN=0
for c in "${CUTS[@]}"; do
  IFS='|' read -r f a b x <<<"$c"; x=${x:+$x,}
  ARGS+=(-ss "$a" -to "$b" -i "$f")
  F+="[$i:v]${x}fps=24,scale=720:1280,setsar=1,setpts=PTS-STARTPTS[v$i];"
  LEN=$(python -c "print($LEN+$b-$a)")
  i=$((i+1))
done
for ((k=0;k<i;k++)); do F+="[v$k]"; done
F+="concat=n=$i:v=1:a=0[v]"

mkdir -p renders/edits
ffmpeg -v error -y "${ARGS[@]}" -ss $START -i audio/photo-lantern.mp3 \
  -filter_complex "$F" -map "[v]" -map "$i:a" -t $LEN \
  -c:v libx264 -crf 20 -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k "$OUT"
ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT"
