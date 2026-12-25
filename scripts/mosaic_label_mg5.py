"""Second stage of the label unwrap: close the loop, refine every frame against the whole label, blend colour.
Usage: python scripts/mosaic_label_mg5.py FRAMES_DIR TRACK_PREFIX OUT.png   (env TILT/FOC as for the tracker)"""
import sys, os, pickle
from multiprocessing import Pool
import numpy as np, cv2
sys.argv = [sys.argv[0], sys.argv[1], sys.argv[2], "none"] + sys.argv[3:]
import unwrap_label_mg5 as U
FR, PRE, OUT = sys.argv[1], sys.argv[2], sys.argv[4]
TAU = 2 * np.pi

def hp_texture(items, A, Y):
    acc = np.zeros(A.shape, np.float32); aw = np.zeros(A.shape, np.float32)
    for i, p in items:
        uv, c = U.project(p, U.F, A, Y); w = np.where(c > U.CMIN, np.clip(c, 0, 1) ** 4, 0).astype(np.float32)
        acc += U.remap(U.load(i)[0], uv) * w; aw += w
    return acc / np.maximum(aw, 1e-3), np.where(aw > .3, aw, 0)

def corr_at(fr, p, T, TW):
    cols = np.where(np.cos(U.A[0] + p[5]) > U.CMIN)[0]
    uv, c = U.project(p, U.F, U.A[:, cols], U.Y[:, cols]); m = (c > U.CMIN) & (TW[:, cols] > 0)
    x, z = U.remap(fr[0], uv)[m], T[:, cols][m]
    return float((x * z).sum() / np.sqrt((x * x).sum() * (z * z).sum() + 1e-9)) if m.sum() > 2000 else -1

def scan(fr, p, T, TW, deg=25, step=.5):
    """Coarse search of the spin before Gauss-Newton: large offsets are outside its reach."""
    best = max(((corr_at(fr, np.r_[p[:5], p[5] + np.radians(o)], T, TW), o) for o in np.arange(-deg, deg + 1e-9, step)))
    q = p.copy(); q[5] += np.radians(best[1]); return q, best

def refine(args):
    i, p, T, TW = args
    return i, U.align(U.load(i), p, T, TW)

if __name__ == "__main__":
    res = {}
    for m in ("back", "fwd"): res.update(pickle.load(open(f"{PRE}.{m}.pkl", "rb"))["res"])
    idx = sorted(res); P = {i: res[i][0].copy() for i in idx}
    spin = np.array([P[i][5] for i in idx]); print("frames", len(idx), "spin range deg", np.degrees([spin.min(), spin.max()]).round(1), flush=True)

    # 1. loop closure: the last frames look at the same part of the label as the first ones, one turn later
    early = [(i, P[i]) for i in idx if P[i][5] > spin.min() + TAU - np.radians(50)]      # same view one turn earlier
    T, TW = hp_texture(early, U.A, U.Y)
    late = [i for i in idx if P[i][5] - spin.min() < np.radians(20)]
    d, cc_loop = [], []
    for i in late:
        q = P[i].copy(); q[5] += TAU; fr = U.load(i); q0 = q.copy(); q, (c0, o) = scan(fr, q, T, TW); r = U.align(fr, q, T, TW); q = q0
        d.append(r[0][5] - q[5]); cc_loop.append(r[1]); print(f"  loop frame {i}: coarse {o:+.1f} deg corr {c0:.2f} ->", f"shift {np.degrees(d[-1]):+.2f} deg corr {r[1]:.2f}", flush=True)
    # the bottle was moved at the end, so the correlation is low; the shift is trusted only if all frames agree
    spread = float(np.degrees(np.std(d)))
    if spread > 2.5 or max(cc_loop) < .08: raise SystemExit(f"loop closure not measured: spread {spread:.1f} deg, corr {np.round(cc_loop, 2)}")
    drift = float(np.median(d)); print(f"loop shifts agree within {spread:.1f} deg (corr only {max(cc_loop):.2f})", flush=True); span = spin.max() - spin.min()
    k = (TAU - drift) / TAU                                   # one measured turn is really TAU - drift
    print(f"loop drift {np.degrees(drift):+.2f} deg -> spin scale {k:.5f}", flush=True)
    i0 = 89
    for i in idx: P[i][5] = P[i0][5] + (P[i][5] - P[i0][5]) * k

    # exactly one turn: the logo side comes only from the first, clean part of the video, the seam lands on the back
    hi = max(P[i][5] for i in idx); idx = [i for i in idx if P[i][5] > hi - TAU + np.radians(4)]
    print("one turn:", len(idx), "frames", flush=True)

    # 2. refine each frame against the label built from all frames (wraps around naturally)
    for rnd in range(2):
        T, TW = hp_texture([(i, P[i]) for i in idx], U.A, U.Y)
        with Pool(16) as pool:
            out = pool.map(refine, [(i, P[i], T, TW) for i in idx], chunksize=4)
        cc = np.array([o[1][1] for o in out]); moved = np.array([abs(o[1][0][5] - P[o[0]][5]) for o in out])
        print("   failed frames:", [o[0] for o in out if o[1][1] <= .6], flush=True)
        for i, (p, c, ov) in out:
            if c > .6: P[i] = p
        print(f"refine round {rnd}: corr min/median {cc.min():.2f}/{np.median(cc):.2f}, spin change median {np.degrees(np.median(moved)):.2f} deg, kept {int((cc > .6).sum())}", flush=True)

    # 3. colour: robust weighted blend, per-frame exposure matched to the mean, highlights rejected
    Wc = 2600; A2, Y2 = U.grid(Wc)
    def samples():
        for i in idx:
            img = cv2.imread(U.files[i]).astype(np.float32)
            uv, c = U.project(P[i], U.F, A2, Y2)
            w = np.where(c > .80, ((c - .80) / .2) ** 2, 0).astype(np.float32)
            yield U.remap(img, uv), w
    num = np.zeros((*A2.shape, 3), np.float32); den = np.zeros(A2.shape, np.float32)
    for s, w in samples(): num += s * w[..., None]; den += w
    mean = num / np.maximum(den, 1e-6)[..., None]
    num[:] = 0; den[:] = 0
    for s, w in samples():
        m = w > 0
        g = np.median((mean[m].sum(-1) + 1) / (s[m].sum(-1) + 1)) if m.sum() > 1000 else 1
        s = s * g; e = np.abs(s - mean).sum(-1)
        ww = w / (1 + (e / 25) ** 2) * (1 - np.clip((s.max(-1) - 235) / 15, 0, 1))
        num += s * ww[..., None]; den += ww
    lab = num / np.maximum(den, 1e-6)[..., None]
    print("coverage: empty columns", int((den.max(0) < 1e-3).sum()), "of", Wc, flush=True)
    cv2.imwrite(OUT, lab.clip(0, 255).astype(np.uint8))
    pickle.dump(dict(P=P, f=U.F, h=U.HH, M=U.M), open(OUT + ".pkl", "wb"))
