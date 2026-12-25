"""Unwrap the real MG5 label from a hand-turned video: fit a perspective cylinder, track it, average all frames.
Usage: python scripts/unwrap_label_mg5.py FRAMES_DIR OUT test|fwd|back"""
import sys, glob, pickle, os
import cv2, numpy as np
cv2.setNumThreads(2)
files = sorted(glob.glob(sys.argv[1] + "/*.png")); OUT = sys.argv[2]
C = np.array([360., 640.]); TAU = 2 * np.pi

def rot(ax, az):
    cx, sx, cz, sz = np.cos(ax), np.sin(ax), np.cos(az), np.sin(az)
    return np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])

def project(p, f, ang, y):
    """p = tx, ty, log tz, ax, az, spin. Cylinder radius 1, axis y (down), front faces the camera (-z)."""
    R = rot(p[3], p[4]); a = ang + p[5]
    X = np.stack([np.sin(a), y, -np.cos(a)], -1) @ R.T
    nrm = np.stack([np.sin(a), 0 * a, -np.cos(a)], -1) @ R.T
    tz = np.exp(p[2]); P = X + np.array([p[0] * tz / f, p[1] * tz / f, tz])
    uv = P[..., :2] / P[..., 2:] * f + C
    cos = -(nrm * P).sum(-1) / np.linalg.norm(P, axis=-1)
    return uv, cos

# the bottle stands on the table, so its tilt to the camera stays (almost) constant; values found by a grid search
TILT, FOC = float(os.environ.get("TILT", .25)), float(os.environ.get("FOC", 1100))
STRIDE = int(os.environ.get("STRIDE", 2))
# --- geometry from frame 90
top = np.array([(80.7, 470), (140, 490), (250, 496.7), (370, 480), (462, 458)])
bot = np.array([(113, 856.7), (190, 892.7), (263, 901.7), (350, 890.7), (461, 838)])
def geo_res(q):
    p, f, h = np.r_[q[:5], 0], np.exp(q[5]), np.exp(q[6]); r = []
    a = np.linspace(-np.pi, np.pi, 1441)
    for pts, y in ((top, -h), (bot, h)):
        uv, c = project(p, f, a, np.full_like(a, y)); uv = uv[c > 0]
        uv = uv[np.argsort(uv[:, 0])]
        r += [(np.interp(x, uv[:, 0], uv[:, 1]) - yy) * .7 for x, yy in pts[1:-1]]
        r += [uv[0, 0] - pts[0, 0], uv[-1, 0] - pts[-1, 0], (uv[0, 1] - pts[0, 1]) * .4, (uv[-1, 1] - pts[-1, 1]) * .4]
    return np.array(r + [(q[5] - np.log(FOC)) * 500, (q[3] - TILT) * 500])
def lm(fun, q, n=200, eps=1e-5):
    lam = 1e-2; r = fun(q)
    for _ in range(n):
        J = np.stack([(fun(q + eps * e) - r) / eps for e in np.eye(len(q))], 1)
        H = J.T @ J; d = np.linalg.solve(H + lam * np.diag(np.diag(H) + 1e-9), -J.T @ r); r2 = fun(q + d)
        if r2 @ r2 < r @ r: q, r, lam = q + d, r2, lam * .4
        else: lam *= 4
        if lam > 1e9: break
    return q, r
best = min((lm(geo_res, np.array([-85., 40., np.log(FOC / 185), TILT, az, np.log(FOC), np.log(1.15)])) for az in (0., .08, -.08)),
           key=lambda t: t[1] @ t[1])
q, r = best; F, HH = np.exp(q[5]), np.exp(q[6])
print("fit rms px", round(float(np.sqrt(np.mean(r**2))), 2), "f", round(F), "half-height", round(HH, 3), "pose", np.round(q[:5], 3), flush=True)

M = 1.02                                           # a little margin above and below the label
def grid(W):
    H = round(W * 2 * HH * M / TAU); a = (np.arange(W) + .5) / W * TAU - np.pi; y = ((np.arange(H) + .5) / H * 2 - 1) * HH * M
    return np.meshgrid(a, y)
def load(i):
    """High-passed frame (filtered once, in image space) and its gradients."""
    g = cv2.cvtColor(cv2.imread(files[i]), cv2.COLOR_BGR2GRAY).astype(np.float32)
    d = cv2.GaussianBlur(g, (0, 0), .8) - cv2.GaussianBlur(g, (0, 0), 9)
    d /= np.sqrt(cv2.GaussianBlur(d * d, (0, 0), 14)) + 5
    return d, cv2.Sobel(d, cv2.CV_32F, 1, 0, scale=1 / 8), cv2.Sobel(d, cv2.CV_32F, 0, 1, scale=1 / 8)
def remap(img, uv):
    return cv2.remap(img, uv[..., 0].astype(np.float32), uv[..., 1].astype(np.float32), cv2.INTER_LINEAR, borderValue=0)

W = 600; A, Y = grid(W); CMIN = .45
STEP = np.array([.1, .1, 1e-4, 1e-4, 1e-4, 1e-4])
PRIOR = np.array([.05, .05, 3e4, 3e4, 3e4, 0])
def align(fr, p, T, TW, n=25):
    """Gauss-Newton of one frame against the running texture. Returns pose, correlation, overlap."""
    d, gx, gy = fr; p0 = p.copy()
    cols = np.where(np.cos(A[0] + p[5]) > CMIN - .2)[0]
    a, y, t, tw = A[:, cols], Y[:, cols], T[:, cols], TW[:, cols]
    for _ in range(n):
        uv, c = project(p, F, a, y); m = (c > CMIN) & (tw > 0)
        R = remap(d, uv) - t; w = np.where(m, c / (1 + (R / .7) ** 2), 0).ravel()
        ix, iy = remap(gx, uv), remap(gy, uv); J = []
        for k in range(6):
            q = p.copy(); q[k] += STEP[k]; duv = (project(q, F, a, y)[0] - uv) / STEP[k]
            J.append((ix * duv[..., 0] + iy * duv[..., 1]).ravel())
        J = np.stack(J, 1); Jw = J * w[:, None]; Hs = J.T @ Jw
        dlt = np.linalg.solve(Hs + np.diag(PRIOR + ANCHOR + 1e-4 * np.diag(Hs) + 1e-9), -Jw.T @ R.ravel() - PRIOR * (p - p0) - ANCHOR * (p - POSE0))
        p = p + np.clip(dlt, -LIM, LIM)
        if np.all(np.abs(dlt) < [.08, .08, 1e-4, 3e-4, 3e-4, 4e-4]): break
    uv, c = project(p, F, a, y); m = (c > CMIN) & (tw > 0); x, z = remap(d, uv)[m], t[m]
    return p, float((x * z).sum() / np.sqrt((x * x).sum() * (z * z).sum() + 1e-9)), float(m.mean())
ANCHOR = np.array([0, 0, 0, 2e5, 2e4, 0]); POSE0 = np.r_[q[:5], 0.]
LIM = np.array([4, 4, .01, .02, .02, .03])
def add(fr, p):
    uv, c = project(p, F, A, Y); w = np.where(c > CMIN, np.clip(c, 0, 1) ** 4, 0)
    return remap(fr[0], uv) * w, w

def track(order, p0):
    """Sequential tracking with fading memory; stops loudly when the label is lost."""
    import time
    t0 = time.time(); out = {order[0]: (p0, 1.)}; fr = load(order[0]); acc, aw = add(fr, p0)
    prev, vel = p0, 0.
    for n, i in enumerate(order[1:], 1):
        fr = load(i); T, TW = acc / np.maximum(aw, 1e-3), np.where(aw > .1, aw, 0); best = None
        for v in (vel, 0., vel * 2 + .02, vel - .03):
            g = prev.copy(); g[5] += v; r = align(fr, g, T, TW)
            if best is None or r[1] > best[1]: best = r
            if best[1] > .8: break
        p, cc, ov = best
        if cc < .45:
            print(f"LOST at frame {i}: corr {cc:.2f} overlap {ov:.2f} spin {np.degrees(p[5]):.0f} -> keeping {len(out)} frames before it", flush=True)
            break
        vel, prev = p[5] - prev[5], p; out[i] = (p, cc)
        x, w = add(fr, p); acc, aw = acc * .95 + x, aw * .95 + w
        if n % 20 == 0: print(f"frame {i} spin {np.degrees(p[5]):.1f} corr {cc:.2f} pose {np.round(p[:5], 2)} {time.time()-t0:.0f}s", flush=True)
    return out

if __name__ == "__main__":
    mode = sys.argv[3]; p0 = np.r_[q[:5], 0.]; i0 = 89
    order = {"test": range(i0, i0 + 81, 4), "fwd": range(i0, int(os.environ.get("STOP", len(files))), STRIDE), "back": range(i0, -1, -STRIDE)}[mode]
    res = track(list(order), p0)
    cc = np.array([v[1] for v in res.values()]); print(mode, "done", len(res), "corr min/mean", cc.min().round(2), cc.mean().round(2))
    pickle.dump(dict(res=res, f=F, h=HH, M=M), open(f"{OUT}.{mode}.pkl", "wb"))
