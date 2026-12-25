"""Prepare the unwrapped label for rendering: logo to the centre, trim the margin, clean colour.
Usage: python scripts/grade_label_mg5.py RAW.png OUT.png [LOGO_COLUMN]"""
import sys, cv2, numpy as np
im = cv2.imread(sys.argv[1]).astype(np.float32) / 255; H, W = im.shape[:2]
# logo centre column in the raw unwrap, measured by eye (automatic detection picked the white nutrition table)
c = int(sys.argv[3]) if len(sys.argv) > 3 else 1389
im = np.roll(im, W // 2 - c, axis=1); print("logo column", c, "->", W // 2)
m = round(H * (1 - 1 / 1.02) / 2) + 2; im = im[m:H - m]                        # margin above and below the label
lo = np.percentile(im, .5, axis=(0, 1)); hi = np.percentile(im, 99.6, axis=(0, 1))
im = np.clip((im - lo) / (hi - lo), 0, 1) ** .92
gray = im.mean(-1, keepdims=True); im = np.clip(gray + (im - gray) * 1.3, 0, 1)   # a little more colour
b = cv2.GaussianBlur(im, (0, 0), 1.4); im = np.clip(im + (im - b) * .35, 0, 1)     # crisper letters
cv2.imwrite(sys.argv[2], (im * 255 + .5).astype(np.uint8))
