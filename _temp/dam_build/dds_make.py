"""Encode an image to a GPU-compressed DDS (BC1 or BC3) with a full mip chain.
python dds_make.py <in> <out.dds> <BC1|BC3> [alpha_src]   (alpha_src: grayscale image packed into A, BC3 only)
Library: make(in_path, out_path, fmt, alpha_path=None, gamma_mips=True)"""
import io, struct, sys
import numpy as np
from PIL import Image

FOURCC = {"BC1": b"DXT1", "BC3": b"DXT5"}
PIL_FMT = {"BC1": "DXT1", "BC3": "DXT5"}
BPB = {"BC1": 8, "BC3": 16}


def _encode_level(im, fmt):
    w, h = im.size
    if w % 4 or h % 4:          # pad tiny mips to a 4x4 block
        pw, ph = max(4, (w + 3) // 4 * 4), max(4, (h + 3) // 4 * 4)
        c = Image.new(im.mode, (pw, ph)); c.paste(im, (0, 0)); im = c
    b = io.BytesIO(); im.save(b, "DDS", pixel_format=PIL_FMT[fmt])
    d = b.getvalue()
    hdr = 128 + (20 if d[84:88] == b"DX10" else 0)
    nb = max(1, (w + 3) // 4) * max(1, (h + 3) // 4) * BPB[fmt]
    return d[hdr:hdr + nb]


def _down(a, linear):
    """2x box downsample of float array (H,W,C); colour channels averaged in linear light when linear=True."""
    h, w = a.shape[:2]
    if h == 1 and w == 1: return a
    if h > 1 and w > 1: a = a[: h // 2 * 2, : w // 2 * 2]
    sh, sw = (2 if h > 1 else 1), (2 if w > 1 else 1)
    a = a.reshape(a.shape[0] // sh, sh, a.shape[1] // sw, sw, a.shape[2]).mean(axis=(1, 3))
    return a


def make(src, out, fmt="BC1", alpha=None, srgb=True, normal=False):
    im = Image.open(src).convert("RGB")
    a = np.asarray(im, dtype=np.float32) / 255.0
    if fmt == "BC3":
        if alpha is not None:
            al = np.asarray(Image.open(alpha).convert("L").resize(im.size, Image.LANCZOS), dtype=np.float32) / 255.0
        else:
            al = np.ones(a.shape[:2], np.float32)
        a = np.dstack([a, al])
    w, h = im.size
    levels = []
    cur = a
    while True:
        if srgb and not normal:
            lin = np.where(cur[..., :3] <= 0.04045, cur[..., :3] / 12.92, ((cur[..., :3] + 0.055) / 1.055) ** 2.4)
            disp = np.where(lin <= 0.0031308, lin * 12.92, 1.055 * np.power(np.maximum(lin, 0), 1 / 2.4) - 0.055)
            out8 = np.dstack([disp, cur[..., 3:]]) if cur.shape[2] == 4 else disp
        else:
            out8 = cur
        if normal:  # renormalise tangent-space normals per mip
            n = out8[..., :3] * 2 - 1
            n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-6)
            out8 = np.dstack([n * 0.5 + 0.5, out8[..., 3:]]) if out8.shape[2] == 4 else n * 0.5 + 0.5
        arr = np.clip(out8 * 255 + 0.5, 0, 255).astype(np.uint8)
        levels.append(_encode_level(Image.fromarray(arr, "RGBA" if arr.shape[2] == 4 else "RGB"), fmt))
        if cur.shape[0] == 1 and cur.shape[1] == 1: break
        if srgb and not normal:   # average in linear light
            lin = np.where(cur[..., :3] <= 0.04045, cur[..., :3] / 12.92, ((cur[..., :3] + 0.055) / 1.055) ** 2.4)
            lin = _down(np.dstack([lin, cur[..., 3:]]) if cur.shape[2] == 4 else lin, True)
            rgb = np.where(lin[..., :3] <= 0.0031308, lin[..., :3] * 12.92, 1.055 * np.power(np.maximum(lin[..., :3], 0), 1 / 2.4) - 0.055)
            cur = np.dstack([rgb, lin[..., 3:]]) if lin.shape[2] == 4 else rgb
        else:
            cur = _down(cur, False)
    # DDS header with mipmaps
    DDSD = 0x1 | 0x2 | 0x4 | 0x1000 | 0x20000 | 0x80000
    lin_size = len(levels[0])
    pf = struct.pack("<II4sIIIII", 32, 0x4, FOURCC[fmt], 0, 0, 0, 0, 0)
    caps = 0x1000 | 0x8 | 0x400000
    hdr = struct.pack("<4sIIIIIII", b"DDS ", 124, DDSD, h, w, lin_size, 0, len(levels)) + b"\0" * 44 + pf + struct.pack("<IIIII", caps, 0, 0, 0, 0)
    with open(out, "wb") as f:
        f.write(hdr)
        for l in levels: f.write(l)
    return len(levels)


if __name__ == "__main__":
    a = sys.argv[1:]
    n = make(a[0], a[1], a[2], a[3] if len(a) > 3 else None, normal="nor" in a[0])
    print("mips", n)
