"""MG5 "Transformer" spot, 104 frames 1080x1920 @ 24: motorcycle -> bottle, clean label, lettering.
It closes the long ad after the song, at native speed, so that it stays in sync with its own real sound.
The generated video garbles the small print, so the label of the approved still is registered to every frame and put over it.
Usage: python scripts/make_transformer_mg5.py  -> renders/ad_mg5/tmp_long/transformer.mp4"""
import subprocess
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

RAW, OUT = "renders/raw/ad_mg5/TR_take1_45bc472a.mp4", "renders/ad_mg5/tmp_long/transformer.mp4"
W, H, N = 1080, 1920, 104
HIT = 58                                     # shockwave
WORDS = (68, 77)                             # "MG5", then "güýçli energiýa"

cap, raw = cv2.VideoCapture(RAW), []
while (r := cap.read())[0]: raw.append(cv2.resize(r[1], (W, H), interpolation=cv2.INTER_LANCZOS4))
still = cv2.resize(cv2.imdecode(np.fromfile("frames/ad_mg5/TR_end_bottle.png", np.uint8), 1), (W, H), interpolation=cv2.INTER_LANCZOS4)

# --- clean label
x0, y0, x1, y1 = 355, 1085, 740, 1510        # registration window
mask = np.zeros((H, W), "f4"); cv2.rectangle(mask, (372, 1104), (724, 1494), 1, -1); mask = cv2.GaussianBlur(mask, (0, 0), 5)
gray = lambda i: cv2.GaussianBlur(cv2.cvtColor(i, cv2.COLOR_BGR2GRAY), (0, 0), 1.5).astype("f4")
tpl = gray(still)[y0:y1, x0:x1]
def clean_label(f, amount):
    m = np.array([[1, 0, 30], [0, 1, 30]], "f4")
    _, m = cv2.findTransformECC(tpl, gray(f)[y0-30:y1+30, x0-30:x1+30], m, cv2.MOTION_AFFINE, (3, 80, 1e-6))
    A = np.eye(3); A[:2] = m
    A = np.array([[1, 0, x0-30], [0, 1, y0-30], [0, 0, 1.]]) @ A @ np.array([[1, 0, -x0], [0, 1, -y0], [0, 0, 1.]])
    s = cv2.warpAffine(still, A[:2], (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype("f4")
    a = cv2.warpAffine(mask, A[:2], (W, H))
    lo = lambda i: cv2.GaussianBlur(i.astype("f4"), (0, 0), 9)
    diff = np.abs(lo(f) - lo(s)).max(2)      # sparks and dust in front of the label stay in front
    a = (a * np.clip((60 - diff) / 25, 0, 1) * amount)[..., None]
    return np.clip(f * (1 - a) + s * a, 0, 255).astype("uint8")

# --- lettering: first two parts of the approved phrase
full = Image.open("frames/ad_mg5/text_phrase_keyed.png")
def part(poly, minus=None):
    m = Image.new("L", full.size, 0); d = ImageDraw.Draw(m); d.polygon([(x - 10, y - 85) for x, y in poly], fill=255)
    if minus: d.polygon([(x - 10, y - 85) for x, y in minus], fill=0)
    a = np.asarray(full).copy(); a[..., 3] = (a[..., 3] * (np.asarray(m) / 255.)).astype("uint8"); return Image.fromarray(a, "RGBA")
P1 = [(0, 0), (735, 0), (735, 240), (655, 440), (620, 515), (350, 520), (95, 560), (0, 560)]
P2 = [(0, 0), (1672, 0), (1672, 500), (1180, 500), (900, 505), (620, 515), (350, 520), (95, 560), (0, 560)]
k = 1000 / full.width
words = [p.resize((1000, round(full.height * k)), Image.LANCZOS) for p in (part(P1), part(P2, P1))]
centers = [(220 * k, 200 * k), (1130 * k, 230 * k)]
nick = Image.open("renders/ad_mg5/tmp/nick.png").convert("RGBA")

def lettering(n):
    c = Image.new("RGBA", (W, H))
    for w, (cx, cy), st in zip(words, centers, WORDS):
        t = n - st
        if t < 0: continue
        sc = 1 + .55 * np.exp(-.75 * t) * np.cos(.9 * t)
        l = w.resize((round(w.width * sc), round(w.height * sc)), Image.LANCZOS)
        a = np.asarray(l).astype("f4"); a[..., :3] += (255 - a[..., :3]) * .75 * np.exp(-.6 * t)
        X, Y = round(40 + cx - cx * sc), round(70 + cy - cy * sc)
        t_ = Image.new("RGBA", (W, H)); t_.paste(Image.fromarray(a.astype("uint8"), "RGBA"), (X, Y)); c.alpha_composite(t_)
    sh = Image.new("RGBA", (W, H), (4, 8, 30, 0)); sh.putalpha(c.getchannel("A").filter(ImageFilter.GaussianBlur(12)).point(lambda v: int(v * .55)))
    sh.alpha_composite(c); return sh

pipe = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "24", "-i", "-",
                         *"-c:v libx264 -crf 15 -preset medium -pix_fmt yuv420p".split(), OUT], stdin=subprocess.PIPE)
for n in range(N):
    src = min(n, len(raw) - 1); f = raw[src]  # last 8 frames: the still bottle, slow zoom goes on
    if src >= 55: f = clean_label(f, min(1, (src - 54) / 4))
    f = np.clip(cv2.addWeighted(f, 1.35, cv2.GaussianBlur(f, (0, 0), 1.6), -.35, 0), 0, 255)
    t = n - HIT; z, dx, dy, fl = 1.0 + .0004 * n, 0, 0, 0
    if t >= 0:
        e = np.exp(-.22 * t); z += .07 * e; dx, dy = 16 * e * np.sin(2.1 * t + .6), 22 * e * np.cos(2.6 * t); fl = .75 * np.exp(-.7 * t)
        z += .012 * e                        # spare edge for the shake
    M = np.array([[z, 0, W/2 * (1 - z) + dx], [0, z, H/2 * (1 - z) + dy]])
    f = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT).astype("f4")
    f += (np.array([200, 240, 255], "f4") - f) * fl
    im = Image.fromarray(cv2.cvtColor(np.clip(f, 0, 255).astype("uint8"), cv2.COLOR_BGR2RGB)).convert("RGBA")
    im.alpha_composite(lettering(n)) if n >= WORDS[0] else None
    im.alpha_composite(nick, (0, 1740)); pipe.stdin.write(im.convert("RGB").tobytes())
pipe.stdin.close(); assert pipe.wait() == 0
