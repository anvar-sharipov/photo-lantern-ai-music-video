"""Author's credit for the MG5 ad: a small line for the clip shots and a 2 s end card.
Usage: python scripts/make_credit_mg5.py  -> renders/ad_mg5/tmp_long/credit.png, endcard.mp4 (run after make_transformer_mg5.py)"""
import subprocess
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, N, L = 1080, 1920, 48, "renders/ad_mg5/tmp_long/"
NICK = "@deja.vu2697"
font = lambda s, f="seguibl": ImageFont.truetype(f"C:/Windows/Fonts/{f}.ttf", s)

def shadowed(layer, r=8, k=.8):
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0)); sh.putalpha(layer.getchannel("A").filter(ImageFilter.GaussianBlur(r)).point(lambda v: min(255, int(v * k * 1.6))))
    sh.alpha_composite(layer); return sh

# small line, top left: the bottom and the right side are covered by the TikTok interface
c = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(c)
d.text((56, 190), "AI wideo", font=font(30, "segoeuib"), fill=(255, 255, 255, 215), anchor="lm")
d.text((56, 232), NICK, font=font(38), fill=(255, 255, 255, 235), anchor="lm")
shadowed(c, 5).save(L + "credit.png")

def line(text, f, y, fill, glow=False):
    l = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(l)
    if glow:                                 # cyan / pink edges
        d.text((W/2 - 5, y - 3), text, font=f, fill=(37, 244, 238, 255), anchor="mm"); d.text((W/2 + 5, y + 3), text, font=f, fill=(254, 44, 85, 255), anchor="mm")
    d.text((W/2, y), text, font=f, fill=fill, anchor="mm"); return shadowed(l, 14)
pill = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(pill)
d.rounded_rectangle((W/2 - 120, 988, W/2 + 120, 1060), 36, fill=(255, 255, 255, 245)); d.text((W/2, 1022), "TikTok", font=font(42), fill=(15, 15, 20, 255), anchor="mm")
items = [(line("AI WIDEO WE MONTAŽ", font(54), 750, (255, 255, 255, 255)), 750, 3), (line(NICK, font(118), 880, (255, 255, 255, 255), True), 880, 7),
         (shadowed(pill), 1024, 12), (line("Reklama sargyt etmek üçin ýazyň", font(46, "segoeuib"), 1150, (255, 226, 140, 255)), 1150, 16)]

cap = cv2.VideoCapture(L + "transformer.mp4"); last = None
while True:
    ok, f = cap.read()
    if not ok: break
    last = f
soft = cv2.GaussianBlur(last, (0, 0), 28).astype("f4") * .42
pipe = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "24", "-i", "-",
                         *"-c:v libx264 -crf 15 -preset medium -pix_fmt yuv420p".split(), L + "endcard.mp4"], stdin=subprocess.PIPE)
for n in range(N):
    k = min(1, (n + 1) / 7); z = 1.03 + .0012 * n
    f = cv2.warpAffine(last.astype("f4") * (1 - k) + soft * k, np.array([[z, 0, W/2 * (1-z)], [0, z, H/2 * (1-z)]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    im = Image.fromarray(cv2.cvtColor(np.clip(f, 0, 255).astype("uint8"), cv2.COLOR_BGR2RGB)).convert("RGBA")
    for l, cy, at in items:
        t = n - at
        if t < 0: continue
        s = 1 + .35 * np.exp(-.55 * t) * np.cos(.8 * t); a = min(1, (t + 1) / 3)
        q = l.transform((W, H), Image.AFFINE, (1/s, 0, W/2 * (1 - 1/s), 0, 1/s, cy * (1 - 1/s)), Image.BICUBIC)
        q.putalpha(q.getchannel("A").point(lambda v: int(v * a))); im.alpha_composite(q)
    pipe.stdin.write(im.convert("RGB").tobytes())
pipe.stdin.close(); assert pipe.wait() == 0
