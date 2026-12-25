"""Lettering for the MG5 ad: fixes the accent in "berýän", keys out green, animates both phrases, draws the nick.
Usage: python scripts/make_text_ad_mg5.py   (from the project root)"""
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

T = "renders/ad_mg5/tmp/"
FPS, N, W, H = 24, 104, 1080, 620
NAVY = (6, 6, 38)

def fix_accent(im):
    """Dot over y at (402, 566) -> acute accent."""
    k = 8; x0, y0, w, h = 370, 535, 70, 60
    big = im.crop((x0, y0, x0 + w, y0 + h)).resize((w * k, h * k), Image.LANCZOS)
    p = lambda x, y: ((x - x0) * k, (y - y0) * k)
    d = ImageDraw.Draw(big)
    d.ellipse([*p(382, 547), *p(423, 586)], fill=NAVY)
    def drop(grow, dx=0, dy=0):
        m = Image.new("L", big.size, 0); md = ImageDraw.Draw(m)
        for t in np.linspace(0, 1, 200):
            cx, cy = p(394 + 21 * t + dx, 578 - 24 * t + dy)
            r = (3.2 + 5.2 * t + grow) * k
            md.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
        return m
    big.paste((214, 92, 0), mask=drop(0, 1.5, 2))
    g = np.linspace(0, 1, big.size[1])[:, None, None]
    grad = (1 - g) * np.array([255, 232, 20]) + g * np.array([255, 170, 0])
    big.paste(Image.fromarray(np.broadcast_to(grad, (*big.size[::-1], 3)).astype("uint8")), mask=drop(0))
    ImageDraw.Draw(big).line([p(405, 561), p(412, 553)], fill=(255, 252, 205), width=int(2.4 * k))
    im.paste(big.resize((w, h), Image.LANCZOS), (x0, y0))
    return im

def key(im):
    a = np.asarray(im).astype(float)
    m = np.maximum(a[..., 0], a[..., 2])
    al = 1 - np.clip(((a[..., 1] - m) / 255 - .04) / .86, 0, 1)
    rgb = (a - (1 - al)[..., None] * np.array([0, 255, 0])) / np.maximum(al, .05)[..., None]
    rgb[..., 1] = np.minimum(rgb[..., 1], np.maximum(rgb[..., 0], rgb[..., 2]))
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 255), al * 255]).astype("uint8"), "RGBA")

def animate(full, off, width, y0, n_frames, polys, centers, starts, sweep_at, out):
    """Words slam in one after another, then a light sweep crosses the letters.
    polys: cumulative masks in source-image pixels, so the parts add up exactly to the full lettering."""
    art = full.resize((width, round(full.height * width / full.width)), Image.LANCZOS)
    masks, prev = [], 0
    for poly in polys:
        m = Image.new("L", full.size, 0)
        ImageDraw.Draw(m).polygon([(x - off[0], y - off[1]) for x, y in poly], fill=255)
        m = np.maximum(np.asarray(m.resize(art.size, Image.BILINEAR)).astype(float) / 255, prev)
        masks.append(m - prev); prev = m
    masks.append(1 - prev)
    A = np.asarray(art).astype(float)
    parts = []
    for m in masks:
        q = A.copy(); q[..., 3] *= m
        parts.append(Image.fromarray(q.astype("uint8"), "RGBA"))
    X0, Y0 = (W - art.width) // 2, y0
    yy, xx = np.mgrid[0:H, 0:W]
    frames = []
    for n in range(n_frames):
        c = Image.new("RGBA", (W, H))
        for layer, (cx, cy), st in zip(parts, centers, starts):
            k = n - st
            if k < 0: continue
            sc = 1 + .55 * np.exp(-.75 * k) * np.cos(.9 * k)      # slam in, small bounce
            if abs(sc - 1) < .004: sc = 1
            w, h = max(1, round(layer.width * sc)), max(1, round(layer.height * sc))
            c.alpha_composite(layer.resize((w, h), Image.BICUBIC).crop(
                (max(0, round(cx * sc - cx - X0)), max(0, round(cy * sc - cy - Y0)), w, h)),
                (max(0, round(X0 + cx - cx * sc)), max(0, round(Y0 + cy - cy * sc))))
        a = np.asarray(c).astype(float)
        flash = max((.75 * np.exp(-.6 * (n - st)) for st in starts if n >= st), default=0) if n < starts[-1] + 9 else 0
        light = np.full((H, W), float(flash))
        if sweep_at <= n <= sweep_at + 20:
            light += np.exp(-(((xx + .5 * yy) - (n - sweep_at - 2) * 85) / 60.) ** 2) * .8
        a[..., :3] += (255 - a[..., :3]) * np.clip(light, 0, 1)[..., None]
        c = Image.fromarray(a.astype("uint8"), "RGBA")
        sh = Image.new("RGBA", (W, H), (4, 8, 30, 0))
        sh.putalpha(c.getchannel("A").filter(ImageFilter.GaussianBlur(12)).point(lambda v: int(v * .6)))
        sh.alpha_composite(c)
        frames.append(sh.tobytes())
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}",
                    "-r", str(FPS), "-i", "-", "-c:v", "qtrle", T + out], input=b"".join(frames), check=True)

# ad 1: "MG5 / güýçli energiýa / berýän içgileriň biridir"
full = key(fix_accent(Image.open("frames/ad_mg5/text_phrase.png").convert("RGB"))).crop((10, 85, 1662, 890))
full.save("frames/ad_mg5/text_phrase_keyed.png")
animate(full, (10, 85), 1010, 40, N,
        [[(0, 0), (735, 0), (735, 240), (655, 440), (620, 515), (350, 520), (95, 560), (0, 560)],
         [(0, 0), (1672, 0), (1672, 500), (1180, 500), (900, 505), (620, 515), (350, 520), (95, 560), (0, 560)]],
        [(220, 170), (710, 190), (520, 380)], [26, 35, 43], 58, "phrase.mov")

# ad 1: biceps sticker, slams in on beat 3 (2.16 s) and flexes on every beat
arm = key(Image.open("frames/ad_mg5/sticker_arm.png").convert("RGB"))
arm = arm.crop(arm.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox())
arm.save("frames/ad_mg5/sticker_arm_keyed.png")
Q, SIZE, ST = 460, 310, 52
arm = arm.resize((round(arm.width * 620 / arm.height), 620), Image.LANCZOS)
frames = []
for n in range(N):
    c = Image.new("RGBA", (Q, Q)); k = n - ST
    if k >= 0:
        beat = np.exp(-.28 * (n % 17.28))
        sc = SIZE / 620 * (1 + .10 * beat * (k > 8) + .45 * np.exp(-.75 * k) * np.cos(.9 * k))
        l = arm.rotate(5 * beat * (k > 8), Image.BICUBIC, expand=True)
        l = l.resize((round(l.width * sc), round(l.height * sc)), Image.LANCZOS)
        a = np.asarray(l).astype(float)
        a[..., :3] += (255 - a[..., :3]) * .75 * np.exp(-.6 * k)
        l = Image.fromarray(a.astype("uint8"), "RGBA")
        big = Image.new("RGBA", (Q, Q)); big.paste(l, ((Q - l.width) // 2, (Q - l.height) // 2))
        c = Image.new("RGBA", (Q, Q), (4, 8, 30, 0))
        c.putalpha(big.getchannel("A").filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * .6)))
        c.alpha_composite(big)
    frames.append(c.tobytes())
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{Q}x{Q}", "-r", str(FPS),
                "-i", "-", "-c:v", "qtrle", T + "arm.mov"], input=b"".join(frames), check=True)

# ad 3: "Täze / ýylda / MG5 bilen"
full = key(Image.open("frames/ad_mg5/text_final.png").convert("RGB")).crop((60, 15, 1612, 925))
full.save("frames/ad_mg5/text_final_keyed.png")
low = [(1672, 432), (1200, 432), (1000, 455), (950, 455), (800, 425), (700, 418), (560, 428), (400, 440), (290, 455), (230, 470), (0, 480)]
animate(full, (60, 15), 840, 25, 97,
        [[(0, 0), (850, 0), (850, 190), (835, 330), (800, 425)] + low[5:],
         [(0, 0), (1672, 0)] + low],
        [(240, 140), (600, 130), (420, 340)], [9, 17, 26], 46, "final.mov")

# nick: small white letters with a neon glow
f = ImageFont.truetype("C:/Windows/Fonts/seguibl.ttf", 44)
base = Image.new("RGBA", (W, 130))
def txt(fill, stroke, dx=0):
    l = Image.new("RGBA", base.size); ImageDraw.Draw(l).text((W / 2 + dx, 65), "@AylarAlowowa", font=f, fill=fill, anchor="mm", stroke_width=stroke, stroke_fill=fill); return l
for col, dx in (((255, 0, 140, 255), -7), ((0, 190, 255, 255), 7)):
    base.alpha_composite(txt(col, 6, dx).filter(ImageFilter.GaussianBlur(9)))
base.alpha_composite(txt((*NAVY, 255), 5)); base.alpha_composite(txt((255, 255, 255, 255), 0))
base.save(T + "nick.png")
