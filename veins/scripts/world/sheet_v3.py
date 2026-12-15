# python sheet_v3.py <dir> <out.png> [cols] [width] : labelled contact sheet of every png in dir (sorted)
import sys, os, glob
from PIL import Image, ImageDraw, ImageFont
d, out = sys.argv[1], sys.argv[2]
cols = int(sys.argv[3]) if len(sys.argv) > 3 else 6
W = int(sys.argv[4]) if len(sys.argv) > 4 else 300
fs = sorted(glob.glob(os.path.join(d, "*.png")))
ims = [Image.open(f).convert("RGB") for f in fs]
H = int(W * ims[0].height / ims[0].width)
rows = (len(ims) + cols - 1) // cols
S = Image.new("RGB", (cols * (W + 4), rows * (H + 4)), (0, 0, 0))
try: font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 18)
except Exception: font = None
for i, (f, im) in enumerate(zip(fs, ims)):
    x, y = (i % cols) * (W + 4), (i // cols) * (H + 4)
    S.paste(im.resize((W, H)), (x, y))
    dr = ImageDraw.Draw(S); lab = os.path.basename(f)[2:-4]
    dr.rectangle([x, y, x + 9 * len(lab) + 8, y + 22], fill=(0, 0, 0)); dr.text((x + 4, y + 2), lab, fill=(255, 255, 0), font=font)
S.save(out); print(out, S.size)
