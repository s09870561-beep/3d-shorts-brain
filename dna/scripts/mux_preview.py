"""DNA preview: one-word captions, yellow stat pops, live km counter + locked VO.
python mux_preview.py <frames dir> <out.mp4> [--sheet f1,f2,...]"""
import sys, os, json, subprocess, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

src, dst = sys.argv[1], sys.argv[2]
FINAL = "--final" in sys.argv          # full-res PNG frames f0001.png, 1080x1920
NOCAP = "--nocap" in sys.argv          # no word captions (pops and counter stay)
AUD = sys.argv[sys.argv.index("--audio") + 1] if "--audio" in sys.argv else r"D:\3d shorts\dna\dna_vo_LOCKED.wav"
ASS = sys.argv[sys.argv.index("--ass") + 1] if "--ass" in sys.argv else None   # sniper typography via libass (captions_dna.py); replaces the PIL overlays
B = r"D:\3d shorts\dna"; W, H = (1080, 1920) if FINAL else (540, 960); K = W / 540
PAT = "{}/f{:04d}.png" if FINAL else "{}/{:04d}.jpg"
TS = json.load(open(B + r"\dna_timestamps.json", encoding="utf-8")); N = TS["N"]; words = TS["words"]
FP = r"D:\3d shorts\assets\fonts\montserrat\Montserrat-ExtraBold.ttf"; _f = {}


def F(s):
    s = max(8, int(s)); _f.setdefault(s, ImageFont.truetype(FP, s)); return _f[s]


YEL, WHT = (255, 212, 40), (255, 255, 255)
# real distances from Earth (km) at each body's cue; log-interpolated so the counter races
KM = [(556, 1.0), (574, 2.0e4), (583, 3.844e5), (608, 1.496e8), (631, 7.78e8), (656, 1.43e9), (681, 4.5e9),
      (710, 5.2e9), (786, 6.0e9)]
# v2: under the subject, above the bottom UI band; micro shots: top (the cell fills the lower half)
CAP = [(1, .72), (122, .32), (211, .72), (846, .70), (1030, .72)]


def logip(K, f):
    if f <= K[0][0]: return K[0][1]
    for (a, x), (b, y) in zip(K, K[1:]):
        if a <= f <= b:
            t = (f - a) / (b - a); t = t * t * (3 - 2 * t)
            return 10 ** (math.log10(x) + (math.log10(y) - math.log10(x)) * t)
    return K[-1][1]


def pop(f, a, n=5, k=.30):
    return 1 + k * max(0, 1 - (f - a) / n) ** 2 if f >= a else 1


def fade(f, a, b, i=2, o=4):
    return max(0, min(1, (f - a + 1) / i, (b - f + 1) / o))


def draw(f, im):
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); S = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(L); s = ImageDraw.Draw(S)

    def t(x, y, txt, size, col, al=1.):
        a = int(255 * al)
        size *= K
        d.text((x, y), txt, font=F(size), fill=(*col, a), anchor="mm")
        s.text((x, y), txt, font=F(size), fill=int(a * .85), anchor="mm", stroke_width=max(2, int(size * .06)), stroke_fill=int(a * .85))

    def big(a, b, txt, size, y, col=YEL, o=4):
        if a <= f <= b:
            t(W / 2, H * y, txt, size * pop(f, a), col, fade(f, a, b, 2, o))

    big(136, 166, "2 M", 120, .20)
    big(363, 386, "NO DNA", 92, .24)
    big(503, 541, "3,000,000,000,000", 44, .24)
    if 574 <= f <= 845:
        v = logip(KM, f); settled = f >= 786
        txt = f"{int(round(v, -3 if v > 1e4 else 0)):,} KM"
        t(W / 2, H * .20, txt, (40 if not settled else 44) * pop(f, 786, 6, .35), YEL if settled else WHT, fade(f, 574, 845, 3, 6))
    big(969, 1012, "9.5 YEARS", 64, .18)   # above the probe
    w = [x for x in words if x["frame_start"] <= f]
    if w and not NOCAP:
        x = w[-1]; i = words.index(x); nx = words[i + 1]["frame_start"] if i + 1 < len(words) else N + 1
        if f < min(nx, x["frame_end"] + 9):
            tx = x["word"].strip().rstrip(".,"); tx = tx[:1].upper() + tx[1:]
            cy = [c for c in CAP if c[0] <= f][-1][1]
            t(W / 2, H * cy, tx, min(54, 54 * 8.6 / max(8.6, len(tx) * .92)), WHT)
    sh = S.filter(ImageFilter.GaussianBlur(5 * K)); im = im.convert("RGBA")
    im.paste((0, 0, 0), (0, 0), sh.point(lambda v: int(v * .62)))
    return Image.alpha_composite(im, L).convert("RGB")


def load(q):
    return Image.open(q).convert("RGB").resize((W, H), Image.LANCZOS)


if __name__ == "__main__":
    if "--sheet" in sys.argv:
        fs = [int(x) for x in sys.argv[sys.argv.index("--sheet") + 1].split(",")]; n = min(8, len(fs))
        sh = Image.new("RGB", (n * 215, (len(fs) + n - 1) // n * 382))
        for i, f in enumerate(fs):
            im = draw(f, load(PAT.format(src, f))); ImageDraw.Draw(im).text((6, H - 22), str(f), font=F(17), fill=(255, 255, 0))
            sh.paste(im.resize((215, 382), Image.LANCZOS), (i % n * 215, i // n * 382))
        sh.save(dst, quality=90); sys.exit()
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                          "-i", os.path.abspath(AUD), "-c:v", "libx264", "-crf", "14" if FINAL else "17", "-preset", "slow", "-profile:v", "high", "-pix_fmt", "yuv420p",
                          "-vf", (f"ass={os.path.basename(ASS)}:fontsdir=fonts," if ASS else "") + "scale=out_color_matrix=bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                          "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", os.path.abspath(dst)], stdin=subprocess.PIPE, cwd=os.path.dirname(os.path.abspath(ASS)) if ASS else None)
    miss = 0; last = None
    for f in range(1, N + 1):
        q = PAT.format(src, f)
        if os.path.exists(q): last = load(q)
        else: miss += 1
        p.stdin.write((last if ASS else draw(f, last.copy())).tobytes())
    p.stdin.close(); p.wait(); print("ok", dst, "missing", miss)
