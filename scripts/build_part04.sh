#!/usr/bin/env bash
# Part 04: sunset overlook, glasses off, singing close-ups (0:47.8–1:07). Cuts on the beat (~0.72 s).
# Usage: bash scripts/build_part04.sh  -> renders/edits/part04_sunset_v2.mp4 (part04_sunset.mp4 = old, used by the MG5 ad)
set -e
cd "$(dirname "$0")/.."
C=renders/raw/05_sunset
START=47.80
OUT=${OUT:-renders/edits/part04_sunset_v2.mp4}

# 05E: the camera of the take is locked -> light push-in, then a jump closer on the beat (56.4 s, frame 54)
PUNCH="fps=24,trim=end_frame=86,scale=2160:3840:flags=lanczos,zoompan=z='if(lt(on\\,54)\\,1.0+0.0016*on\\,1.42+0.0022*(on-54)+0.06*exp(-0.35*(on-54)))':x='(iw-iw/zoom)*if(lt(on\\,54)\\,0.5\\,0.38)':y='(ih-ih/zoom)*if(lt(on\\,54)\\,0.6\\,0.44)':d=1:s=720x1280:fps=24,unsharp=5:5:0.4"

# file | in | out | extra_filter | speed       track time
CUTS=(
"$C/05A_take1.mp4|0.00|3.48"                # 47.80 sunset overlook: the three ride in and stop
"$C/05B_take1.mp4|0.30|3.20"                # 51.28 close-up: takes off the aviators (cut before bg jump at 3.23)
"$C/05E_take1.mp4|0.33|3.98|$PUNCH"         # 54.18 gets off the motorcycle, mouth closed; punch-in when he straightens up
"$C/05C_take1.mp4|0.00|2.52||1.1"           # 57.83 SINGING: points at camera; "Awray gerek..." starts 58.60 (src 0.85)
"$C/05D_take1.mp4|0.00|1.60||1.1"           # 60.12 SINGING: finger no-no; "Saglyk gerek..." starts 60.80 (src 0.75)
"$C/05D_take1.mp4|1.60|3.20||1.33"          # 61.57 second half ("iyme" drawn out) 1.33x -> fist
)                                           # 63.03 -> 05F SINGING "Yaramaz endik / Saglykdyr..." until ~67.4

ARGS=(); F=""; i=0; LEN=0
for c in "${CUTS[@]}"; do
  IFS='|' read -r f a b x sp <<<"$c"; x=${x:+$x,}; sp=${sp:-1}
  ARGS+=(-ss "$a" -to "$b" -i "$f")
  F+="[$i:v]${x}fps=24,scale=720:1280,setsar=1,setpts=(PTS-STARTPTS)/$sp[v$i];"
  LEN=$(python -c "print($LEN+($b-$a)/$sp)")
  i=$((i+1))
done
for ((k=0;k<i;k++)); do F+="[v$k]"; done
F+="concat=n=$i:v=1:a=0[v]"

mkdir -p renders/edits
ffmpeg -v error -y "${ARGS[@]}" -ss $START -i audio/photo-lantern.mp3 \
  -filter_complex "$F" -map "[v]" -map "$i:a" -t $LEN \
  -c:v libx264 -crf 20 -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k "$OUT"
ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT"
