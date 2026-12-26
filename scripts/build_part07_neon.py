"""Scene 07, night neon city, from song frame 1966 (81.92 s, the word "Kimdir"), 720x1280 @ 24, silent.
Every shot: raw file, first song frame, time map (song second : take second), beats with a zoom punch, extra zoom map, options:
centre = zoom centre, flare = frames of headlight burn-out at the end, glow = frames of light fading at the start, whip / whip_in = frames of whip pan at the end / start,
phones = extra phone flashes in the crowd, boom = moment of a hard camera shake.
Usage: python scripts/build_part07_neon.py  -> renders/edits/part07_neon.mp4"""
import subprocess
import cv2
import numpy as np

W, H, R = 720, 1280, "renders/raw/07_neon/"
END = 2622                                   # song frame after the last shot
NEON_ON = [1.5, .30, 1.3, .55, 1.12]         # the city lights flicker on after the blackout
SHOTS = [
    # far -> right in front of the lens, faster and faster, the headlight burns the picture out into the next shot
    ("07A_take1.mp4", 1966, [(81.92, 4/24), (82.65, 38/24), (83.13, 64/24), (83.62, 95/24)], (82.16, 82.65, 83.13),
     [(81.92, 1.0), (82.65, 1.05), (83.13, 1.12), (83.62, 1.42)], dict(flare=5)),
    # gossip in close-up; raw 21-55 is cut out (a phone appears from nowhere, a stray hand)
    ("07B_take1.mp4", 2007, [(83.62, 0), (84.59, 20/24)], (84.10,), [(83.62, 1.50), (84.59, 1.68)], dict(centre=(.30, .36), glow=5)),
    # wide: he roars past, heads turn, whip pan after him
    ("07B_take1.mp4", 2030, [(84.59, 57/24), (85.07, 74/24), (85.55, 92/24)], (84.59, 85.07), [(84.59, 1.0), (85.55, 1.10)], dict(centre=(.75, .5), whip=4)),
    # sings line 1; syllables of the take on the syllables of the song: Se(85.72) .. nä(86.72) m i sh(86.95) iň b(87.17) ar
    ("07C_take1.mp4", 2053, [(85.55, 5/24), (85.72, .47), (86.72, 2.0), (86.83, 2.09), (86.87, 2.13), (86.95, 2.35), (87.07, 2.47), (87.17, 2.71), (87.21, 2.76), (87.35, 3.0), (87.46, 3.05)],
     (86.04, 86.52, 87.00), [(85.55, 1.0), (86.6, 1.06), (87.46, 1.16)], dict(centre=(.45, .2), whip_in=4)),
    # they laugh and film him (upper part of the picture only)
    ("07B_take1.mp4", 2099, [(87.46, 26/24), (88.45, 48/24)], (87.49, 87.97), [(87.46, 1.70), (88.45, 1.76)], dict(centre=(.065, .253))),
    # face close-up, line 2: "näme işiň bar"
    ("07C_take1.mp4", 2123, [(88.45, 1.85), (88.65, 2.0), (88.765, 2.09), (88.805, 2.13), (88.885, 2.35), (89.005, 2.47), (89.105, 2.71), (89.145, 2.76), (89.29, 3.0), (89.42, 3.14)],
     (88.45, 88.94), [(88.45, 1.62), (89.42, 1.74)], dict(centre=(.40, .03))),
    # corridor of phones, twice the speed of the take; second half cuts closer on the beat
    ("07D_take1.mp4", 2146, [(89.42, 1/24), (90.39, 46/24)], (89.42, 89.90), [(89.42, 1.0), (90.39, 1.08)], dict(centre=(.5, .3), phones=1)),
    ("07D_take1.mp4", 2169, [(90.39, 52/24), (91.36, 95/24)], (90.39, 90.87), [(90.39, 1.12), (90.87, 1.18), (91.36, 1.42)], dict(centre=(.52, .28), phones=1, flare=4)),
    # the whispering lips grow, he smashes through them on the beat before "bozma" (raw 53)
    ("07E_take1.mp4", 2193, [(91.36, 8/24), (92.79, 52.4/24), (92.81, 53.6/24), (93.46, 86/24)], (91.36, 91.84, 92.32),
     [(91.36, 1.0), (92.32, 1.12), (92.79, 1.38), (92.80, 1.0), (93.46, 1.16)], dict(centre=(.5, .32), glow=4, boom=92.80, flare=3)),
    # trio, line 1: Se(93.5) .. nä(94.46) sh(94.71) bar(94.93); the arms open on "näme"
    ("07F_take1.mp4", 2243, [(93.46, .47), (94.28, 2.12), (94.46, 2.65), (94.57, 2.77), (94.70, 3.03), (94.83, 3.19), (94.92, 3.38), (95.08, 3.6), (95.20, 3.75)],
     (93.77, 94.26, 94.74), [(93.46, 1.28), (95.20, 1.42)], dict(centre=(.48, .27), glow=4)),
    # line 2: his face, then everybody with "no-no" fingers
    ("07F_take1.mp4", 2284, [(95.17, .47), (96.19, 2.1)], (95.22, 95.71), [(95.17, 1.95), (96.19, 2.08)], dict(centre=(.45, .055))),
    ("07F_take1.mp4", 2309, [(96.19, 2.5), (96.36, 2.62), (96.52, 2.77), (96.68, 3.03), (96.78, 3.19), (96.87, 3.38), (97.05, 3.6), (97.16, 3.75)],
     (96.19, 96.68), [(96.19, 1.0), (97.16, 1.09)], dict(centre=(.48, .2))),
    # sings in the mirror: "Näme işiň bar, nämä nämä işiň bar"
    ("07H_take1.mp4", 2332, [(97.16, .10), (97.38, .37), (97.50, .55), (97.58, .70), (97.64, .82), (97.77, .95), (97.87, 1.22), (98.05, 1.5), (98.10, 2.0), (98.20, 2.2), (98.36, 2.48),
                             (98.50, 2.85), (98.58, 2.98), (98.73, 3.1), (98.84, 3.40), (99.0, 3.6), (99.10, 3.72)],
     (97.16, 97.64, 98.13, 98.61), [(97.16, 1.0), (99.10, 1.14)], dict(centre=(.5, .22))),
    # light braid from above; raw 42-67 is cut out (the two women overlap)
    ("07G_take1.mp4", 2378, [(99.09, 6/24), (100.06, 41/24)], (99.09, 99.58), [(99.09, 1.0), (100.06, 1.10)], dict(centre=(.5, .4), glow=3)),
    ("07G_take1.mp4", 2401, [(100.06, 68/24), (101.03, 94/24)], (100.06, 100.54), [(100.06, 1.22), (101.03, 1.0)], dict(centre=(.5, .45))),
    # tunnel, the fists meet (raw 54) on the beat 102.96
    ("07I_take1.mp4", 2425, [(101.03, 6/24), (102.94, 52/24)], (101.03, 102.00), [(101.03, 1.0), (102.94, 1.10)], dict(centre=(.45, .35), glow=3)),
    ("07I_take1.mp4", 2471, [(102.96, 54/24), (103.93, 75/24)], (102.96, 103.45), [(102.96, 1.30), (103.93, 1.42)], dict(centre=(.44, .30))),
    ("07I_take1.mp4", 2494, [(103.93, 75/24), (104.90, 95/24)], (103.93, 104.42), [(103.93, 1.0), (104.90, 1.08)], dict(centre=(.45, .35))),
    # mirror again, only his face: the same words 7.74 s later, ends with the wink
    ("07H_take1.mp4", 2518, [(t + 7.74, x) for t, x in ((97.16, .10), (97.38, .37), (97.50, .55), (97.58, .70), (97.64, .82), (97.77, .95), (97.87, 1.22), (98.05, 1.5), (98.10, 2.0), (98.20, 2.2),
                             (98.36, 2.48), (98.50, 2.85), (98.58, 2.98), (98.73, 3.1), (98.84, 3.40), (99.0, 3.6), (99.10, 3.8))],
     (104.90, 105.87), [(104.90, 1.50), (106.84, 1.66)], dict(centre=(.665, .13))),
    # arrival at the club: the skid starts on the beat 107.80
    ("07J_take1.mp4", 2564, [(106.84, 8/24), (107.79, 48/24)], (106.84, 107.32), [(106.84, 1.0), (107.79, 1.14)], dict(centre=(.5, .38), glow=3)),
    ("07J_take1.mp4", 2587, [(107.80, 50/24), (108.29, 65/24), (109.25, 94/24)], (107.80, 108.29, 108.77), [(107.80, 1.20), (109.25, 1.36)], dict(centre=(.5, .42))),
]

def street_blur(raw):
    """07H: shop signs with letters pass above the mirror -> the street outside the mirror (it does not move in the picture) becomes streaks of light"""
    edge = [(0, 312), (22, 270), (60, 232), (120, 205), (180, 181), (240, 165), (300, 151), (360, 143), (420, 133), (480, 127), (560, 125), (601, 128), (630, 147), (656, 183), (680, 233), (701, 292), (709, 350), (720, 352), (720, 0), (0, 0)]
    M = np.zeros((480, W), np.float32); cv2.fillPoly(M, [np.int32(edge)], 1.0)
    L = 220; K = np.zeros((L + 1, L + 1), np.float32); d = np.array([np.cos(.3), np.sin(.3)]) * L / 2
    cv2.line(K, tuple(int(v) for v in L / 2 - d), tuple(int(v) for v in L / 2 + d), 1.0, 5); K /= K.sum()
    bt = cv2.BORDER_REPLICATE; den = cv2.filter2D(M, -1, K, borderType=bt)[..., None] + 1e-4; a = np.minimum(cv2.GaussianBlur(M, (0, 0), 2), M)[..., None]
    for f in raw:
        t = f[:480].astype(np.float32); f[:480] = (t * (1 - a) + .85 * cv2.filter2D(t * M[..., None], -1, K, borderType=bt) / den * a).clip(0, 255).astype(np.uint8)
    return raw

def no_sign(raw):
    """raw 7-29 of 07C: a shop sign with letters moves behind his head -> painted over with its surroundings"""
    for n in range(7, 30):
        f = raw[n]; right = int(np.interp(n, [7, 16, 28, 29], [813, 692, 540, 527])); x0, x1, y0, y1 = max(488, right - 150), min(W, right + 14), 100, 196
        if x1 - x0 < 8: continue
        roi = f[y0:y1, x0:x1]; m = ((roi[..., 0] > 165) & (roi[..., 1] > 110)).astype(np.uint8); m = cv2.dilate(m, np.ones((17, 17), np.uint8))
        big = f[y0-40:y1+40, x0-20:].copy(); M = np.zeros(big.shape[:2], np.uint8); M[40:40+y1-y0, 20:20+x1-x0] = m
        fill = cv2.blur(cv2.inpaint(big, M, 5, cv2.INPAINT_TELEA), (31, 5)); a = cv2.GaussianBlur(M.astype(np.float32), (0, 0), 3)[..., None]
        f[y0-40:y1+40, x0-20:] = (big * (1 - a) + fill * a).astype(np.uint8)
    return raw

def phones(f, n):
    """white phone flashes in the crowd on both sides, each lives 2 frames"""
    rng = np.random.default_rng(n // 2); y = f.astype(np.float32); k = 1 if n % 2 == 0 else .45
    for _ in range(5):
        x0 = int(rng.choice([rng.integers(6, 95), rng.integers(625, 714)])); y0 = int(rng.integers(325, 420)); s = rng.uniform(5, 11)
        yy, xx = np.mgrid[max(0, y0-70):y0+70, max(0, x0-90):min(W, x0+90)]; d = np.hypot(yy - y0, xx - x0)
        g = np.exp(-(d / s) ** 2) + .35 * np.exp(-(d / (3.2 * s)) ** 2) + .6 * np.exp(-((yy - y0) / 1.5) ** 2 - ((xx - x0) / (4 * s)) ** 2)
        y[yy, xx] += 300 * k * g[..., None] * np.array([1.0, .97, .92])
    return np.clip(y, 0, 255).astype(np.uint8)

def load(p):
    cap = cv2.VideoCapture(p); out = []
    while True:
        ok, f = cap.read()
        if not ok: return out
        out.append(f)
pipe = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "24", "-i", "-",
                         *"-c:v libx264 -crf 14 -preset medium -pix_fmt yuv420p renders/edits/part07_neon.mp4".split()], stdin=subprocess.PIPE)
for k, (name, a, m, beats, zoom, o) in enumerate(SHOTS):
    raw = load(R + name); raw = no_sign(raw) if name.startswith("07C") else street_blur(raw) if name.startswith("07H") else raw; flare, glow, whip, whip_in = (o.get(x, 0) for x in ("flare", "glow", "whip", "whip_in")); c = o.get("centre", (.55, .42)); b = SHOTS[k+1][1] if k + 1 < len(SHOTS) else END
    for n in range(a, b):
        t = n / 24; f = raw[int(np.clip(round(np.interp(t + .001, *zip(*m)) * 24), 0, len(raw) - 1))]
        if o.get("phones"): f = phones(f, n)
        past = [t - x for x in beats if t >= x - .021]; e = np.exp(-7 * max(0, min(past))) if past else 0
        z = (1.02 + .045 * e) * np.interp(t + .001, *zip(*zoom)); cx, cy = W * c[0], H * c[1]; q = 0                    # no constant shake (the user found it disturbing), only "boom"
        if o.get("boom") and t >= o["boom"] - .021: q += 26 * np.exp(-6 * (t - o["boom"] + .021)); z += .04
        M = np.array([[z, 0, cx * (1 - z) + q * np.sin(2.3 * n)], [0, z, cy * (1 - z) + q * np.cos(2.9 * n)]])
        f = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
        g = NEON_ON[n - 1966] if n - 1966 < len(NEON_ON) else 1
        x = max(0, flare - (b - 1 - n)) / flare if flare else 0          # 0..1 over the last frames
        w = max(0, whip - (b - 1 - n)) / whip if whip else 0
        if w:                                                            # the picture flies to the left with motion blur
            f = cv2.warpAffine(f, np.float32([[1, 0, -W * .55 * w * w], [0, 1, 0]]), (W, H), borderMode=cv2.BORDER_REFLECT); f = cv2.blur(f, (int(20 + 200 * w), 1))
        w = (1 - (n - a) / whip_in) if n - a < whip_in else 0
        if w:
            f = cv2.warpAffine(f, np.float32([[1, 0, W * .45 * w * w], [0, 1, 0]]), (W, H), borderMode=cv2.BORDER_REFLECT); f = cv2.blur(f, (int(10 + 190 * w), 1))
        if n - a < glow:
            y = (1 - (n - a) / glow) ** 2; f = np.clip(f * (1 + 1.2 * y) + 130 * y, 0, 255).astype(np.uint8)
        if g != 1 or x:
            y = f.astype(np.float32) * g
            if x: y += cv2.GaussianBlur(np.maximum(y - 150, 0), (0, 0), 45) * 5 * x + 150 * x ** 3 * np.array([1.0, .95, .9])
            f = np.clip(y, 0, 255).astype(np.uint8)
        pipe.stdin.write(f.tobytes())
pipe.stdin.close(); assert pipe.wait() == 0
