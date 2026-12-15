"""Car-hits-wall inset (Shot 3): white silhouette car slams into a concrete block on "concrete".
usage: python make_inset.py <H> <out.mov>  -> RGBA PNG-in-MOV, length FRAMES, hit at frame HIT"""
import sys, math, random, os, subprocess, json
from PIL import Image, ImageDraw, ImageFilter
H = int(sys.argv[1]); OUT = sys.argv[2]
W = H * 9 // 16
CUE = json.load(open(r"D:\3d shorts\elevator\vo\cue_times_v2.json"))
F = lambda s: 1 + round(s * 30)
START = F(CUE["crash"]) - 6; HIT = F(CUE["concrete"]); END = HIT + 20
N = END - START + 1
iw, ih = int(W * 0.78), int(W * 0.40)
k = iw / 800.0
random.seed(4)
dust = [(random.uniform(-1, 1), random.uniform(-1, 0.3), random.uniform(4, 14)) for _ in range(40)]
tmp = OUT + "_frames"; os.makedirs(tmp, exist_ok=True)
def car(d, x, squash):
    # side-view sedan silhouette (facing right), squashed at the front on impact
    L = 300 * k * (1 - 0.18 * squash); y0 = ih * 0.72
    body = [(x - L, y0 - 18 * k), (x - L, y0 - 60 * k), (x - L * 0.78, y0 - 66 * k), (x - L * 0.62, y0 - 112 * k),
            (x - L * 0.25, y0 - 114 * k), (x - L * 0.10, y0 - 70 * k), (x, y0 - 62 * k + squash * 14 * k), (x, y0 - 18 * k)]
    d.polygon(body, fill=(255, 255, 255, 255))
    for wx in (x - L * 0.80, x - L * 0.20):
        r = 30 * k; d.ellipse([wx - r, y0 - 18 * k - r, wx + r, y0 - 18 * k + r], fill=(255, 255, 255, 255))
        r2 = 13 * k; d.ellipse([wx - r2, y0 - 18 * k - r2, wx + r2, y0 - 18 * k + r2], fill=(20, 27, 38, 255))
    # windows
    d.polygon([(x - L * 0.60, y0 - 104 * k), (x - L * 0.28, y0 - 106 * k), (x - L * 0.16, y0 - 70 * k), (x - L * 0.72, y0 - 68 * k)], fill=(20, 27, 38, 255))
for i in range(N):
    f = START + i
    im = Image.new("RGBA", (iw, ih), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    shake = (math.sin(f * 2.7) * 6 * k * math.exp(-(f - HIT) / 5)) if f >= HIT else 0
    d.rounded_rectangle([3, 3, iw - 4, ih - 4], radius=int(22 * k), fill=(20, 27, 38, 235), outline=(255, 255, 255, 255), width=max(3, int(5 * k)))
    gy = ih * 0.72
    d.line([(16 * k, gy + 12 * k), (iw - 16 * k, gy + 12 * k)], fill=(120, 130, 145, 255), width=max(2, int(3 * k)))
    wall_x = iw * 0.80
    d.rectangle([wall_x + shake, ih * 0.22, iw * 0.93 + shake, gy + 12 * k], fill=(150, 152, 156, 255))
    for yy in range(int(ih * 0.28), int(gy), int(28 * k)):
        d.line([(wall_x + shake, yy), (iw * 0.93 + shake, yy)], fill=(120, 122, 126, 255), width=1)
    if f < HIT:
        u = (f - START) / (HIT - START); x = iw * 0.05 + (wall_x - iw * 0.05) * u ** 1.4 + 300 * k * 0.6 * u
        x = min(x, wall_x); car(d, x + 0 * shake, 0)
        for s in range(4):   # speed lines
            yy = gy - (30 + s * 22) * k; d.line([(x - 330 * k - 80 * k * s, yy), (x - 330 * k - 10 * k, yy)], fill=(255, 255, 255, 160), width=max(2, int(3 * k)))
    else:
        sq = min(1.0, (f - HIT) / 3.0); car(d, wall_x + shake, sq)
        # dust/debris burst
        t = f - HIT
        for (dx, dy, sp) in dust:
            px = wall_x + dx * sp * t * k * 2.2; py = gy - 50 * k + dy * sp * t * k * 2.2 + 0.6 * t * t * k
            r = max(1, (6 - t * 0.2) * k)
            if t < 18: d.ellipse([px - r, py - r, px + r, py + r], fill=(220, 220, 215, max(0, 255 - t * 13)))
        if t < 3:
            d.rectangle([3, 3, iw - 4, ih - 4], outline=(255, 59, 48, 255), width=max(4, int(8 * k)))
    # pop-in scale for the first 4 frames
    if i < 4:
        s = 0.6 + 0.4 * (i + 1) / 4; im = im.resize((max(1, int(iw * s)), max(1, int(ih * s))))
        bg = Image.new("RGBA", (iw, ih), (0, 0, 0, 0)); bg.paste(im, ((iw - im.width) // 2, (ih - im.height) // 2)); im = bg
    im.save(os.path.join(tmp, f"i_{i:03d}.png"))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "30", "-i", os.path.join(tmp, "i_%03d.png"), "-c:v", "png", OUT], check=True)
json.dump({"start": START, "end": END, "w": iw, "h": ih}, open(OUT + ".json", "w"))
print("inset", OUT, "frames", START, END, iw, ih)
