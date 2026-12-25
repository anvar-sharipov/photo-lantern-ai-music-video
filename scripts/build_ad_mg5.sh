#!/usr/bin/env bash
# Standalone MG5 ad, 19.875 s (477 frames @ 24 fps), ends before the word "Kimdir". The music video itself is not touched.
# ad1 0-104 | clip 104-180 | ad2 180-276 | clip 276-380 | ad3 380-477  (frames)
# Usage: bash scripts/build_ad_mg5.sh  -> renders/ad_mg5/ad_mg5_final_v5.mp4
set -e
cd "$(dirname "$0")/.."
SRC=renders/edits/preview_0000-0103_v3.mp4
OUT=${OUT:-renders/ad_mg5/ad_mg5_final_v5.mp4}
T=renders/ad_mg5/tmp; mkdir -p "$T"
python scripts/make_text_ad_mg5.py   # -> tmp/phrase.mov, tmp/nick.png, frames/ad_mg5/text_phrase_keyed.png
ENC="-c:v libx264 -crf 16 -preset medium -pix_fmt yuv420p -r 24"
Z="1+0.0005*on+0.022*exp(-0.28*mod(on\,17.28))"

# 8 held frames with a punch-in, then the burst; the phrase appears when the camera has moved back
ffmpeg -nostdin -v error -y -i renders/raw/ad_mg5/AD1_take2_08efce22.mp4 -i "$T/phrase.mov" -i "$T/nick.png" -i "$T/arm.mov" -an \
  -filter_complex "[0]tpad=start=8:start_mode=clone,scale=2160:3840:flags=lanczos,zoompan=z='1+0.07*exp(-0.3*on)':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1080x1920:fps=24,unsharp=5:5:0.4[b];[b][3]overlay=690:490[d];[d][1]overlay=0:0[c];[c][2]overlay=0:1570,setsar=1,format=yuv420p" -frames:v 104 $ENC "$T/1.mp4"
# ad3: fireworks finale, one held frame under the flash to fill 97 frames
ffmpeg -nostdin -v error -y -i renders/raw/ad_mg5/AD3_take2_32b44bc1.mp4 -i "$T/final.mov" -i "$T/nick.png" -an \
  -filter_complex "[0]tpad=start=1:start_mode=clone,scale=1080:1920:flags=lanczos,unsharp=5:5:0.4,fade=t=in:st=0:d=0.2:color=white[b];[b][1]overlay=0:0[c];[c][2]overlay=0:1570,setsar=1,format=yuv420p" -frames:v 97 $ENC "$T/5.mp4"
# ad2 = macro bottle rotation solo: second half of the take (2 s) slowed 2x with motion interpolation to 96 f, light pull-back 1.08 -> 1.0
ffmpeg -nostdin -v error -y -i renders/raw/ad_mg5/AD2m_take1_9d0eac69.mp4 -i "$T/nick.png" -an -filter_complex \
  "[0]trim=start_frame=48,setpts=2*(PTS-STARTPTS),minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,tpad=stop=8:stop_mode=clone,scale=2160:3840:flags=lanczos,zoompan=z='1+0.08*pow(1-on/96,2)':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1080x1920:fps=24,unsharp=5:5:0.5[m];[m][1]overlay=0:1650,fade=t=in:st=0:d=0.2:color=white,setsar=1,format=yuv420p" -frames:v 96 $ENC "$T/3.mp4"
part() { ffmpeg -nostdin -v error -y -i "$SRC" -an -vf "trim=start_frame=$1:end_frame=$2,setpts=PTS-STARTPTS,scale=1080:1920:flags=lanczos,setsar=1" $ENC "$3"; }
part 103 179 "$T/2.mp4"
part 275 379 "$T/4.mp4"
ffmpeg -nostdin -v error -y -i "$T/1.mp4" -i "$T/2.mp4" -i "$T/3.mp4" -i "$T/4.mp4" -i "$T/5.mp4" -i audio/photo-lantern.mp3 \
  -filter_complex "[0:v][1:v][2:v][3:v][4:v]concat=n=5:v=1:a=0[v];[5:a]atrim=0:19.875,afade=t=out:st=19.72:d=0.15[a]" \
  -map "[v]" -map "[a]" -t 19.875 -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart "$OUT"
ffprobe -v error -show_entries stream=width,height,nb_frames,duration -of compact "$OUT"
