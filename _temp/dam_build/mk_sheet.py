"""contact sheet: python mk_sheet.py <dir> <cols> <out>  (tiles f*.png, magenta safe box x15-85% y15-75%, frame label)"""
import sys, glob, os
from PIL import Image, ImageDraw, ImageFont
d, cols, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
fs = sorted(glob.glob(os.path.join(d, "f*.png"))); im0 = Image.open(fs[0]); w, h = im0.size
rows = (len(fs) + cols - 1) // cols; S = Image.new("RGB", (cols * (w + 2), rows * (h + 2)), (20, 20, 20))
fnt = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", max(12, w // 12))
for i, f in enumerate(fs):
    im = Image.open(f).convert("RGB"); g = ImageDraw.Draw(im)
    g.rectangle([w * 0.15, h * 0.15, w * 0.85, h * 0.75], outline=(255, 0, 200), width=1)
    g.text((3, 2), os.path.basename(f)[1:-4], fill=(255, 230, 0), font=fnt, stroke_width=2, stroke_fill=(0, 0, 0))
    S.paste(im, ((i % cols) * (w + 2), (i // cols) * (h + 2)))
S.save(out); print("sheet", out, S.size)
