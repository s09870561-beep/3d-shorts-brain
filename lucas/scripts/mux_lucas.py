"""Lucas finishing: frames + 2D overlays (17, 0 -> 200 tally, 1961, JACK LUCAS label, one-word captions),
warm 1945 film grade on the White House beats, audio -> H.264 1080x1920.
  python mux_lucas.py <frames dir> <out.mp4> [--pat {:04d}.jpg] [--audio x.wav] [--nocap] [--to N]
  python mux_lucas.py <frames dir> <sheet.jpg> --sheet 1,20,37,...
Frames of any size are scaled to 1080x1920 (half-res previews work)."""
import sys, os, json, subprocess, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
A = sys.argv; src, dst = A[1], A[2]
def opt(k, d=None): return A[A.index(k) + 1] if k in A else d
PAT = opt("--pat", "{:04d}.jpg"); NOCAP = "--nocap" in A
R = r"D:\3d shorts\lucas"; W, H = 1080, 1920; N = 1062
AUD = opt("--audio", R + r"\lucas_vo_LOCKED.wav")
FP = r"D:\3d shorts\assets\fonts\montserrat\Montserrat-ExtraBold.ttf"; _f = {}
def F(s):
    s = max(16, int(s * 2)); _f.setdefault(s, ImageFont.truetype(FP, s)); return _f[s]
words = json.load(open(R + r"\lucas_timestamps.json", encoding="utf-8"))["words"]
YEL, WHT, COR = (255, 206, 46), (255, 255, 255), (255, 116, 104)

def ip(K, f):
    if f <= K[0][0]: return K[0][1]
    for (a, x), (b, y) in zip(K, K[1:]):
        if a <= f <= b: return x + (y - x) * (f - a) / (b - a)
    return K[-1][1]
def pop(f, a, n=5, k=.30): return 1 + k * max(0, 1 - (f - a) / n) ** 2 if f >= a else 1
def fade(f, a, b, i=2, o=4): return max(0, min(1, (f - a + 1) / i, (b - f + 1) / o))

# caption height (centre of the word, fraction of H) per shot, kept off the subject
CAP = [(1, .70), (49, .74), (146, .72), (253, .70), (351, .72), (457, .74), (567, .70), (679, .72), (729, .70), (823, .74), (988, .74)]
def frag_n(f): return int(round(200 * min(1, max(0, (f - 478) / 21)) ** 1.5))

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
            for i_, ln_ in enumerate((sub or "").split("\n")):
                if ln_: t(x, H * y + size * 1.25 + i_ * 54, ln_, 22, subcol, al * .95)
    # --- stat pops (cue frames from lucas_timestamps.json)
    big(79, 140, "17", 150, .200, sub="HE LIED ABOUT HIS AGE TO JOIN AT 14")
    if 478 <= f <= 566:
        n = frag_n(f); al = fade(f, 478, 566, 2, 4)
        t(W / 2, H * .190, f"{n}", 150 * (pop(f, 499, 6, .40) if n >= 200 else 1), YEL, al)
        t(W / 2, H * .190 + 125, "PIECES OF METAL STAYED IN HIM", 22, WHT, al * .95)
    big(574, 640, "1961", 120, .200, sub="16 YEARS LATER\nARMY PARACHUTE TRAINING")
    big(849, 925, "JACK LUCAS", 64, .195, col=WHT, sub="MEDAL OF HONOR \u00b7 IWO JIMA, 1945", subcol=YEL)
    # --- one-word captions, Title Case, hard swap
    if not NOCAP:
        w = [x for x in words if x["frame_start"] <= f]
        if w:
            x = w[-1]; i = words.index(x); nx = words[i + 1]["frame_start"] if i + 1 < len(words) else N + 1
            if f < min(nx, x["frame_end"] + 9):
                tx = x["word"].strip().rstrip(".,?!"); tx = tx[:1].upper() + tx[1:]
                cy = [c for c in CAP if c[0] <= f][-1][1]
                t(W / 2, H * cy, tx, min(54, 54 * 8.6 / max(8.6, len(tx) * .92)), WHT)
    sh = S.filter(ImageFilter.GaussianBlur(10)); im = im.convert("RGBA")
    im.paste((0, 0, 0), (0, 0), sh.point(lambda v: int(v * .62)))
    return Image.alpha_composite(im, L).convert("RGB")

def grade(f, im):
    """1945 White House beats (f823-1055): warm lifted film look, grain, gate weave; eased in out of the cloud, out at the whip."""
    if not (818 <= f <= 1056): return im
    w = min(1, (f - 818) / 8, (1056 - f) / 4)
    a = np.asarray(im, np.float32) / 255.
    y = a @ np.array([.2126, .7152, .0722], np.float32)
    film = a * .80 + y[..., None] * .20
    film = film * np.array([1.07, 1.00, .84], np.float32) + np.array([.035, .022, 0], np.float32)
    film = np.clip(film, 0, 1) ** 1.04
    rng = np.random.default_rng(f)
    n = rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32)
    n = np.asarray(Image.fromarray(((n * .25 + .5).clip(0, 1) * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR), np.float32) / 255. - .5
    film = film + n[..., None] * .09
    vig = 1 - .18 * (((np.linspace(-1, 1, W)[None, :]) ** 2 + (np.linspace(-1, 1, H)[:, None]) ** 2) / 2) ** 1.2
    film = film * vig[..., None].astype(np.float32)
    a = a * (1 - w) + film * w
    out = Image.fromarray((a.clip(0, 1) * 255).astype(np.uint8))
    if w > .5:
        dy = int(round(rng.normal(0, 1.2))); out = out.transform(out.size, Image.AFFINE, (1, 0, 0, 0, 1, dy), Image.BILINEAR)
    return out

def load(q):
    im = Image.open(q).convert("RGB")
    return im if im.size == (W, H) else im.resize((W, H), Image.LANCZOS)
ASS = opt("--ass")                     # sniper typography: captions + labels burned by libass (captions_lucas.py)
def frame(f, im): return grade(f, im) if ASS else draw(f, grade(f, im))

if __name__ == "__main__":
    if "--sheet" in A:
        fs = [int(x) for x in opt("--sheet").split(",")]; n = min(8, len(fs)); tw, th = 216, 384
        sh = Image.new("RGB", (n * tw, (len(fs) + n - 1) // n * th))
        for i, f in enumerate(fs):
            im = frame(f, load(os.path.join(src, PAT.format(f))))
            ImageDraw.Draw(im).text((10, H - 50), str(f), font=F(20), fill=(255, 255, 0))
            sh.paste(im.resize((tw, th), Image.LANCZOS), (i % n * tw, i // n * th))
        sh.save(dst, quality=90); sys.exit()
    end = int(opt("--to", N)); dst = os.path.abspath(dst); AUD = os.path.abspath(AUD)
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                          "-i", AUD, "-c:v", "libx264", "-crf", "16", "-preset", "slow", "-profile:v", "high", "-level", "4.2",
                          "-vf", (f"ass={os.path.basename(ASS)}:fontsdir=fonts," if ASS else "") + "scale=out_color_matrix=bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                          "-r", "30", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", dst],
                         stdin=subprocess.PIPE, cwd=os.path.dirname(os.path.abspath(ASS)) if ASS else None)
    miss = 0; last = None
    FR = range(1, end + 1)
    if opt("--edit"):                  # pause-trim edit list (edit_lucas.py): old frame numbers, so the grade stays per shot
        import importlib; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); FR = importlib.import_module(opt("--edit")).frames()
    for f in FR:
        q = os.path.join(src, PAT.format(f))
        if os.path.exists(q): last = load(q)
        else: miss += 1
        p.stdin.write(frame(f, last.copy()).tobytes())
    p.stdin.close(); p.wait(); print("ok", dst, "missing", miss)
