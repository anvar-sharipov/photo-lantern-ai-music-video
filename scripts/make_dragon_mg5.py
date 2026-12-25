"""MG5 "Dragon" spot, 94 frames 1080x1920 @ 24 for song frames 387-481 (right after the second kick).
The take has a stray second head flying from the right column to the cap: it is painted out with a clean plate.
Usage: python scripts/make_dragon_mg5.py  -> renders/ad_mg5/tmp_long/dragon.mp4"""
import subprocess
import cv2
import numpy as np
from PIL import Image
from mg5_label import W, H, Label, load, load_still

N, SRC0 = 94, 13                             # burst (raw 24) lands on the beat (song frame 398)
raw = load("renders/raw/ad_mg5/DR_take1_dafe4b26.mp4")
label = Label(load_still("frames/ad_mg5/DR_start_hall.png"), (376, 1070, 700, 1444))
label.fit([raw[i] for i in (4, 12, 20, 70, 80, 92)])

# stray head: frame -> centre x, y and radii, in 720x1280 pixels
K = {22: (690, 228, 95, 85), 26: (682, 232, 95, 90), 28: (662, 230, 88, 92), 30: (645, 235, 88, 98), 32: (623, 235, 88, 98), 34: (598, 228, 88, 98),
     36: (565, 226, 88, 95), 38: (528, 222, 90, 92), 40: (490, 214, 88, 80), 42: (455, 206, 92, 76), 44: (428, 193, 88, 86), 46: (402, 190, 76, 86),
     48: (383, 188, 66, 84), 50: (365, 198, 68, 82), 52: (344, 210, 82, 72), 54: (333, 230, 80, 66), 56: (325, 256, 78, 56), 57: (308, 274, 74, 46), 58: (298, 284, 66, 40), 59: (290, 290, 56, 34)}
ks = sorted(K); plate = np.median(np.stack([f[:760] for f in raw[36:62]]), 0).astype("f4")
yy, xx = np.mgrid[0:760, 0:W].astype("f4")
def no_stray(f, i):
    if not ks[0] <= i <= ks[-1]: return f
    cx, cy, rx, ry = (1.5 * np.interp(i, ks, [K[k][j] for k in ks]) for j in range(4))
    r = np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)
    a = np.clip((1.12 - r) / .2, 0, 1)
    if i <= 30: a = a * np.clip((400 + 10 * max(0, i - 26) - yy) / 50, 0, 1)      # the burst itself stays
    f = f.copy(); f[:760] = f[:760] * (1 - a[..., None]) + plate * a[..., None]
    return f

nick = Image.open("renders/ad_mg5/tmp/nick.png").convert("RGBA")
gy, gx = np.mgrid[0:H, 0:W].astype("f4")
glow = np.exp(-(((gx - 1060) / 330) ** 2 + ((gy - 430) / 360) ** 2))[..., None]
pipe = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "24", "-i", "-",
                         *"-c:v libx264 -crf 15 -preset medium -pix_fmt yuv420p".split(), "renders/ad_mg5/tmp_long/dragon.mp4"], stdin=subprocess.PIPE)
for n in range(N):
    i = SRC0 + n if n < 57 else 70 + (n - 57) * 25 / (N - 1 - 57)                 # the roar pose is held a little longer
    i = min(round(i), len(raw) - 1); f = label.apply(no_stray(raw[i].astype("f4"), i))
    t = i - 21
    if 0 <= t < 14: f += (np.array([150, 225, 255], "f4") - f) * glow * 1.0 * (min(1, (t + 1) / 2) * np.exp(-.22 * max(0, t - 2)))
    f = np.clip(f, 0, 255); f = np.clip(cv2.addWeighted(f, 1.3, cv2.GaussianBlur(f, (0, 0), 1.6), -.3, 0), 0, 255)
    roar = np.clip((n - 60) / 5, 0, 1) * np.exp(-.03 * max(0, n - 66)); hit = np.exp(-.3 * (n - 9)) if n >= 9 else 0
    e = roar * .8 + hit; z = 1 + .0003 * n + .022 * e + .03 * roar
    M = np.array([[z, 0, W/2 * (1 - z) + 9 * e * np.sin(2.3 * n)], [0, z, H/2 * (1 - z) + 10 * e * np.cos(2.9 * n)]])
    f = cv2.warpAffine(f.astype("uint8"), M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    im = Image.fromarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)).convert("RGBA"); im.alpha_composite(nick, (0, 1740))
    pipe.stdin.write(im.convert("RGB").tobytes())
pipe.stdin.close(); assert pipe.wait() == 0
