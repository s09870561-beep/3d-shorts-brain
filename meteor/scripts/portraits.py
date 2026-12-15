# six generic scholar portraits (sepia, soft) for the classroom back wall - seen small and out of focus
import os, random, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
out = r"D:\3d shorts\assets\meteor_portraits"; os.makedirs(out, exist_ok=True)
W, H = 800, 1040
for i in range(6):
    r = random.Random(40 + i); yy, xx = np.mgrid[0:H, 0:W]
    g = np.clip(1 - np.hypot((xx - W * .5) / W, (yy - H * .38) / H) * 1.5, 0, 1)
    bg = np.stack([70 + 95 * g, 60 + 80 * g, 48 + 60 * g], -1).astype('uint8')
    im = Image.fromarray(bg); d = ImageDraw.Draw(im)
    cx = W / 2 + r.randint(-12, 12); cy = H * .38; fw = r.randint(112, 128); fh = r.randint(158, 172)
    hair = r.choice([(150, 142, 128), (58, 46, 36), (92, 74, 56), (182, 174, 160)]); coat = r.choice([(34, 28, 24), (44, 36, 30), (30, 30, 32)])
    skin = (190, 160, 128); shade = (140, 112, 86)
    d.polygon([(cx - 330, H), (cx - 290, 760), (cx - 110, 650), (cx + 110, 650), (cx + 290, 760), (cx + 330, H)], fill=coat)
    d.polygon([(cx - 80, 640), (cx + 80, 640), (cx, 860)], fill=(196, 186, 168))
    d.polygon([(cx - 80, 640), (cx - 130, 690), (cx - 12, 900), (cx, 850)], fill=tuple(c + 14 for c in coat))
    d.polygon([(cx + 80, 640), (cx + 130, 690), (cx + 12, 900), (cx, 850)], fill=tuple(c + 8 for c in coat))
    d.polygon([(cx - 46, 668), (cx + 46, 668), (cx + 30, 712), (cx - 30, 712)], fill=(26, 22, 20))
    d.rectangle([cx - 56, cy + 100, cx + 56, 660], fill=shade)
    vol = 1.0 + r.random() * .35
    d.ellipse([cx - fw * 1.1 * vol, cy - fh * 1.16, cx + fw * 1.1 * vol, cy + fh * .55], fill=hair)
    d.ellipse([cx - fw, cy - fh * .92, cx + fw, cy + fh], fill=skin)
    sh = Image.new('L', (W, H)); ImageDraw.Draw(sh).ellipse([cx + fw * .05, cy - fh * .9, cx + fw * 1.5, cy + fh * 1.05], fill=130)
    m = Image.new('L', (W, H)); ImageDraw.Draw(m).ellipse([cx - fw, cy - fh * .92, cx + fw, cy + fh], fill=255)
    sh = Image.fromarray(np.minimum(np.asarray(sh.filter(ImageFilter.GaussianBlur(34))), np.asarray(m)))
    im.paste(Image.new('RGB', (W, H), shade), (0, 0), sh); d = ImageDraw.Draw(im)
    if r.random() < .6: d.pieslice([cx - fw, cy - fh * 1.02, cx + fw, cy - fh * .1], 180, 360, fill=hair)
    for s in (-1, 1):
        ex = cx + s * 46; d.ellipse([ex - 25, cy - 26, ex + 25, cy + 8], fill=shade); d.ellipse([ex - 10, cy - 16, ex + 10, cy + 4], fill=(40, 30, 24))
        d.line([ex - 30, cy - 38, ex + 30, cy - 42], fill=tuple(int(c * .7) for c in hair), width=11)
        if i in (1, 4): d.ellipse([ex - 32, cy - 36, ex + 32, cy + 22], outline=(50, 42, 34), width=5)
    d.polygon([(cx - 4, cy - 10), (cx + 20, cy + 52), (cx - 14, cy + 54)], fill=shade)
    if i != 3:      # beards / moustaches
        L = (1.0, 1.45, .95, 0, 1.25, 1.1)[i]
        d.ellipse([cx - fw * .86, cy + fh * .40, cx + fw * .86, cy + fh * (.75 + .5 * L)], fill=hair)
        d.ellipse([cx - 34, cy + 82, cx + 34, cy + 100], fill=(110, 70, 56))
        d.ellipse([cx - 66, cy + 60, cx + 66, cy + 88], fill=tuple(int(c * .86) for c in hair))
    else: d.line([cx - 32, cy + 92, cx + 32, cy + 92], fill=(116, 76, 60), width=9)
    im = im.filter(ImageFilter.GaussianBlur(3.2)); a = np.asarray(im).astype(float)
    a += np.random.default_rng(i).normal(0, 7, a.shape[:2])[..., None]
    lum = a.mean(-1, keepdims=True); a = .45 * a + .55 * lum * np.array([1.08, .97, .80])
    Image.fromarray(np.clip(a, 14, 215).astype('uint8')).save(f"{out}/portrait_{i}.png")
s = Image.new('RGB', (6 * 200, 260)); [s.paste(Image.open(f"{out}/portrait_{i}.png").resize((200, 260)), (i * 200, 0)) for i in range(6)]
s.save(r"D:\3d shorts\_temp\portraits.png")
