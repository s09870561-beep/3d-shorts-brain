import sys, os
from PIL import Image
import numpy as np
for p in sys.argv[1:]:
    im = np.asarray(Image.open(p).convert("RGB")).astype(float); H, W, _ = im.shape
    Y = 0.2126 * im[..., 0] + 0.7152 * im[..., 1] + 0.0722 * im[..., 2]
    R = lambda a, b: Y[int(a * H):int(b * H)].mean()
    s = im[:int(.25 * H)]
    print("%-30s mean %.1f | sky %.1f (B/R %.2f) | hills+village %.1f | foreground %.1f | crushed<16 %.2f%%" % (
        os.path.basename(p), Y.mean(), R(0, .25), s[..., 2].mean() / s[..., 0].mean(), R(.25, .55), R(.55, 1), 100 * (Y < 16).mean()))
