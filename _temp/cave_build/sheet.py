import sys, glob, os
from PIL import Image, ImageDraw
d0 = sys.argv[1]; per = int(sys.argv[2]) if len(sys.argv) > 2 else 7
fs = sorted(glob.glob(d0 + "/d_*.png")); ims = [Image.open(f).convert("RGB") for f in fs]; w, h = ims[0].size
for row in range(0, len(ims), per):
    ch = ims[row:row + per]; sheet = Image.new("RGB", (w * len(ch), h), "black")
    for i, im in enumerate(ch):
        sheet.paste(im, (i * w, 0)); d = ImageDraw.Draw(sheet); d.text((i * w + 5, 5), os.path.basename(fs[row + i]), fill="yellow")
        for fx in (0.12, 0.74): d.line([(i * w + fx * w, 0), (i * w + fx * w, h)], fill=(255, 0, 0))
        for fy in (0.18, 0.74): d.line([(i * w, fy * h), (i * w + w, fy * h)], fill=(255, 0, 0))
    sheet.save(f"{d0}/sheet{row // per}.png")
print("sheets ok")
