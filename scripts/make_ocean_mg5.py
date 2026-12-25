"""MG5 "Hand of the ocean" spot, 74 frames 1080x1920 @ 24 for song frames 1024-1098 (right after the wave). Silent.
Usage: python scripts/make_ocean_mg5.py  -> renders/ad_mg5/tmp_long/ocean.mp4"""
import subprocess
import cv2
import numpy as np
from PIL import Image
from mg5_label import W, H, Label, load, load_still

N, SRC0, HIT = 74, 11, 13                    # water bursts out (raw 24) on the beat (song frame 1037)
raw = load("renders/raw/ad_mg5/OC_take1_7aeaa0e1.mp4")
label = Label(load_still("frames/ad_mg5/OC_end_hand.png"), (392, 806, 703, 1146))
track = label.track(raw, range(95, 40, -1)); first = min(track); print("label tracked from raw frame", first)
nick = Image.open("renders/ad_mg5/tmp/nick.png").convert("RGBA")
pipe = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "24", "-i", "-",
                         *"-c:v libx264 -crf 15 -preset medium -pix_fmt yuv420p".split(), "renders/ad_mg5/tmp_long/ocean.mp4"], stdin=subprocess.PIPE)
for n in range(N):
    i = SRC0 + n; f = raw[i].astype("f4")
    if i in track: f = label.apply(f, min(1, (i - first + 1) / 4), track[i])
    f = np.clip(f, 0, 255); f = np.clip(cv2.addWeighted(f, 1.3, cv2.GaussianBlur(f, (0, 0), 1.6), -.3, 0), 0, 255)
    e = np.exp(-.16 * (n - HIT)) if n >= HIT else 0; z = 1 + .0004 * n + .03 * e
    M = np.array([[z, 0, W/2 * (1 - z) + 11 * e * np.sin(2.3 * n)], [0, z, H/2 * (1 - z) + 13 * e * np.cos(2.9 * n)]])
    f = cv2.warpAffine(f.astype("uint8"), M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    im = Image.fromarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)).convert("RGBA"); im.alpha_composite(nick, (0, 1740))
    pipe.stdin.write(im.convert("RGB").tobytes())
pipe.stdin.close(); assert pipe.wait() == 0
