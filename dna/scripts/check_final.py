"""Scan final PNGs: mean luma, crushed %, and single-frame spikes vs neighbours; contact sheets every 4th frame."""
import numpy as np, os, json
from PIL import Image, ImageDraw
src = r"D:\3d shorts\dna\render_full"; out = r"D:\3d shorts\dna\previews\final_check"; N = 1129
sm = {}
for f in range(1, N + 1):
    a = np.asarray(Image.open(f"{src}/f{f:04d}.png").convert("RGB").resize((108, 192)), dtype=np.float32) / 255
    sm[f] = a
st = {}
for f in range(1, N + 1):
    y = sm[f] @ np.array([.2126, .7152, .0722])
    st[f] = dict(luma=float(y.mean()), crushed=float((y < .03).mean()))
spikes = []
for f in range(2, N):
    dp = np.abs(sm[f] - sm[f - 1]).mean(); dn = np.abs(sm[f] - sm[f + 1]).mean(); dpn = np.abs(sm[f - 1] - sm[f + 1]).mean()
    if min(dp, dn) > 0.06 and dpn < 0.5 * min(dp, dn): spikes.append((f, round(float(dp), 3), round(float(dn), 3), round(float(dpn), 3)))
json.dump(st, open(f"{out}/stats.json", "w"))
L = np.array([st[f]["luma"] for f in st]); C = np.array([st[f]["crushed"] for f in st])
print("luma mean %.3f  crushed mean %.3f  frames >20%% crushed: %d" % (L.mean(), C.mean(), (C > .2).sum()))
print("spikes", spikes)
fs = list(range(1, N + 1, 4))
for k in range(0, len(fs), 48):
    ch = fs[k:k + 48]; sh = Image.new("RGB", (12 * 108, 4 * 192))
    for i, f in enumerate(ch):
        im = Image.fromarray((sm[f] * 255).astype(np.uint8)); ImageDraw.Draw(im).text((3, 178), str(f), fill=(255, 255, 0))
        sh.paste(im, (i % 12 * 108, i // 12 * 192))
    sh.save(f"{out}/sheet_{ch[0]:04d}.jpg", quality=88)
print("sheets", len(range(0, len(fs), 48)))
