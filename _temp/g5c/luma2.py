import sys, os
from PIL import Image
import numpy as np
for p in sys.argv[1:]:
    im = np.asarray(Image.open(p).convert("RGB")).astype(float); H, W, _ = im.shape
    Y = 0.2126 * im[..., 0] + 0.7152 * im[..., 1] + 0.0722 * im[..., 2]
    R = lambda y0, y1, x0=0, x1=1: Y[int(y0 * H):int(y1 * H), int(x0 * W):int(x1 * W)].mean()
    vil = im[int(.42 * H):int(.56 * H), int(.35 * W):int(.85 * W)]
    print("%-24s mean %.1f | sky %.1f | hills+village %.1f | fg %.1f | AMBIENT left-hills %.1f fg-grass %.1f | village warmth R/B %.2f | crushed %.2f%%" % (
        os.path.basename(p), Y.mean(), R(0, .25), R(.25, .55), R(.55, 1), R(.25, .5, 0, .3), R(.66, .8, .72, 1), vil[..., 0].mean() / vil[..., 2].mean(), 100 * (Y < 16).mean()))
