"""MG5 "City lights up": one geometry for both Flow frames.
CT_lit_src -> CT_end_lit (the two curved towers replaced); CT_end_lit + CT_dark_src -> CT_start_dark (same city, lights off)."""
import cv2
import numpy as np
P = "frames/ad_mg5/"
rd = lambda n: cv2.imdecode(np.fromfile(P + n, np.uint8), 1).astype("f4")
dark, lit = rd("CT_dark_src.png"), rd("CT_lit_src.png")
lit = cv2.resize(lit, (941, 1672), interpolation=cv2.INTER_CUBIC).clip(0, 255); H, W = lit.shape[:2]
soft = lambda m, s: cv2.GaussianBlur(m.astype("f4"), (0, 0), s)[..., None]

# towers: sea and sky from the rows next to them, then two plain blocks from the same picture
x0, x1 = 204, 282; src = lit.copy(); t = np.linspace(0, 1, x1 - x0)[None, :, None]
fill = lit[806:866, x0-6:x0].mean(1, keepdims=True) * (1 - t) + lit[806:866, x1:x1+6].mean(1, keepdims=True) * t
m = np.zeros((H, W)); m[800:864, x0+3:x1-3] = 1; full = lit.copy(); full[806:866, x0:x1] = fill + np.random.default_rng(1).normal(0, 1.5, fill.shape)
a = soft(m, 1.5); a[:806] = 0; lit = lit * (1 - a) + full * a
for (sx0, sy0, sx1, sy1), (dx, w, h, base) in (((52, 1003, 87, 1045), (214, 21, 44, 876)), ((97, 996, 122, 1043), (240, 15, 34, 876)), ((52, 1003, 87, 1045), (259, 14, 26, 876))):
    b = cv2.resize(src[sy0:sy1, sx0:sx1], (w, h), interpolation=cv2.INTER_AREA); k = np.zeros((H, W)); k[base-h:base, dx:dx+w] = 1
    q = lit.copy(); q[base-h:base, dx:dx+w] = b; k = soft(k, .6); lit = lit * (1 - k) + q * k

# bottle of the dark frame moved exactly onto the bottle of the lit one
g = lambda i: cv2.GaussianBlur(cv2.cvtColor(i.astype("uint8"), cv2.COLOR_BGR2GRAY), (0, 0), 1.5).astype("f4")
reg = np.zeros((H, W), "uint8"); reg[940:1320, 312:632] = 1; reg[285:400, 392:545] = 1
c, M = cv2.findTransformECC(g(lit), g(dark), np.eye(2, 3, dtype="f4"), cv2.MOTION_AFFINE, (3, 200, 1e-7), reg, 5); print("bottle fit", round(c, 3), M.round(3).tolist())
dark = cv2.warpAffine(dark, M, (W, H), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE).clip(0, 255)

# lights off
lum = lit.max(2); sea = np.zeros((H, W), "uint8")
cv2.fillPoly(sea, [np.array([[0, 893], [60, 895], [130, 900], [190, 912], [216, 930], [214, 950], [190, 965], [160, 985], [120, 1005], [60, 1020], [0, 1034]])], 1)
tone = lit[843:858, 5:120].mean((0, 1)); rows = np.linspace(1.05, .7, H - 890)[:, None, None]
calm = np.zeros_like(lit); calm[890:] = tone * rows; rip = cv2.GaussianBlur(np.random.default_rng(2).normal(0, 1, (H, W)).astype("f4"), (0, 0), sigmaX=9, sigmaY=.8); calm += (rip / rip.std() * 2.2)[..., None]
s = soft(sea, 1.2); fine = lum - cv2.GaussianBlur(lum, (0, 0), 6)
off = 4 + 25 * (1 - np.exp(-np.maximum(lum - 14, 0) / 95)) + np.clip(fine, -25, 25) * .10
off = off[..., None] * np.array([1.35, 1.02, .86], "f4"); off = off * (1 - s) + calm * s
ground = np.zeros((H, W), "uint8")
cv2.fillPoly(ground, [np.array([[0, 887], [30, 881], [60, 873], [90, 866], [150, 859], [195, 853], [212, 853], [213, 832], [236, 832], [237, 842], [256, 842], [258, 850], [275, 850], [278, 854], [330, 854], [330, 1440], [0, 1440]])], 1)
cv2.fillPoly(ground, [np.array([[600, 830], [700, 800], [800, 772], [900, 752], [941, 758], [941, 1440], [600, 1440]])], 1)
gm = soft(ground, 1.2); out = lit * (1 - gm) + off * gm

# bottle, its edge glow and the stone come from the dark frame
prof = [(270, 372, 566), (400, 366, 570), (460, 366, 572), (600, 360, 584), (740, 340, 606), (800, 300, 640), (860, 282, 660), (1440, 282, 662)]
ys = np.arange(H); L, R = (np.interp(ys, [p[0] for p in prof], [p[j] for p in prof]) for j in (1, 2)); xx = np.arange(W)[None]
bm = ((xx > L[:, None]) & (xx < R[:, None]) & (ys[:, None] > 262)) | (ys[:, None] > 1412); bm = soft(bm, 5); bm[1420:] = 1
out = out * (1 - bm) + dark * bm
for n, i in (("CT_start_dark.png", out), ("CT_end_lit.png", lit)): cv2.imencode(".png", i.clip(0, 255).astype("uint8"))[1].tofile(P + n)
