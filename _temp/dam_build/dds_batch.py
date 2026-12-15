"""Batch-encode textures to GPU-compressed DDS (BC1 / BC3 when alpha is used), full mip chains.
python dds_batch.py tex            -> every assets/polyhaven/dam/tex/*/*.jpg  -> sibling .dds
python dds_batch.py manifest <json> -> entries {src, dst, srgb, normal}"""
import json, os, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dds_make as DM

TEX = "D:/3d shorts/assets/polyhaven/dam/tex"


def job(e):
    src, dst, srgb, normal = e["src"], e["dst"], e["srgb"], e["normal"]
    if os.path.exists(dst) and os.path.getmtime(dst) > os.path.getmtime(src): return dst, "skip"
    im = Image.open(src)
    fmt = "BC1"
    alpha = None
    if im.mode in ("RGBA", "LA", "PA") or (im.mode == "P" and "transparency" in im.info):
        a = np.asarray(im.convert("RGBA"))[..., 3]
        if a.min() < 250:
            fmt = "BC3"; tmp = dst + ".alpha.png"; Image.fromarray(a).save(tmp); alpha = tmp
    w, h = im.size
    if (w & (w - 1)) or (h & (h - 1)): return dst, f"NPOT {w}x{h} kept"
    DM.make(src, dst, fmt, alpha, srgb=srgb, normal=normal)
    if alpha: os.remove(alpha)
    return dst, fmt


def main():
    if sys.argv[1] == "tex":
        E = []
        for tid in sorted(os.listdir(TEX)):
            for f in sorted(os.listdir(os.path.join(TEX, tid))):
                if f.endswith(".jpg") or f.endswith(".png"):
                    p = os.path.join(TEX, tid, f)
                    E.append(dict(src=p, dst=os.path.splitext(p)[0] + ".dds", srgb="_diff_" in f,
                                  normal="_nor_" in f))
    else:
        E = json.load(open(sys.argv[2], encoding="utf-8"))
    with Pool(6) as P:
        for d, r in P.imap_unordered(job, E):
            print(r, os.path.basename(d), flush=True)


if __name__ == "__main__":
    main()
