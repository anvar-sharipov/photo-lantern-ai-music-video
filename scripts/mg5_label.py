"""Shared helpers for the MG5 spots: load a take, put the sharp label of the approved still over the garbled one."""
import cv2
import numpy as np

W, H = 1080, 1920

def load(path):
    cap, out = cv2.VideoCapture(path), []
    while (r := cap.read())[0]: out.append(cv2.resize(r[1], (W, H), interpolation=cv2.INTER_LANCZOS4))
    return out

def load_still(path):
    return cv2.resize(cv2.imdecode(np.fromfile(path, np.uint8), 1), (W, H), interpolation=cv2.INTER_LANCZOS4)

class Label:
    """box = label x0, y0, x1, y1 in the 1080x1920 still. The bottle must stand still in the frames given to fit()."""
    def __init__(self, still, box):
        self.still, self.box = still, box
        m = np.zeros((H, W), "f4"); cv2.rectangle(m, box[:2], box[2:], 1, -1)
        self.mask, self.M = cv2.GaussianBlur(m, (0, 0), 4), np.eye(2, 3)

    def fit(self, frames):
        g = lambda i: cv2.GaussianBlur(cv2.cvtColor(i, cv2.COLOR_BGR2GRAY), (0, 0), 1.5).astype("f4")
        x0, y0, x1, y1 = self.box; p = 30; res = []
        for f in frames:
            m = np.array([[1, 0, p], [0, 1, p]], "f4")
            c, m = cv2.findTransformECC(g(self.still)[y0:y1, x0:x1], g(f)[y0-p:y1+p, x0-p:x1+p], m, cv2.MOTION_AFFINE, (3, 80, 1e-6))
            A = np.array([[1, 0, x0-p], [0, 1, y0-p], [0, 0, 1.]]) @ np.vstack([m, [0, 0, 1]]) @ np.array([[1, 0, -x0], [0, 1, -y0], [0, 0, 1.]])
            res.append(A[:2]); print("label fit", round(c, 3), "centre shift", (A[:2] @ [(x0+x1)/2, (y0+y1)/2, 1] - [(x0+x1)/2, (y0+y1)/2]).round(1))
        self._set(np.median(res, 0))

    def track(self, frames, order):
        """Moving bottle: follow the label from frame to frame. Returns {frame: matrix}, stops where the match is lost."""
        g = lambda i: cv2.GaussianBlur(cv2.cvtColor(i, cv2.COLOR_BGR2GRAY), (0, 0), 1.5).astype("f4")
        x0, y0, x1, y1 = self.box; T = g(self.still)[y0:y1, x0:x1]; m = np.array([[1, 0, x0], [0, 1, y0]], "f4"); out = {}
        for i in order:
            try: c, m = cv2.findTransformECC(T, g(frames[i]), m, cv2.MOTION_AFFINE, (3, 60, 1e-5), None, 5)
            except cv2.error: print("label lost at", i); break
            if c < .8: print("label lost at", i, round(c, 2)); break
            out[i] = (np.vstack([m, [0, 0, 1]]) @ np.array([[1, 0, -x0], [0, 1, -y0], [0, 0, 1.]]))[:2]
        return out

    def _set(self, M):
        self.M = M
        self.s = cv2.warpAffine(self.still, self.M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype("f4")
        self.a = cv2.warpAffine(self.mask, self.M, (W, H)); self.lo_s = cv2.GaussianBlur(self.s, (0, 0), 7)

    def apply(self, f, amount=1., M=None, limit=62, soft=24):
        """Fine detail comes from the still, light from the frame; whatever passes in front of the label stays in front."""
        if M is not None: self._set(M)
        f = f.astype("f4"); lo = cv2.GaussianBlur(f, (0, 0), 7)
        d = cv2.dilate(np.abs(lo - self.lo_s).max(2), np.ones((9, 9)))
        a = (self.a * np.clip((limit - d) / soft, 0, 1) * amount)[..., None]
        return f * (1 - a) + np.clip(self.s + .6 * (lo - self.lo_s), 0, 255) * a
