# Lucas captions + stat labels in the SNIPER typography (sniper/scripts/overlay.py, overlay_full.py, overlay_final.py):
# Montserrat ExtraBold, white, 5 px #141414 outline + soft offset shadow layer, one Title Case word at (540,1330) fs104,
# key words fs116 in yellow / coral, stat numbers slam in at y=300 with a fs46 label at y=398.
# -> lucas/captions/lucas_FINAL.ass (captions + labels) and lucas_LABELS.ass (labels only, for the no-captions master)
import json, math, os
from PIL import ImageFont
R = r"D:\3d shorts\lucas"; C = R + r"\captions"; os.makedirs(C + r"\fonts", exist_ok=True)
FP = r"D:\3d shorts\assets\fonts\montserrat\Montserrat-ExtraBold.ttf"
import shutil; shutil.copy(FP, C + r"\fonts\Montserrat-ExtraBold.ttf")
W = json.load(open(R + r"\lucas_timestamps.json", encoding="utf-8"))["words"]; N = 1062
YEL = "FFC92E"; COR = "FF7468"
def ts(f): cs = max(0, math.ceil((f - 1) / 30 * 100 - 1e-6) - 1); return f"{cs//360000}:{cs//6000%60:02d}:{cs//100%60:02d}.{cs%100:02d}"
ev = []
def add(l, a, b, st, tx): ev.append(f"Dialogue: {l},{ts(a)},{ts(b)},{st},,0,0,0,,{tx}")
POP = r"\fscx40\fscy40\t(0,90,\fscx112\fscy112)\t(90,170,\fscx100\fscy100)"
def bgr(c): return c[4:6] + c[2:4] + c[0:2]
def txt(a, b, x, y, s, size, c="FFFFFF", pop=True, an=5):
    p = POP if pop else ""
    add(4, a, b, "Sh", rf"{{\an{an}\blur10\pos({x+4},{y+8})\fs{size}{p}}}{s}"); add(5, a, b, "Cap", rf"{{\an{an}\pos({x},{y})\fs{size}\1c&H{bgr(c)}&{p}}}{s}")
def slam(x, y, s, size, a, b, c="FFFFFF"):
    add(4, a, b, "Sh", rf"{{\an5\blur10\pos({x+4},{y+8})\fs{size}\fscx230\fscy230\alpha&HFF&\t(0,70,\fscx94\fscy94\alpha&H70&)\t(70,150,\fscx100\fscy100)}}{s}")
    add(5, a, b, "Cap", rf"{{\an5\pos({x},{y})\fs{size}\1c&H{bgr(c)}&\fscx230\fscy230\alpha&H80&\t(0,70,\fscx94\fscy94\alpha&H00&)\t(70,150,\fscx100\fscy100)}}{s}")
_f = {}
def fit(s, size, maxw=1000):
    "libass fs = ascender+descender height; shrink a long word so it stays inside the frame"
    k = round(size / 1.219); _f.setdefault(k, ImageFont.truetype(FP, k)); w = _f[k].getlength(s) + 10
    return size if w <= maxw else int(size * maxw / w)
# key words: first frame of the word -> colour (sniper: numbers / scale yellow, danger coral)
KEY = {1: YEL, 9: COR, 79: YEL, 128: YEL, 287: COR, 350: COR, 436: YEL, 493: YEL, 499: YEL, 705: COR, 797: YEL, 856: YEL, 962: YEL, 1041: YEL}
def captions():
    for i, w in enumerate(W):
        a = w["frame_start"]; n = W[i + 1]["frame_start"] if i + 1 < len(W) else N + 1; b = n if n - w["frame_end"] <= 5 else w["frame_end"] + 3
        s = w["word"].strip().strip(".,?!"); s = s[:1].upper() + s[1:]; s = s + ("?" if w["word"].endswith("?") else "")
        c = KEY.get(a); size = fit(s, 116 if c else 104)
        txt(a, min(b, N + 1), 540, 1330, s, size, c or "FFFFFF", pop=False)
def labels():
    slam(540, 300, "17", 150, 79, 141, YEL); txt(82, 141, 540, 398, "HE LIED ABOUT HIS AGE TO JOIN AT 14", 46, "FFFFFF", False)
    # 0 -> 200 tally on "two hundred pieces of metal" (sniper distance-rewind style)
    def eio(a, b, f, p=3.2): t = max(0, min(1, (f - a) / (b - a))); return t ** p / (t ** p + (1 - t) ** p)
    for f in range(478, 499, 2): txt(f, min(f + 2, 499), 540, 300, f"{int(round(200 * eio(478, 499, f)))}", 150, "FFFFFF", False)
    slam(540, 300, "200", 150, 499, 567, YEL); txt(478, 567, 540, 398, "PIECES OF METAL STAYED IN HIM", 46, "FFFFFF", False)
    slam(540, 300, "1961", 150, 574, 641, "FFFFFF"); txt(577, 641, 540, 398, "16 YEARS LATER", 46, "FFFFFF", False); txt(577, 641, 540, 452, "ARMY PARACHUTE TRAINING", 46, "FFFFFF", False)
    txt(849, 926, 540, 300, "JACK LUCAS", 130, "FFFFFF", True); txt(852, 926, 540, 398, "MEDAL OF HONOR \u00b7 IWO JIMA, 1945", 46, YEL, True)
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
labels(); open(C + r"\lucas_LABELS.ass", "w", encoding="utf-8-sig").write(H + "\n".join(ev) + "\n"); nl = len(ev)
captions(); open(C + r"\lucas_FINAL.ass", "w", encoding="utf-8-sig").write(H + "\n".join(ev) + "\n")
print("labels", nl, "all", len(ev), "| shrunk:", [(w["word"], fit(w["word"].strip(".,?!").capitalize(), 116)) for w in W if fit(w["word"].strip(".,?!").capitalize(), 116) < 116])
