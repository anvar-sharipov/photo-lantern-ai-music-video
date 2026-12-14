#!/usr/bin/env bash
# Scene 01 — karate, track 0:00–0:20. Cuts on the beat (~0.72 s).
# Usage: bash scripts/build_scene01.sh  -> renders/edits/scene01_karate.mp4
set -e
cd "$(dirname "$0")/.."
R=renders/raw/01_karate
OUT=renders/edits/scene01_karate.mp4

# file | in | out   (track time noted on the right)
CUTS=(
"$R/1A_take2_66b46131.mp4|0.00|2.16"        # 0.00  flying kick, landing
"$R/1B_veo_take2_2b41f1a4.mp4|0.00|2.16"    # 2.16  five fighters, front kicks
"$R/1C_kick_take2_440bce9f.mp4|0.72|2.40"   # 4.32  kick into camera, impact ~5.9
"$R/1B_veo_take2_2b41f1a4.mp4|5.50|7.66"    # 6.00  "Gayt": synced high kicks
"$R/1C_v2_take1_0cd10a18.mp4|4.30|5.74"     # 8.16  jumping split kick
"$R/1C_veo_take2_e4d2417d.mp4|0.30|1.74"    # 9.60  kick + spin, sea splash
"$R/1A_take2_66b46131.mp4|2.30|3.74"        # 11.04 high kick, sand
"$R/1C_veo_take1_b3a119fd.mp4|6.00|7.44"    # 12.48 kiai close-up
"$R/1D_omni_take1_174aace8.mp4|0.60|2.04"   # 13.92 HERO: stance -> side kick + kiai
"$R/1D_omni_take2_01fc3a0d.mp4|2.00|3.44"   # 15.36 HERO: second kick
"$R/1C_veo_take1_b3a119fd.mp4|4.50|5.94"    # 16.80 spin kick on rocks
"$R/1B_veo_take1_30ec662b.mp4|6.00|7.76"    # 18.24 five fighters, wide
)

ARGS=(); F=""; i=0
for c in "${CUTS[@]}"; do
  IFS='|' read -r f a b <<<"$c"
  ARGS+=(-ss "$a" -to "$b" -i "$f")
  F+="[$i:v]fps=24,scale=720:1280,setsar=1,setpts=PTS-STARTPTS[v$i];"
  i=$((i+1))
done
for ((k=0;k<i;k++)); do F+="[v$k]"; done
F+="concat=n=$i:v=1:a=0[v]"

mkdir -p renders/edits
ffmpeg -v error -y "${ARGS[@]}" -i audio/photo-lantern.mp3 \
  -filter_complex "$F" -map "[v]" -map "$i:a" -t 20 \
  -c:v libx264 -crf 20 -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k "$OUT"
ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT"
