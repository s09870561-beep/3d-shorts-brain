import sys, os, glob
from PIL import Image, ImageDraw
d, out, cols = sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 8
fs = sorted(glob.glob(os.path.join(d, "p_*.png"))); ims = [Image.open(f).convert("RGB") for f in fs]
w, h = ims[0].size; tw = 160; th = int(h * tw / w); rows = (len(ims) + cols - 1) // cols
S = Image.new("RGB", (cols * tw, rows * th), (20, 20, 20)); dr = ImageDraw.Draw(S)
for i, (f, im) in enumerate(zip(fs, ims)):
    x, y = (i % cols) * tw, (i // cols) * th; S.paste(im.resize((tw, th)), (x, y))
    dr.rectangle((x, y + int(th * 0.52), x + tw, y + int(th * 0.58)), outline=(255, 255, 0))
    dr.text((x + 3, y + 3), os.path.basename(f)[2:6], fill=(255, 255, 0))
S.save(out); print(out, S.size)
