# Vest captions + stats in the SNIPER typography (port of skybullet/scripts/overlay_sky.py, itself copied from
# sniper/scripts/overlay.py, overlay_full.py, overlay_final.py):
# libass, Montserrat ExtraBold, white fill + dark 5 px outline + soft offset shadow layer,
# one-word Title Case captions fixed at y=1330 (104 px, key words 116 px yellow/coral),
# ONE stat slot at the top (150 px number at y=300, 46 px label at y=398), pops and slams exactly as sniper.
# Stat beats = the old PIL stats in mux_vest.py (same frames, so the sound-mix pops still land).
# -> vest/captions/vest_FINAL.ass (captions + stats) and vest_FINAL_nocap.ass (stats only)
import json, math, os, shutil
R = r"D:\3d shorts\vest"; C = R + r"\captions"; os.makedirs(C + r"\fonts", exist_ok=True)
shutil.copy(r"D:\3d shorts\assets\fonts\montserrat\Montserrat-ExtraBold.ttf", C + r"\fonts")
W = json.load(open(R + r"\vest_timestamps.json", encoding="utf-8"))["words"]; N = 1066
YEL = "FFC92E"; COR = "FF7468"; WHT = "FFFFFF"

def ts(f):  # frame (1-based) -> ass time, a centisecond early so frame f is covered (sniper overlay_full)
    cs = max(0, math.ceil((f - 1) / 30 * 100 - 1e-6) - 1); return f"{cs//360000}:{cs//6000%60:02d}:{cs//100%60:02d}.{cs%100:02d}"
ev = []
def add(l, a, b, st, tx): ev.append(f"Dialogue: {l},{ts(a)},{ts(b)},{st},,0,0,0,,{tx}")
POP = r"\fscx40\fscy40\t(0,90,\fscx112\fscy112)\t(90,170,\fscx100\fscy100)"
def bgr(c): return c[4:6] + c[2:4] + c[0:2]
def txt(a, b, x, y, s, size, c=WHT, pop=True, an=5):
    p = POP if pop else ""
    add(4, a, b, "Sh", rf"{{\an{an}\blur10\pos({x+4},{y+8})\fs{size}{p}}}{s}")
    add(5, a, b, "Cap", rf"{{\an{an}\pos({x},{y})\fs{size}\1c&H{bgr(c)}&{p}}}{s}")
def slam(x, y, s, size, a, b, c=WHT):
    add(4, a, b, "Sh", rf"{{\an5\blur10\pos({x+4},{y+8})\fs{size}\fscx230\fscy230\alpha&HFF&\t(0,70,\fscx94\fscy94\alpha&H70&)\t(70,150,\fscx100\fscy100)}}{s}")
    add(5, a, b, "Cap", rf"{{\an5\pos({x},{y})\fs{size}\1c&H{bgr(c)}&\fscx230\fscy230\alpha&H80&\t(0,70,\fscx94\fscy94\alpha&H00&)\t(70,150,\fscx100\fscy100)}}{s}")

# ---------------- stat slot (top) ----------------
NY, LY = 300, 398                                   # number centre, label centre (sniper)
def label(a, b, s): txt(a, b, 540, LY, s, 46, WHT, False)
def digits(s, f, g, c):                             # fixed cells so a running number never jitters (sniper digits())
    xs = [0]
    for p, q in zip(s, s[1:]): xs.append(xs[-1] + (44 if "." in (p, q) else 64))
    for ch, x in zip(s, xs): txt(f, g, round(540 + x - xs[-1] / 2), NY, ch, 150, c, False)
def counter(a, b, val, fmt, col):                   # one event per value change
    f = a
    while f < b:
        g = f + 1
        while g < b and fmt(val(g)) == fmt(val(f)): g += 1
        digits(fmt(val(f)), f, g, col(f)); f = g

slam(540, NY, "4 cm", 150, 99, 165, YEL); label(99, 165, "INTO YOUR CHEST, THROUGH THE VEST")      # the punch (sound pop f99)
txt(179, 238, 540, NY, "1,400 km/h", 150, YEL); label(179, 238, "FASTER THAN SOUND")
txt(292, 352, 540, NY, "5\u00d7", 150, YEL); label(292, 352, "STRONGER THAN STEEL, POUND FOR POUND")
txt(629, 652, 540, NY, "44 mm", 150, YEL); label(629, 652, "DENT IN THE CLAY BEHIND A VEST")
txt(873, 934, 540, NY, "RICHARD DAVIS", 150, WHT); label(880, 934, "1970s \u00b7 PIZZA DRIVER, VEST INVENTOR")
txt(966, 995, 540, NY, "VEST TEST", 150, WHT); label(966, 995, "FILMED, TO PROVE IT WORKS")
# 1 -> 192 tally over the firing montage, lands on "two" (f1036) and slams
counter(996, 1036, lambda f: 1 + 191 * min(1, max(0, (f - 999) / 37)) ** 1.6, lambda v: f"{int(round(v))}", lambda f: WHT)
slam(540, NY, "192", 150, 1036, 1048, YEL); label(996, 1048, "SHOTS INTO HIS OWN VEST")
STATS = list(ev); ev.clear()

# ---------------- one-word captions (sniper overlay.py + overlay_final.py) ----------------
KEY = {51: "COR", 95: "COR", 103: "YEL", 113: "YEL", 145: "COR", 179: "YEL", 196: "YEL", 211: "YEL", 250: "YEL", 292: "YEL",
       332: "YEL", 377: "YEL", 424: "YEL", 603: "COR", 724: "COR", 775: "YEL", 870: "YEL", 880: "YEL", 901: "YEL", 966: "COR",
       1001: "YEL", 1021: "YEL", 1036: "YEL"}
for i, w in enumerate(W):
    a = w["frame_start"]; n = W[i + 1]["frame_start"] if i + 1 < len(W) else N + 1
    b = n if n - w["frame_end"] <= 5 else w["frame_end"] + 3
    s = w["word"].strip().rstrip(".,?!"); s = s[:1].upper() + s[1:]
    s += "?" if w["word"].endswith("?") else ""
    k = KEY.get(a); c = {"COR": COR, "YEL": YEL}.get(k, WHT)
    txt(a, b, 540, 1330, s, 116 if k else 104, c, pop=False)
CAPS = list(ev)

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
for name, e in (("vest_FINAL.ass", STATS + CAPS), ("vest_FINAL_nocap.ass", STATS)):
    open(os.path.join(C, name), "w", encoding="utf-8-sig").write(H + "\n".join(e) + "\n")
print(len(STATS), "stat events,", len(CAPS), "caption events; coloured:", [w["word"] for w in W if w["frame_start"] in KEY])
