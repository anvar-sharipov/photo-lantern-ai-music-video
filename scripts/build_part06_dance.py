"""Scene 06, dance 1 in the garage, from song frame 1589 (66.21 s), 720x1280 @ 24, silent.
Every shot: raw file, first song frame, time map (song second : take second), beats with a zoom punch.
Usage: python scripts/build_part06_dance.py  -> renders/edits/part06_dance.mp4"""
import subprocess
import cv2
import numpy as np

W, H, R = 720, 1280, "renders/raw/06_garage/"
OFF = 81.68                                  # the finger snap: a new part of the song starts, all lights go out
END = 1966                                   # song frame after the last shot
SHOTS = [
    # flash 1, flash 2, full light and the stamp are on the hits of the song: 66.69, 67.16, 67.65, 68.13
    ("06A_take1.mp4", 1589, [(66.21, .10), (66.69, 11.5/24), (66.92, 16/24), (67.16, 23.5/24), (67.40, 30/24), (67.65, 43.5/24), (68.13, 63/24), (69.10, 86/24)], (67.65, 68.13, 68.62)),
    # punch, back to the centre, stamp, arms up, arms down, second punch
    ("06B_take1.mp4", 1658, [(69.10, 3/24), (69.58, 15/24), (70.06, 29/24), (70.55, 49.2/24), (71.03, 58/24), (71.52, 69/24), (72.00, 86/24), (72.49, 95/24)], (69.58, 70.06, 70.55, 71.03, 71.52, 72.00)),
    # sprint, knees on the floor, arms in, arms wide open; 5th item = extra zoom: he runs into the lens, the slide keeps coming closer
    ("06C_take1.mp4", 1740, [(72.49, 1/24), (73.44, 35.4/24), (73.46, 36.2/24), (74.18, 62/24), (74.66, 71/24), (75.40, 90/24)], (72.97, 73.45, 73.93, 74.18, 74.66),
     [(72.49, 1.0), (73.44, 1.28), (73.46, 1.0), (74.60, 1.10), (74.66, 1.0), (75.40, 1.09)]),
    # arms snap open, hair whip and turn, arms crossed, burst to the sides
    ("06D_take1.mp4", 1809, [(75.39, 7/24), (75.87, 17/24), (76.36, 35/24), (76.83, 43/24), (77.32, 66/24), (77.80, 75/24), (78.29, 88/24)], (75.87, 76.36, 76.83, 77.32, 77.80)),
    # walk to the camera, hand up, snap (raw 88)
    ("06E_take1.mp4", 1879, [(78.29, 1/24), (OFF, 88/24), (81.95, 95/24)], (78.77, 79.26, 79.74, 80.23, 80.71)),
]

def load(p):
    cap = cv2.VideoCapture(p); out = []
    while True:
        ok, f = cap.read()
        if not ok: return out
        out.append(f)
pipe = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "24", "-i", "-",
                         *"-c:v libx264 -crf 14 -preset medium -pix_fmt yuv420p renders/edits/part06_dance.mp4".split()], stdin=subprocess.PIPE)
for k, (name, a, m, beats, *extra) in enumerate(SHOTS):
    raw = load(R + name); b = SHOTS[k+1][1] if k + 1 < len(SHOTS) else END
    for n in range(a, b):
        t = n / 24; f = raw[int(np.clip(round(np.interp(t + .001, *zip(*m)) * 24), 0, len(raw) - 1))]
        past = [t - x for x in beats if t >= x - .021]; e = np.exp(-7 * max(0, min(past))) if past else 0
        z = 1.012 + .0014 * (n - a) + .045 * e; z *= np.interp(t + .001, *zip(*extra[0])) if extra else 1; cx, cy = W * .5, H * .42
        M = np.array([[z, 0, cx * (1 - z) + 5 * e * np.sin(2.3 * n)], [0, z, cy * (1 - z) + 6 * e * np.cos(2.9 * n)]])
        if t >= OFF - .021: f = np.clip(f * (.13 * np.clip(1 - (t - OFF) / .22, 0, 1)) * np.array([1.35, 1, .8]), 0, 255).astype("uint8")
        pipe.stdin.write(cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT).tobytes())
pipe.stdin.close(); assert pipe.wait() == 0
