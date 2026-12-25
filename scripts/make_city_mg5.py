"""MG5 "City lights up" spot, 86 frames 1080x1920 @ 24 for song frames 1302-1388 (sunset, after the glasses). Silent.
Usage: python scripts/make_city_mg5.py  -> renders/ad_mg5/tmp_long/city.mp4"""
import subprocess
import cv2
import numpy as np
from PIL import Image
from mg5_label import W, H, Label, load, load_still

N, SRC0, HIT, BEAT = 86, 7, 11, 17.28        # the charge hits the stone (raw 18) on the beat (song frame 1313)
raw = load("renders/raw/ad_mg5/CT_take1_51d2063f.mp4")
label = Label(load_still("frames/ad_mg5/CT_end_lit.png"), (343, 1088, 726, 1508))
label.fit([raw[i] for i in (8, 40, 60, 80, 95)])

# what may pulse: the city (not the sky, the bottle or the stone); the two avenues get running lights
end = raw[90].astype("f4"); b, g, r = (cv2.GaussianBlur(end[..., i], (0, 0), 2) for i in range(3))
yy, xx = np.mgrid[0:H, 0:W].astype("f4"); zone = ((yy > 960) & (yy < 1618) & ((xx < 330) | (xx > 752))).astype("f4")
city = cv2.GaussianBlur(zone, (0, 0), 6)[..., None]
road = cv2.GaussianBlur(zone * np.where(xx < 540, (r > 1.7 * b) & (r > 1.5 * g) & (r > 120) & (yy > 1060), (b > 1.5 * r) & (b > 130) & (yy > 1030)), (0, 0), 3)[..., None]
depth = np.clip((1618 - yy) / 600, 0, 1) ** .55                                  # 0 at the parapet, 1 at the horizon

nick = Image.open("renders/ad_mg5/tmp/nick.png").convert("RGBA")
pipe = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "24", "-i", "-",
                         *"-c:v libx264 -crf 15 -preset medium -pix_fmt yuv420p".split(), "renders/ad_mg5/tmp_long/city.mp4"], stdin=subprocess.PIPE)
for n in range(N):
    f = raw[SRC0 + n].astype("f4"); on = np.clip((n - 38) / 8, 0, 1)
    if on:
        p = (n - HIT) / BEAT; beat = np.exp(-4.5 * (p % 1))
        run = sum(np.exp(-((depth - q) / .07) ** 2) for q in ((p * 1.0) % 1.3 - .1, (p * 1.0 + .65) % 1.3 - .1))[..., None]
        lights = np.clip(f - 60, 0, None)
        f = f + on * (city * lights * .55 * beat + road * run * (70 + .9 * f))
    f = np.clip(label.apply(np.clip(f, 0, 255)), 0, 255)
    f = np.clip(cv2.addWeighted(f, 1.3, cv2.GaussianBlur(f, (0, 0), 1.6), -.3, 0), 0, 255)
    e = np.exp(-.2 * (n - HIT)) if n >= HIT else 0; t = np.clip((n - HIT) / (N - 1 - HIT), 0, 1)
    z = 1 + .12 * t ** .8 + .03 * e; cx, cy = W/2, 1180
    M = np.array([[z, 0, cx * (1 - z) + 11 * e * np.sin(2.3 * n)], [0, z, cy * (1 - z) + 12 * e * np.cos(2.9 * n)]])
    f = cv2.warpAffine(f.astype("uint8"), M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    im = Image.fromarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)).convert("RGBA"); im.alpha_composite(nick, (0, 1740))
    pipe.stdin.write(im.convert("RGB").tobytes())
pipe.stdin.close(); assert pipe.wait() == 0
