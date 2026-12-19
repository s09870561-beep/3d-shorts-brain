# DNA captions + stat labels in the SNIPER typography (same as lucas/scripts/captions_lucas.py):
# Montserrat ExtraBold, white, 5 px #141414 outline + soft offset shadow, one Title Case word at (540,1330) fs104,
# key words fs116 yellow / coral, numbers slam in at y=300 with a fs46 label at y=398.
# -> dna/captions/dna_FINAL.ass (captions + labels), dna_LABELS.ass (labels only, for the no-captions master)
import json, math, os, shutil
from PIL import ImageFont
R = r"D:\3d shorts\dna"; C = R + r"\captions"; os.makedirs(C + r"\fonts", exist_ok=True)
FP = r"D:\3d shorts\assets\fonts\montserrat\Montserrat-ExtraBold.ttf"; shutil.copy(FP, C + r"\fonts\Montserrat-ExtraBold.ttf")
TS = json.load(open(R + r"\dna_timestamps.json", encoding="utf-8")); W = TS["words"]; N = TS["N"]
YEL = "FFC92E"; COR = "FF7468"
def ts(f): cs = max(0, math.ceil((f - 1) / 30 * 100 - 1e-6) - 1); return f"{cs//360000}:{cs//6000%60:02d}:{cs//100%60:02d}.{cs%100:02d}"
ev = []
def add(l, a, b, st, tx): ev.append(f"Dialogue: {l},{ts(a)},{ts(b)},{st},,0,0,0,,{tx}")
POP = r"\fscx40\fscy40\t(0,90,\fscx112\fscy112)\t(90,170,\fscx100\fscy100)"
def bgr(c): return c[4:6] + c[2:4] + c[0:2]
_f = {}
def fit(s, size, maxw=1000):
    k = round(size / 1.219); _f.setdefault(k, ImageFont.truetype(FP, k)); w = _f[k].getlength(s) + 10
    return size if w <= maxw else int(size * maxw / w)
def txt(a, b, x, y, s, size, c="FFFFFF", pop=True, an=5):
    p = POP if pop else ""; size = fit(s, size)
    add(4, a, b, "Sh", rf"{{\an{an}\blur10\pos({x+4},{y+8})\fs{size}{p}}}{s}"); add(5, a, b, "Cap", rf"{{\an{an}\pos({x},{y})\fs{size}\1c&H{bgr(c)}&{p}}}{s}")
def slam(x, y, s, size, a, b, c="FFFFFF"):
    size = fit(s, size)
    add(4, a, b, "Sh", rf"{{\an5\blur10\pos({x+4},{y+8})\fs{size}\fscx230\fscy230\alpha&HFF&\t(0,70,\fscx94\fscy94\alpha&H70&)\t(70,150,\fscx100\fscy100)}}{s}")
    add(5, a, b, "Cap", rf"{{\an5\pos({x},{y})\fs{size}\1c&H{bgr(c)}&\fscx230\fscy230\alpha&H80&\t(0,70,\fscx94\fscy94\alpha&H00&)\t(70,150,\fscx100\fscy100)}}{s}")
KEY = {49: YEL, 114: YEL, 136: YEL, 140: YEL, 187: YEL, 306: COR, 370: COR, 503: YEL, 514: YEL, 710: YEL, 724: YEL, 823: YEL, 969: YEL, 1077: YEL}
def captions():
    for i, w in enumerate(W):
        a = w["frame_start"]; n = W[i + 1]["frame_start"] if i + 1 < len(W) else N + 1; b = n if n - w["frame_end"] <= 5 else w["frame_end"] + 3
        s = w["word"].strip().strip(".,?!"); s = s[:1].upper() + s[1:]; s = s + ("?" if w["word"].endswith("?") else "")
        c = KEY.get(a); txt(a, min(b, N + 1), 540, 1330, s, 116 if c else 104, c or "FFFFFF", pop=False)
KM = [(556, 1.0), (574, 2.0e4), (583, 3.844e5), (608, 1.496e8), (631, 7.78e8), (656, 1.43e9), (681, 4.5e9), (710, 5.2e9), (786, 6.0e9)]
def logip(f):
    if f <= KM[0][0]: return KM[0][1]
    for (a, x), (b, y) in zip(KM, KM[1:]):
        if a <= f <= b: t = (f - a) / (b - a); t = t * t * (3 - 2 * t); return 10 ** (math.log10(x) + (math.log10(y) - math.log10(x)) * t)
    return KM[-1][1]
def labels():
    slam(540, 300, "2 M", 150, 136, 167, YEL); txt(139, 167, 540, 398, "OF DNA IN EVERY CELL", 46, "FFFFFF", False)
    slam(540, 300, "NO DNA", 140, 363, 387, COR); txt(366, 387, 540, 398, "IN 9 OF 10 CELLS", 46, "FFFFFF", False)
    slam(540, 300, "3,000,000,000,000", 150, 503, 542, YEL); txt(506, 542, 540, 398, "THREADS OF DNA", 46, "FFFFFF", False)
    # distance counter: rolls every frame from launch, slams yellow when the rope runs out (f786)
    f = 574
    while f < 786:
        g = f + 1
        txt(f, g, 540, 300, f"{int(round(logip(f), -3 if logip(f) > 1e4 else 0)):,}", 150, "FFFFFF", False); f = g
    slam(540, 300, "6,000,000,000", 150, 786, 846, YEL)
    txt(574, 846, 540, 398, "KILOMETRES", 46, "FFFFFF", False)
    slam(540, 300, "9.5", 150, 969, 1013, YEL); txt(972, 1013, 540, 398, "YEARS", 46, "FFFFFF", False)
H = r"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Montserrat ExtraBold,100,&H00FFFFFF,&H00FFFFFF,&H00141414,&H00000000,0,0,0,0,100,100,0,0,1,5,0,5,20,20,0,1
Style: Sh,Montserrat ExtraBold,100,&H70000000,&H70000000,&H70000000,&H00000000,0,0,0,0,100,100,0,0,1,9,0,5,20,20,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
labels(); open(C + r"\dna_LABELS.ass", "w", encoding="utf-8-sig").write(H + "\n".join(ev) + "\n"); nl = len(ev)
captions(); open(C + r"\dna_FINAL.ass", "w", encoding="utf-8-sig").write(H + "\n".join(ev) + "\n")
print("labels", nl, "all", len(ev), "N", N)
