"""End of the sunset, two singing shots 05F + 05G, song frames 1498-1589 (62.42-66.21 s), 720x1280 @ 24, silent.
The takes sing the real words, so every syllable is moved to its place in the song (piecewise time map take -> song).
Usage: python scripts/build_part05_sing.py  -> renders/edits/part05_sing.mp4"""
import subprocess
import cv2
import numpy as np

W, H, A, CUT, B = 720, 1280, 1498, 1537, 1589
# song second : take second        Ya        maz end    en         dik end    gay        gy         ly         end
F = [(62.42, .29), (62.50, .37), (62.87, 1.05), (63.02, 1.45), (63.30, 1.90), (63.50, 2.08), (63.80, 2.40), (63.92, 2.55), (64.10, 2.72)]
#            fist goes up   Sag           lyk           dyr           dun           ya            nin           bay           ly            gy
G = [(64.04, 1.02), (64.20, 1.28), (64.42, 1.50), (64.72, 1.85), (64.90, 2.16), (65.08, 2.42), (65.28, 2.75), (65.45, 3.03), (65.72, 3.45), (65.87, 3.62), (66.21, 3.95)]

def load(p):
    cap = cv2.VideoCapture(p); out = []
    while True:
        ok, f = cap.read()
        if not ok: return out
        out.append(f)
takes = {k: load(f"renders/raw/05_sunset/05{k}_take1.mp4") for k in "FG"}
pipe = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "24", "-i", "-",
                         *"-c:v libx264 -crf 14 -preset medium -pix_fmt yuv420p renders/edits/part05_sing.mp4".split()], stdin=subprocess.PIPE)
for n in range(A, B):
    k, m = ("F", F) if n < CUT else ("G", G)
    i = int(np.clip(round(np.interp(n / 24, *zip(*m)) * 24), 0, 95)); f = takes[k][i]
    if k == "F": z, cx, cy, e = 1.0 + .0018 * (n - A), .5, .4, 0
    else:                                    # punch on "Sag", then closer to the face on "bay"
        e = np.exp(-.3 * (n - 1541)) if n >= 1541 else 0; z = 1.015 + .0012 * (n - CUT) + .05 * e; cx, cy = .5, .35
        if n >= 1570: e = np.exp(-.3 * (n - 1570)); z = 1.28 + .002 * (n - 1570) + .04 * e; cx, cy = .45, .02
    x, y = cx * W, cy * H
    M = np.array([[z, 0, x * (1 - z) + 4 * e * np.sin(2.3 * n)], [0, z, y * (1 - z) + 5 * e * np.cos(2.9 * n)]])
    f = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
    if z > 1.2: f = cv2.addWeighted(f, 1.35, cv2.GaussianBlur(f, (0, 0), 1.4), -.35, 0)
    pipe.stdin.write(f.tobytes())
pipe.stdin.close(); assert pipe.wait() == 0
