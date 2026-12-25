"""MG5 "Alabai" spot, 104 frames 1080x1920 @ 24 for song frames 0-104 (the very first shot). Silent.
Usage: python scripts/make_alabay_mg5.py  -> renders/ad_mg5/tmp_long/alabay.mp4"""
import subprocess
import cv2
import numpy as np
from PIL import Image
from mg5_label import W, H, Label, load, load_still

N, SLAM, BARK = 104, 43, 52                  # the bark (raw 46) is on the beat (song frame 52)
raw = load("renders/raw/ad_mg5/AL_take1_fea2629b.mp4")
# the light on the label changes with the step of the dog: one clean label for the start, another one for the growl
early = Label(load_still("frames/ad_mg5/AL_start_wolves.png"), (388, 1258, 690, 1582)); early.fit([raw[i] for i in (3, 9, 15)])
late = Label(load_still("frames/ad_mg5/AL_end_growl.png"), (388, 1256, 690, 1582)); late.fit([raw[i] for i in (60, 75, 95)])
A, B = early.track(raw, range(0, 60)), late.track(raw, range(95, 20, -1)); print("tracked", max(A), min(B))
def clean(f, t):
    i = min(round(t), 95); k = np.clip((t - 40) / 6, 0, 1)
    if i not in A: k = 1
    if i not in B: k = 0
    out = 0
    if k < 1: out = out + (1 - k) * early.apply(f, M=A[i], limit=46, soft=14)
    if k > 0: out = out + k * late.apply(f, M=B[i], limit=54, soft=18)
    return out

flow = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); yy, xx = np.mgrid[0:H, 0:W].astype("f4")
def at(t):                                   # frame between two frames, for the calm start and the last second
    i = int(t); u = t - i
    if u < .02 or i + 1 >= len(raw): return raw[min(i, 95)].astype("f4")
    a, b = raw[i], raw[i+1]; ga, gb = (cv2.resize(cv2.cvtColor(q, cv2.COLOR_BGR2GRAY), (W//2, H//2)) for q in (a, b))
    v = 2 * cv2.resize(flow.calc(ga, gb, None), (W, H))
    p = cv2.remap(a, xx - u * v[..., 0], yy - u * v[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype("f4")
    q = cv2.remap(b, xx + (1-u) * v[..., 0], yy + (1-u) * v[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype("f4")
    return p * (1 - u) + q * u

nick = Image.open("renders/ad_mg5/tmp/nick.png").convert("RGBA")
pipe = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "24", "-i", "-",
                         *"-c:v libx264 -crf 15 -preset medium -pix_fmt yuv420p".split(), "renders/ad_mg5/tmp_long/alabay.mp4"], stdin=subprocess.PIPE)
for n in range(N):
    t = float(np.interp(n, [0, 26, 78, 103], [0, 20, 72, 95])); f = at(t)
    f = clean(f, t)
    f = np.clip(f, 0, 255); f = np.clip(cv2.addWeighted(f, 1.3, cv2.GaussianBlur(f, (0, 0), 1.6), -.3, 0), 0, 255)
    e = (.7 * np.exp(-.3 * (n - SLAM)) if n >= SLAM else 0) + (1.2 * np.exp(-.14 * (n - BARK)) if n >= BARK else 0)
    z = 1.012 + .0007 * n + .022 * e + .02 * np.clip((n - 70) / 33, 0, 1); cy = 1000
    M = np.array([[z, 0, W/2 * (1 - z) + 10 * e * np.sin(2.3 * n)], [0, z, cy * (1 - z) + 12 * e * np.cos(2.9 * n)]])
    f = cv2.warpAffine(f.astype("uint8"), M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    im = Image.fromarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)).convert("RGBA"); im.alpha_composite(nick, (0, 1740))
    pipe.stdin.write(im.convert("RGB").tobytes())
pipe.stdin.close(); assert pipe.wait() == 0
