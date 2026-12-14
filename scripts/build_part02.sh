#!/usr/bin/env bash
# Part 02: day moto in the city (0:20–0:32.8). Cuts on the beat (~0.72 s).
# Usage: bash scripts/build_part02.sh  -> renders/edits/part02_city.mp4
set -e
cd "$(dirname "$0")/.."
C=renders/raw/03_city
START=20
OUT=${OUT:-renders/edits/part02_city.mp4}

# file | in | out          track time
CUTS=(
"$C/03A_take1_dd53bc43.mp4|0.48|3.36"        # 20.00 sunglasses on, hands to the bars, smirk
"$C/03B_take2_79694e9a.mp4|0.40|4.00"        # 22.88 tracking: rides faster than the camera, catches up
"$C/03C_take1_edca9d13.mp4|0.20|4.00"        # 26.48 side tracking: overtakes the camera
"$C/03D_take2_465b88e3.mp4|0.00|2.52"        # 30.28 roars past the roadside camera -> 0:32.8 chorus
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
