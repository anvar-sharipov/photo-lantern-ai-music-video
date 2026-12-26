"""New clean version against the previous one and the song. Usage: python scripts/check_clean.py NEW.mp4 OLD.mp4"""
import subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np

def vid(p):
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", p, "-an", "-vf", "scale=45:80,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    return np.frombuffer(r, np.uint8).reshape(-1, 80, 45).astype(float)
def au(p, t): return np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-t", str(t), "-i", p, "-ac", "1", "-ar", "12000", "-f", "f32le", "-"], capture_output=True).stdout, "f4")
with ThreadPoolExecutor(3) as e:
    fa, fb, fx = e.submit(vid, sys.argv[1]), e.submit(vid, sys.argv[2]), e.submit(au, sys.argv[1], 600); a, b, x = fa.result(), fb.result(), fx.result()
x = x[:-6000]; y = au("audio/photo-lantern.mp3", len(x) / 12000); m = min(len(x), len(y))
print(len(a), "frames; old part max diff", np.abs(a[:len(b)] - b).mean((1, 2)).max().round(2), "; song corr", np.corrcoef(x[:m], y[:m])[0, 1].round(4))
