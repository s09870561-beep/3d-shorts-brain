# Contact sheet of PNGs: python sheet.py out.png a.png b.png ... (labels = file stems)
import sys, os
from PIL import Image, ImageDraw
out, files = sys.argv[1], sys.argv[2:]
ims = [Image.open(f).convert("RGB") for f in files]
h = 640; ims = [i.resize((int(i.width * h / i.height), h)) for i in ims]
W = sum(i.width for i in ims) + 6 * (len(ims) - 1)
sh = Image.new("RGB", (W, h + 26), "white"); x = 0
for f, i in zip(files, ims):
    sh.paste(i, (x, 26)); ImageDraw.Draw(sh).text((x + 6, 6), os.path.splitext(os.path.basename(f))[0], fill="black"); x += i.width + 6
sh.save(out); print(out, sh.size)
