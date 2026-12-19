"""Sky-bullet finishing: frames + 2D overlays (flight clock, speedometer, stat pops, one-word captions),
1919 sepia/grain grade, audio -> H.264 1080x1920.
  python mux_sky.py <frames dir> <out.mp4> [--pat {:04d}.jpg] [--audio x.wav] [--nocap] [--to N] [--ass captions/x.ass]
  python mux_sky.py <frames dir> <sheet.jpg> --sheet 1,20,37,...
Frames of any size are scaled to 1080x1920 (half-res previews work)."""
import sys, os, json, subprocess, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
A = sys.argv; src, dst = A[1], A[2]
def opt(k, d=None): return A[A.index(k) + 1] if k in A else d
PAT = opt("--pat", "{:04d}.jpg"); NOCAP = "--nocap" in A
ASS = opt("--ass"); NOTEXT = "--notext" in A or bool(ASS)   # --ass: sniper-style libass text (overlay_sky.py) replaces the PIL text
R = r"D:\3d shorts\skybullet"; W, H = 1080, 1920; N = 1201
AUD = os.path.abspath(opt("--audio", R + r"\skybullet_vo_LOCKED.wav"))
FP = r"D:\3d shorts\assets\fonts\montserrat\Montserrat-ExtraBold.ttf"; _f = {}
def F(s):
    s = max(16, int(s * 2)); _f.setdefault(s, ImageFont.truetype(FP, s)); return _f[s]
words = json.load(open(R + r"\skybullet_timestamps.json", encoding="utf-8"))["words"]
YEL, WHT, COR = (255, 206, 46), (255, 255, 255), (255, 116, 104)

def ip(K, f):
    if f <= K[0][0]: return K[0][1]
    for (a, x), (b, y) in zip(K, K[1:]):
        if a <= f <= b: return x + (y - x) * (f - a) / (b - a)
    return K[-1][1]
def pop(f, a, n=5, k=.30): return 1 + k * max(0, 1 - (f - a) / n) ** 2 if f >= a else 1
def fade(f, a, b, i=2, o=4): return max(0, min(1, (f - a + 1) / i, (b - f + 1) / o))

# flight time (s) of the first bullet: up ~18 s, hang, then the slow fall; stops at 49.2 on the plank (f505)
CLK = [(151, 6.0), (204, 17.0), (238, 19.0), (347, 21.5), (418, 30.0), (505, 49.2)]
# fall speed (km/h): it accelerates, then the air holds it at ~330
SPD = [(347, 0), (372, 60), (400, 250), (418, 330)]
# caption height (fraction of frame height, centre of the word) per shot: kept off the subject
CAP = [(1, .66), (68, .66), (110, .70), (151, .68), (257, .70), (372, .70), (483, .70), (527, .68),
       (611, .70), (690, .42), (746, .735), (870, .70), (973, .70), (1042, .735), (1123, .70)]

def draw(f, im):
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); S = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(L); s = ImageDraw.Draw(S)
    def t(x, y, txt, size, col, al=1.):
        if al <= 0: return
        a = int(255 * al)
        d.text((x, y), txt, font=F(size), fill=(*col, a), anchor="mm")
        s.text((x, y), txt, font=F(size), fill=int(a * .85), anchor="mm", stroke_width=max(4, int(size * .12)), stroke_fill=int(a * .85))
    def big(a, b, txt, size, y, col=YEL, x=W / 2, o=4, sub=None, subcol=WHT):
        if a <= f <= b:
            al = fade(f, a, b, 2, o); t(x, H * y, txt, size * pop(f, a), col, al)
            if sub: t(x, H * y + size * 1.25, sub, 22, subcol, al * .95)
    # --- flight clock: top, under the status-bar band
    if 151 <= f <= 526:
        v = ip(CLK, f); stopped = f >= 505
        k = pop(f, 151, 6, .45) if f < 157 else pop(f, 505, 6, .40)
        al = fade(f, 151, 526, 3, 5)
        t(W / 2, H * .190, f"{v:.1f} s", 58 * k, YEL if stopped else WHT, al)
        t(W / 2, H * .190 + 78, "FLIGHT TIME", 21, WHT, al * .9)
    # --- stat pops
    big(68, 109, "49 s", 92, .285, sub="UNTIL IT COMES BACK")
    big(221, 256, "0 km/h", 70, .300, sub="DEAD STOP", o=5)
    if 372 <= f <= 482:
        v = ip(SPD, f); hot = f >= 418
        t(W / 2, H * .300, f"{v:.0f} km/h", (64 * pop(f, 418, 6, .40)) if hot else 56, YEL if hot else WHT, fade(f, 372, 482, 3, 5))
        t(W / 2, H * .300 + 76, "TOP SPEED, FALLING" if hot else "FALLING", 21, WHT, fade(f, 372, 482, 3, 5) * .9)
    big(643, 671, "3 km", 96, .215, sub="POINT FIRST, STILL LETHAL")
    big(801, 841, "19", 120, .575, sub="PEOPLE HIT")
    big(849, 869, "1 DIED", 84, .585, col=COR, o=3)
    big(873, 905, "1919", 120, .235)
    big(949, 972, "MIAMI", 84, .235, col=WHT, sub="U.S. ARMY TEST")
    if 979 <= f <= 1020:
        n = int(min(500, 500 * min(1, (f - 979) / 24) ** .6)); full = n >= 500
        t(W / 2, H * .235, f"{n}+" if full else f"{n}", 112 * (pop(f, 1003, 6, .35) if full else 1), YEL, fade(f, 979, 1020, 2, 4))
        t(W / 2, H * .235 + 140, "SHOTS STRAIGHT UP", 22, WHT, fade(f, 979, 1020, 2, 4) * .95)
    big(1046, 1078, "2", 110, .600, sub="IN THE PAIL")
    # --- one-word captions, Title Case, hard swap
    if not NOCAP:
        w = [x for x in words if x["frame_start"] <= f]
        if w:
            x = w[-1]; i = words.index(x); nx = words[i + 1]["frame_start"] if i + 1 < len(words) else N + 1
            if f < min(nx, x["frame_end"] + 9):
                tx = x["word"].strip().rstrip(".,?!"); tx = tx[:1].upper() + tx[1:]
                if tx.endswith("..."): tx = tx[:-3]
                cy = [c for c in CAP if c[0] <= f][-1][1]
                t(W / 2, H * cy, tx, min(54, 54 * 8.6 / max(8.6, len(tx) * .92)), WHT)
    sh = S.filter(ImageFilter.GaussianBlur(10)); im = im.convert("RGBA")
    im.paste((0, 0, 0), (0, 0), sh.point(lambda v: int(v * .62)))
    return Image.alpha_composite(im, L).convert("RGB")

SEPIA = np.array([[.393, .769, .189], [.349, .686, .168], [.272, .534, .131]], np.float32)
def grade(f, im):
    """1919 section (S10-S12, f870-1192): opens in sepia with grain, a soft top-down wipe to colour f884-904,
    a light warm film tint and fading grain stay to the end of S12."""
    if not (870 <= f <= 1192): return im
    a = np.asarray(im, np.float32) / 255.
    sep = np.clip(a @ SEPIA.T * .92, 0, 1)
    y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    edge = (f - 884) / 20.0 * 1.3 - .15                       # wipe front, top -> bottom
    m = np.clip((y - edge) / .15 + .5, 0, 1) if f < 904 else np.zeros_like(y)
    m = np.maximum(m, .14)                                      # keep a faint archival tint throughout
    a = a * (1 - m) + sep * m
    g = .085 if f < 904 else .085 - .045 * min(1, (f - 904) / 60)
    rng = np.random.default_rng(f)
    n = rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32)
    n = np.asarray(Image.fromarray(((n * .25 + .5).clip(0, 1) * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR), np.float32) / 255. - .5
    a = a + n[..., None] * g * 2
    vig = 1 - .16 * (((np.linspace(-1, 1, W)[None, :]) ** 2 + (np.linspace(-1, 1, H)[:, None]) ** 2) / 2) ** 1.2
    a = a * vig[..., None].astype(np.float32)
    return Image.fromarray((a.clip(0, 1) * 255).astype(np.uint8))

def load(q):
    im = Image.open(q).convert("RGB")
    return im if im.size == (W, H) else im.resize((W, H), Image.LANCZOS)
def frame(f, im): return grade(f, im) if NOTEXT else draw(f, grade(f, im))

if __name__ == "__main__":
    if "--sheet" in A:
        fs = [int(x) for x in opt("--sheet").split(",")]; n = min(8, len(fs)); tw, th = 216, 384
        sh = Image.new("RGB", (n * tw, (len(fs) + n - 1) // n * th))
        for i, f in enumerate(fs):
            im = frame(f, load(os.path.join(src, PAT.format(f))))
            ImageDraw.Draw(im).text((10, H - 50), str(f), font=F(20), fill=(255, 255, 0))
            sh.paste(im.resize((tw, th), Image.LANCZOS), (i % n * tw, i // n * th))
        sh.save(dst, quality=90); sys.exit()
    end = int(opt("--to", N))
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                          "-i", AUD, "-c:v", "libx264", "-crf", "16", "-preset", "slow", "-profile:v", "high", "-level", "4.2",
                          "-vf", (f"ass={os.path.basename(ASS)}:fontsdir=fonts," if ASS else "") + "scale=out_color_matrix=bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                          "-r", "30", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", os.path.abspath(dst)],
                         stdin=subprocess.PIPE, cwd=os.path.dirname(os.path.abspath(ASS)) if ASS else None)
    miss = 0; last = None
    FR = range(1, end + 1)
    if opt("--edit"):                  # pause-trim edit list (edit_sky.py): old frame numbers, so the grade stays per shot
        import importlib; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); FR = importlib.import_module(opt("--edit")).frames()
    for f in FR:
        q = os.path.join(src, PAT.format(f))
        if os.path.exists(q): last = load(q)
        else: miss += 1
        p.stdin.write(frame(f, last.copy()).tobytes())
    p.stdin.close(); p.wait(); print("ok", dst, "missing", miss)
