"""USGS Pluto global mosaic (8-bit grey, 300 m/px, equirectangular) -> 8k colour albedo + bump for Blender.
Colour by brightness (Pluto's colour tracks its albedo: dark red-brown Cthulhu, peach-tan plains, cream Sputnik Planitia).
usage: python -I t1_pluto_tex.py <in.tif> <out_dir>"""
import sys, os
import numpy as np
from PIL import Image, ImageFilter
Image.MAX_IMAGE_PIXELS = None
src, out = sys.argv[1], sys.argv[2]
im = Image.open(src)
print("source", im.size, im.mode)
im = im.convert("L").resize((8192, 4096), Image.LANCZOS)
g = np.asarray(im).astype(np.float32) / 255.0
nodata = g < 0.012
# fill unimaged areas with a heavy blur of the valid data (so the ramp gives plausible mid-dark terrain)
valid = np.where(nodata, np.nan, g)
fill = np.nanmean(valid)
gf = np.where(nodata, fill, g)
blur = np.asarray(Image.fromarray((gf * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(40))).astype(np.float32) / 255
g2 = np.where(nodata, blur * 0.9, g)
# normalise contrast to 1-99 percentiles of valid data
lo, hi = np.percentile(g[~nodata], [1, 99])
t = np.clip((g2 - lo) / (hi - lo), 0, 1)
stops = np.array([0.0, 0.22, 0.48, 0.74, 1.0])
cols = np.array([[0.20, 0.09, 0.05], [0.45, 0.25, 0.15], [0.70, 0.52, 0.40], [0.84, 0.74, 0.63], [0.92, 0.89, 0.84]])  # linear-ish albedo, kept <= 0.92 before the 0.80 material clamp
rgb = np.stack([np.interp(t, stops, cols[:, k]) for k in range(3)], -1)
srgb = np.where(rgb <= 0.0031308, rgb * 12.92, 1.055 * np.power(rgb, 1 / 2.4) - 0.055)
os.makedirs(out, exist_ok=True)
Image.fromarray((np.clip(srgb, 0, 1) * 255).astype(np.uint8)).save(os.path.join(out, "pluto_albedo_8k.jpg"), quality=92)
Image.fromarray((np.clip(g2, 0, 1) * 255).astype(np.uint8)).save(os.path.join(out, "pluto_bump_8k.png"))
print("nodata %.1f%%" % (100 * nodata.mean()), "valid lo/hi", lo, hi, "->", out)
