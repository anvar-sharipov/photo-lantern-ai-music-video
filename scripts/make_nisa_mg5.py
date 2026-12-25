"""MG5 "Treasure of Nisa" spot, 85 frames 1080x1920 @ 24 for song frames 180-265 (after the first kick). Silent.
Usage: python scripts/make_nisa_mg5.py  -> renders/ad_mg5/tmp_long/nisa.mp4"""
import subprocess
import cv2
import numpy as np
from PIL import Image
from mg5_label import W, H, Label, load, load_still

N, SRC0, HIT, BEAT = 85, 4, 27, 17.28        # the doors are open, the bottle shines (raw 31) on the beat (song frame 207)
raw = load("renders/raw/ad_mg5/NI_take1_021b4756.mp4")
label = Label(load_still("frames/ad_mg5/NI_end_treasure.png"), (376, 862, 704, 1203))
track = label.track(raw, range(95, 20, -1)); first = min(track); print("label tracked from raw frame", first)
bottle = np.zeros((H, W), "f4")              # in the still; follows the label
cv2.fillPoly(bottle, [np.array([[455, 272], [622, 272], [625, 400], [637, 650], [712, 800], [712, 1372], [368, 1372], [368, 800], [446, 650], [455, 400]])], 1)
bottle = cv2.GaussianBlur(bottle, (0, 0), 5)
yy, xx = np.mgrid[0:H, 0:W].astype("f4"); ang = np.arctan2(yy - 800, xx - 540); dist = np.hypot(xx - 540, yy - 800)
fall = np.exp(-(dist / 620) ** 2)[..., None]; floor = np.clip((1500 - yy) / 200, 0, 1)[..., None]
rng = np.random.default_rng(5); K = 90
px, py, pv, ps, pt = rng.uniform(0, W, K), rng.uniform(0, 1500, K), rng.uniform(1.5, 5, K), rng.uniform(1.2, 3.4, K), rng.uniform(0, 6.3, K)

nick = Image.open("renders/ad_mg5/tmp/nick.png").convert("RGBA")
pipe = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "24", "-i", "-",
                         *"-c:v libx264 -crf 15 -preset medium -pix_fmt yuv420p".split(), "renders/ad_mg5/tmp_long/nisa.mp4"], stdin=subprocess.PIPE)
for n in range(N):
    i = SRC0 + n; f = raw[i].astype("f4"); on = np.clip((n - 32) / 12, 0, 1)
    if i in track: f = label.apply(f, min(1, (i - first + 1) / 5), track[i])
    if on and i in track:
        free = (1 - cv2.warpAffine(bottle, track[i], (W, H)))[..., None]; beat = np.exp(-4 * (((n - HIT) / BEAT) % 1))
        rays = np.clip(np.sin(ang * 9 + n * .075) * .6 + np.sin(ang * 14 - n * .05) * .4, 0, 1)[..., None]
        f = f + on * free * floor * fall * np.array([70, 165, 235], "f4") * (.42 * rays + .22 * beat)
        dust = np.zeros((H, W), "f4")
        for k in range(K):
            x, y = px[k] + 22 * np.sin(pt[k] + n * .06), (py[k] - pv[k] * n) % 1500
            cv2.circle(dust, (int(x), int(y)), int(np.ceil(ps[k])), float(.5 + .5 * np.sin(pt[k] + n * .5)), -1, cv2.LINE_AA)
        dust = np.clip(cv2.GaussianBlur(dust, (0, 0), 1.2) + 1.5 * cv2.GaussianBlur(dust, (0, 0), 6), 0, 1)[..., None]
        f = f + on * free * dust * (np.array([150, 225, 255], "f4") - f * .5)
    f = np.clip(f, 0, 255); f = np.clip(cv2.addWeighted(f, 1.3, cv2.GaussianBlur(f, (0, 0), 1.6), -.3, 0), 0, 255)
    e = np.exp(-.2 * (n - HIT)) if n >= HIT else .35 * (9 < n)                     # heavy doors shake the ground
    z = 1.012 + .025 * (e if n >= HIT else 0) + .13 * np.clip((n - 30) / (N - 1 - 30), 0, 1); cy = 960
    M = np.array([[z, 0, W/2 * (1 - z) + 9 * e * np.sin(2.3 * n)], [0, z, cy * (1 - z) + 11 * e * np.cos(2.9 * n)]])
    f = cv2.warpAffine(f.astype("uint8"), M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    im = Image.fromarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)).convert("RGBA"); im.alpha_composite(nick, (0, 1740))
    pipe.stdin.write(im.convert("RGB").tobytes())
pipe.stdin.close(); assert pipe.wait() == 0
