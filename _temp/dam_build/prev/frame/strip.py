import sys, glob
from PIL import Image, ImageDraw
pat, out = sys.argv[1], sys.argv[2]
fs = sorted(glob.glob(pat)); ims = [Image.open(f).convert("RGB") for f in fs]
W = sum(i.width for i in ims) + 8 * (len(ims) - 1); c = Image.new("RGB", (W, ims[0].height), (20, 20, 20)); x = 0
d = ImageDraw.Draw(c)
for k, i in enumerate(ims): c.paste(i, (x, 0)); d.text((x + 6, 6), str(k), fill=(255, 255, 0)); x += i.width + 8
c.save(out)
