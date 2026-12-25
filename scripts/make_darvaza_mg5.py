"""MG5 "Darvaza" spot, 84 frames 1080x1920 @ 24 for song frames 1148-1232 (between the bridge and the sunset). Silent.
Usage: python scripts/make_darvaza_mg5.py  -> renders/ad_mg5/tmp_long/darvaza.mp4"""
import subprocess
import cv2
import numpy as np
from PIL import Image
from mg5_label import W, H, Label, load, load_still

N, SRC0, HIT = 84, 12, 44                    # the fire turns blue (raw 56) on the beat (song frame 1192)
raw = load("renders/raw/ad_mg5/DZ_take1_38adb22f.mp4")
label = Label(load_still("frames/ad_mg5/DZ_end_frost.png"), (338, 1040, 748, 1490))
track = label.track(raw, range(95, 36, -1)); first = min(track); print("label tracked from raw frame", first)
nick = Image.open("renders/ad_mg5/tmp/nick.png").convert("RGBA")
pipe = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "24", "-i", "-",
                         *"-c:v libx264 -crf 15 -preset medium -pix_fmt yuv420p".split(), "renders/ad_mg5/tmp_long/darvaza.mp4"], stdin=subprocess.PIPE)
for n in range(N):
    i = SRC0 + n; f = raw[i].astype("f4")
    if i in track: f = label.apply(f, min(1, (i - first + 1) / 4), track[i])
    f = np.clip(f, 0, 255); f = np.clip(cv2.addWeighted(f, 1.3, cv2.GaussianBlur(f, (0, 0), 1.6), -.3, 0), 0, 255)
    e = np.exp(-.2 * (n - HIT)) if n >= HIT else .22 * np.clip(n / 10, 0, 1) * (n < 36)      # the fire shakes the ground, then the cold hits
    z = 1.012 + .0009 * n + .025 * (e if n >= HIT else 0); cy = 1150
    M = np.array([[z, 0, W/2 * (1 - z) + 10 * e * np.sin(2.3 * n)], [0, z, cy * (1 - z) + 12 * e * np.cos(2.9 * n)]])
    f = cv2.warpAffine(f.astype("uint8"), M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    im = Image.fromarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)).convert("RGBA"); im.alpha_composite(nick, (0, 1740))
    pipe.stdin.write(im.convert("RGB").tobytes())
pipe.stdin.close(); assert pipe.wait() == 0
