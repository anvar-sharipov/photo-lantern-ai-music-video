"""MG5 "Meteor" spot, 71 frames 1080x1920 @ 24 for song frames 657-728 (the avenue, after the side ride). Silent.
Usage: python scripts/make_meteor_mg5.py  -> renders/ad_mg5/tmp_long/meteor.mp4"""
import subprocess
import cv2
import numpy as np
from PIL import Image
from mg5_label import W, H, Label, load, load_still

N, SRC0, HIT, BEAT = 71, 3, 17, 17.28        # the impact (raw 20) on the beat (song frame 674)
raw = load("renders/raw/ad_mg5/MT_take1_5168540f.mp4")
label = Label(load_still("frames/ad_mg5/MT_end_landed.png"), (376, 948, 706, 1304))
track = label.track(raw, range(95, 27, -1)); first = min(track); print("label tracked from raw frame", first)

# glowing cracks: saturated red or blue on the road
b, g, r = (cv2.GaussianBlur(raw[80][..., i].astype("f4"), (0, 0), 1.5) for i in range(3)); yy, xx = np.mgrid[0:H, 0:W]
crack = ((yy > 1400) & (((r > 1.6 * g) & (r > 1.4 * b) & (r > 110)) | ((b > 1.6 * r) & (b > 120)))).astype("f4")
crack = np.clip(cv2.GaussianBlur(crack, (0, 0), 3) + .6 * cv2.GaussianBlur(crack, (0, 0), 16), 0, 1)[..., None]

nick = Image.open("renders/ad_mg5/tmp/nick.png").convert("RGBA")
pipe = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "24", "-i", "-",
                         *"-c:v libx264 -crf 15 -preset medium -pix_fmt yuv420p".split(), "renders/ad_mg5/tmp_long/meteor.mp4"], stdin=subprocess.PIPE)
for n in range(N):
    i = SRC0 + n; f = raw[i].astype("f4")
    if i in track: f = label.apply(f, min(1, (i - first + 1) / 4), track[i])
    pulse = np.exp(-3.5 * (((n - HIT) / BEAT) % 1)) * np.clip((n - 34) / 6, 0, 1)
    f = f + crack * pulse * (35 + .8 * f)
    f = np.clip(f, 0, 255); f = np.clip(cv2.addWeighted(f, 1.3, cv2.GaussianBlur(f, (0, 0), 1.6), -.3, 0), 0, 255)
    e = 1.6 * np.exp(-.13 * (n - HIT)) if n >= HIT else .25 * (n / HIT) ** 3
    z = 1.02 + .02 * min(n / HIT, 1) + .09 * np.clip((n - 36) / (N - 1 - 36), 0, 1) + .02 * e + .012 * pulse; cx, cy = W/2, 1050
    M = np.array([[z, 0, cx * (1 - z) + 11 * e * np.sin(2.3 * n)], [0, z, cy * (1 - z) + 14 * e * np.cos(2.9 * n)]])
    f = cv2.warpAffine(f.astype("uint8"), M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    im = Image.fromarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)).convert("RGBA"); im.alpha_composite(nick, (0, 1740))
    pipe.stdin.write(im.convert("RGB").tobytes())
pipe.stdin.close(); assert pipe.wait() == 0
