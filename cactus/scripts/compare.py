"""Side-by-side + numbers: ours vs Zack frames. usage: python compare.py out.png ours.png zack1.jpg [zack2.jpg ...]"""
import sys, numpy as np, cv2
out, ours, refs = sys.argv[1], sys.argv[2], sys.argv[3:]
def stats(p):
    b = cv2.resize(cv2.imread(p), (360, 640), interpolation=cv2.INTER_AREA); rgb = b[..., ::-1].astype(np.float32) / 255
    l = .2126 * rgb[..., 0] + .7152 * rgb[..., 1] + .0722 * rgb[..., 2]
    hsv = cv2.cvtColor(b, cv2.COLOR_BGR2HSV); h = hsv[..., 0] * 2.; s = hsv[..., 1] / 255.; v = hsv[..., 2] / 255.
    cyan = ((h > 175) & (h < 215) & (s > .3) & (v > .4)).mean()
    warm = (((h < 30) | (h > 340)) & (s > .3) & (v > .3)).mean()
    return dict(luma=l.mean(), nearblack=(l < .06).mean(), sat=s[v > .15].mean(), cyan=cyan, warm=warm), b
rows = []; tiles = []
for p in [ours] + refs:
    st, b = stats(p); rows.append((p.split("/")[-1].split("\\")[-1], st)); tiles.append(b)
for n, st in rows: print(f"{n:28s} luma {st['luma']:.3f}  near-black {100*st['nearblack']:.1f}%  sat {st['sat']:.2f}  cyan {100*st['cyan']:.0f}%  warm/red {100*st['warm']:.0f}%")
img = np.concatenate(tiles, 1)
for i, (n, st) in enumerate(rows):
    cv2.putText(img, ("OURS" if i == 0 else "ZACK ") + (n[:14] if i else ""), (8 + 360 * i, 24), cv2.FONT_HERSHEY_SIMPLEX, .6, (255, 255, 255), 2)
cv2.imwrite(out, img)
