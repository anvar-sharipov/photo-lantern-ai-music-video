"""MG5 "Akhal-Teke" spot, 82 frames 1080x1920 @ 24 for song frames 864-946 (right after the desert ride). Silent.
Usage: python scripts/make_horse_mg5.py  -> renders/ad_mg5/tmp_long/horse.mp4"""
import subprocess
import cv2
import numpy as np
from PIL import Image
from mg5_label import W, H, Label, load, load_still

N, SRC0, HIT = 82, 14, 69                    # the horse is off the ground (raw 83) on the beat (song frame 933)
raw = load("renders/raw/ad_mg5/HR_take1_9258c37d.mp4")
label = Label(load_still("frames/ad_mg5/HR_start_desert.png"), (120, 1153, 448, 1513))
label.fit([raw[i] for i in (14, 40, 60, 80, 95)])
nick = Image.open("renders/ad_mg5/tmp/nick.png").convert("RGBA")
pipe = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "24", "-i", "-",
                         *"-c:v libx264 -crf 15 -preset medium -pix_fmt yuv420p".split(), "renders/ad_mg5/tmp_long/horse.mp4"], stdin=subprocess.PIPE)
for n in range(N):
    f = np.clip(label.apply(raw[SRC0 + n]), 0, 255)
    f = np.clip(cv2.addWeighted(f, 1.3, cv2.GaussianBlur(f, (0, 0), 1.6), -.3, 0), 0, 255)
    run = .28 * np.clip((n - 25) / 40, 0, 1) * (n < HIT) * abs(np.sin(np.pi * n / 8.64))       # the ground trembles under the hooves
    e = run + (np.exp(-.2 * (n - HIT)) if n >= HIT else 0); z = 1.012 + .0004 * n + .025 * e
    M = np.array([[z, 0, W/2 * (1 - z) + 8 * e * np.sin(2.3 * n)], [0, z, H/2 * (1 - z) + 11 * e * np.cos(2.9 * n)]])
    f = cv2.warpAffine(f.astype("uint8"), M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    im = Image.fromarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)).convert("RGBA"); im.alpha_composite(nick, (0, 1740))
    pipe.stdin.write(im.convert("RGB").tobytes())
pipe.stdin.close(); assert pipe.wait() == 0
