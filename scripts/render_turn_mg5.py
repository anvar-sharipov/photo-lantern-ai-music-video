"""Render the MG5 bottle macro: real unwrapped label, full turn, cold droplets, red/blue light. 1080x1920, 24 fps.
Usage: python scripts/render_turn_mg5.py LABEL.png OUT.mp4 [frame numbers for a still test -> OUT_test.png]
LABEL.png covers exactly 360 degrees; the logo centre must be in the middle column."""
import sys, subprocess
from concurrent.futures import ThreadPoolExecutor
import cv2, numpy as np
cv2.setNumThreads(1)
W, H, N, TAU = 1080, 1920, 96, 2 * np.pi
R, LAB_TOP, TURNS = 440., 470, 1.25          # bottle radius in px, top of the label, number of turns
label = cv2.imread(sys.argv[1]).astype(np.float32) / 255
TW = round(TAU * R); LH = round(label.shape[0] * TW / label.shape[1]); TH = H + 160
label = cv2.resize(label, (TW, LH), interpolation=cv2.INTER_CUBIC).clip(0, 1)

# --- surface: dark plastic + label (texture space: x = angle, y = height)
alb = np.full((TH, TW, 3), (.030, .014, .016), np.float32)
alb[LAB_TOP:LAB_TOP + LH] = label
matte = np.zeros((TH, TW), np.float32); matte[LAB_TOP:LAB_TOP + LH] = 1

# --- droplets: spherical caps of many sizes, wrapped around the bottle
rng = np.random.default_rng(5); hgt = np.zeros((TH, TW), np.float32); wet = np.zeros((TH, TW), np.float32)
taken = np.zeros((TH, TW), bool)
for count, lo, hi in ((90, 15, 25), (520, 8, 15), (2600, 4, 8), (9000, 1.8, 4)):
    for _ in range(count):
        r = rng.uniform(lo, hi); cx, cy = rng.integers(0, TW), rng.integers(30, TH - 30)
        if taken[cy, cx]: continue
        ry = r * rng.uniform(1., 1.35); k = int(ry + 3)
        yy, xx = np.mgrid[max(0, cy - k):min(TH, cy + k + 1), cx - k:cx + k + 1]; xi = xx % TW
        e = 1 - ((xx - cx) / r) ** 2 - ((yy - cy) / ry) ** 2
        cap = np.sqrt(np.clip(e, 0, None)) * r * .62
        hgt[yy, xi] = np.maximum(hgt[yy, xi], cap); wet[yy, xi] = np.maximum(wet[yy, xi], np.clip(e * r * .5, 0, 1))
        taken[yy, xi] |= e > -.5
pad = 40; hp = cv2.GaussianBlur(np.pad(hgt, ((0, 0), (pad, pad)), "wrap"), (0, 0), .7)
NX = -cv2.Sobel(hp, cv2.CV_32F, 1, 0, scale=1 / 8)[:, pad:-pad]; NY = -cv2.Sobel(hp, cv2.CV_32F, 0, 1, scale=1 / 8)[:, pad:-pad]
shadow = np.roll(cv2.GaussianBlur(wet, (0, 0), 3), 5, 0) * (1 - wet)
wrap = lambda t: cv2.copyMakeBorder(t, 0, 0, 2, 2, cv2.BORDER_WRAP)
ALB, MAT, GEO = wrap(alb), wrap(matte), wrap(np.dstack([NX, NY, wet, shadow]))

# --- static screen geometry: the bottle narrows to the shoulder, label edges curve like a real cylinder
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
rad = np.full((H, W), R, np.float32); up = np.clip(250 - yy, 0, None); rad -= up ** 2 / 560
low = LAB_TOP + LH + 60; rad -= 9 * np.exp(-((yy - low) / 16) ** 2)
s = (xx - W / 2 + .5) / rad; inside = np.clip((1 - np.abs(s)) * R / 1.5, 0, 1)
s = np.clip(s, -.9995, .9995); ang = np.arcsin(s); cz = np.cos(ang)
TY = yy + 30 - 46 * (cz - 1)
smooth = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
RED, BLUE, WHITE = (np.array(c, np.float32) for c in ((.10, .05, 1.), (1., .42, .06), (1., .97, .94)))   # BGR

def angle(n):
    """Fast start, eases into the logo, then keeps creeping so the shot never freezes."""
    t = n / (N - 1); e = 1 - (1 - min(t / .86, 1)) ** 2.3
    return TAU * TURNS * (1 - e) - .05 * max(0, t - .80) / .20

def lights(nx, ny, nz):
    """Reflected studio: white strip box, red and blue side boxes. Input: surface normal."""
    rx, ry = 2 * nz * nx, 2 * nz * ny
    strip = smooth(.10, .16, rx + .62) * smooth(.10, .16, -.30 - rx + .0) * smooth(-.95, -.5, -np.abs(ry))
    red = smooth(-.72, -.98, rx) * 1.0; blue = smooth(.72, .98, rx)
    return strip, red, blue

def frame(n):
    u = ((ang + angle(n)) / TAU + .5) % 1 * TW + 2 - .5; u = u.astype(np.float32); v = TY.astype(np.float32)
    g = cv2.remap(GEO, u, v, cv2.INTER_LINEAR); dx, dy, w, sh = g[..., 0], g[..., 1], g[..., 2], g[..., 3]
    # droplets act as small lenses over the label
    ur = np.clip(u + dx * w * 13, 0, TW + 3); vr = v + dy * w * 13
    col = cv2.remap(ALB, ur.astype(np.float32), vr.astype(np.float32), cv2.INTER_CUBIC).clip(0, 1); m = cv2.remap(MAT, u, v, cv2.INTER_LINEAR)
    # normals: bottle + droplets, in view space
    nx, ny, nz = s * 1. + cz * dx, dy, cz - s * dx
    l = np.sqrt(nx * nx + ny * ny + nz * nz); nx, ny, nz = nx / l, ny / l, np.clip(nz / l, 0, 1)
    key = .42 + 1.10 * np.clip(.25 * -s + .97 * cz, 0, 1) ** 1.4
    out = col * (key * (1 - .55 * sh) * (1 + .18 * w * np.clip(dy, -1, 1)))[..., None]
    tint = (1.1 - .55 * m)[..., None]
    out += col * tint * (smooth(.15, 1, -s)[..., None] * RED + smooth(.15, 1, s)[..., None] * BLUE)
    # sharp reflections: strong on water and bare plastic, soft on the label
    st0, rd0, bl0 = lights(s, 0 * s, cz); st, rd, bl = lights(nx, ny, nz)
    gloss = (.34 - .25 * m) * (1 - w)
    out += (gloss * st0 + w * .80 * st)[..., None] * WHITE
    fr = .25 + .75 * (1 - nz) ** 2
    out += ((gloss * 1.5 * rd0 + w * rd * fr) * 1.1)[..., None] * RED + ((gloss * 1.5 * bl0 + w * bl * fr) * 1.1)[..., None] * BLUE
    hx, hy, hz = -.36, -.46, .81                                              # tiny hot spot on every drop
    out += (np.clip(nx * hx + ny * hy + nz * hz, 0, 1) ** 260 * w * 1.6)[..., None] * WHITE
    rim = smooth(.90, .995, np.abs(s)); out += (rim * (s < 0) * .75)[..., None] * RED + (rim * (s > 0) * .75)[..., None] * BLUE
    out *= inside[..., None]
    glow = cv2.GaussianBlur(cv2.resize(np.clip(out - .72, 0, 2), (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 7)
    out += cv2.resize(glow, (W, H)) * .55
    out = np.where(out < .7, out, .7 + .3 * (1 - np.exp(-(out - .7) / .3)))     # soft highlight roll-off
    return (np.clip(out, 0, 1) * 255 + .5).astype(np.uint8)

if __name__ == "__main__":
    if len(sys.argv) > 3:
        ns = [int(x) for x in sys.argv[3:]]
        with ThreadPoolExecutor(6) as ex: cv2.imwrite(sys.argv[2] + "_test.png", np.hstack(list(ex.map(frame, ns))))
    else:
        ff = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "24", "-i", "-",
                               "-c:v", "libx264", "-crf", "12", "-preset", "medium", "-pix_fmt", "yuv420p", sys.argv[2]], stdin=subprocess.PIPE)
        with ThreadPoolExecutor(8) as ex:
            for k in range(0, N, 8):                                          # small batches keep memory low
                for f in ex.map(frame, range(k, min(N, k + 8))): ff.stdin.write(f.tobytes())
        ff.stdin.close(); sys.exit(ff.wait())
