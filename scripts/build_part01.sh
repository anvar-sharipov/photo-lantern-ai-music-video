#!/usr/bin/env bash
# Part 01: dawn intro (0:00–0:06) + sport (0:06–0:20). Cuts on the beat (~0.72 s).
# Usage: bash scripts/build_part01.sh  -> renders/edits/part01_dawn_sport.mp4
set -e
cd "$(dirname "$0")/.."
D=renders/raw/01_dawn
K=renders/raw/01_karate
OUT=${OUT:-renders/edits/part01_dawn_sport.mp4}

# file | in | out          track time
CUTS=(
"$D/01D_take1_76c4ac98.mp4|0.00|2.16"        # 0.00  promenade at sunrise: ties laces, stands up
"$D/01B_2f_take2_985a63f6.mp4|1.84|4.00"     # 2.16  sprints to the camera, splash
"$D/01C_2f_take1_a529f587.mp4|0.72|2.40"     # 4.32  wrapped hands -> fists slam together
"$K/1D_omni_take1_174aace8.mp4|0.60|2.04"    # 6.00  "Gayt": side kick + kiai in the hall
"renders/raw/02_sport/02B_take1_7e456184.mp4|0.43|4.03"  # 7.44  muscle-up
"renders/raw/02_sport/02A_take1_3506b938.mp4|1.38|3.54"  # 11.04 bag: jab + right
"renders/raw/02_sport/02D_take2_4df072d9.mp4|1.60|3.04"  # 13.20 clap push-up, lands back (no tree)
"$K/1D_omni_take2_01fc3a0d.mp4|2.00|3.44"    # 14.64 second kick in the hall
"renders/raw/02_sport/02C_take1_63a2a8f4.mp4|0.11|4.03"  # 16.08 stairs sprint to the camera -> 0:20 moto
)

ARGS=(); F=""; i=0
for c in "${CUTS[@]}"; do
  IFS='|' read -r f a b x <<<"$c"; x=${x:+$x,}
  ARGS+=(-ss "$a" -to "$b" -i "$f")
  F+="[$i:v]${x}fps=24,scale=720:1280,setsar=1,setpts=PTS-STARTPTS[v$i];"
  i=$((i+1))
done
for ((k=0;k<i;k++)); do F+="[v$k]"; done
F+="concat=n=$i:v=1:a=0[v]"

mkdir -p renders/edits
ffmpeg -v error -y "${ARGS[@]}" -i audio/photo-lantern.mp3 \
  -filter_complex "$F" -map "[v]" -map "$i:a" -t 20 \
  -c:v libx264 -crf 20 -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k "$OUT"
ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT"
