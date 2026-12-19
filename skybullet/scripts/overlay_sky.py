# Sky-bullet captions + stats in the SNIPER typography (copied from sniper/scripts/overlay.py, overlay_full.py, overlay_final.py):
# libass, Montserrat ExtraBold, white fill + dark 5 px outline + soft offset shadow layer,
# one-word Title Case captions fixed at y=1330 (104 px, key words 116 px yellow/coral),
# ONE stat slot at the top (150 px number at y=300, 46 px label at y=398), pops and slams exactly as sniper.
# -> skybullet/captions/sky_FINAL.ass (captions + stats) and sky_FINAL_nocap.ass (stats only)
import json, math, os, shutil
R = r"D:\3d shorts\skybullet"; C = R + r"\captions"; os.makedirs(C + r"\fonts", exist_ok=True)
shutil.copy(r"D:\3d shorts\assets\fonts\montserrat\Montserrat-ExtraBold.ttf", C + r"\fonts")
W = json.load(open(R + r"\skybullet_timestamps.json", encoding="utf-8"))["words"]; N = 1201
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
    for p, q in zip(s, s[1:]): xs.append(xs[-1] + (44 if "." in (p, q) else 64))   # sniper: digit-dot 44; digit-digit 64 (libass: fs150 = 96 px/em, digits ~.64 em)
    for ch, x in zip(s, xs): txt(f, g, round(540 + x - xs[-1] / 2), NY, ch, 150, c, False)
def counter(a, b, val, fmt, col):                   # one event per value change
    f = a
    while f < b:
        g = f + 1
        while g < b and fmt(val(g)) == fmt(val(f)): g += 1
        digits(fmt(val(f)), f, g, col(f)); f = g
def ip(K, f):
    if f <= K[0][0]: return K[0][1]
    for (a, x), (b, y) in zip(K, K[1:]):
        if a <= f <= b: return x + (y - x) * (f - a) / (b - a)
    return K[-1][1]
CLK = [(151, 6.0), (204, 17.0), (238, 19.0), (347, 21.5), (418, 30.0), (505, 49.2)]   # flight time (mux_sky)
SPD = [(347, 0), (372, 60), (400, 250), (418, 330)]                                    # fall speed km/h
one = lambda v: f"{v:.1f}"

txt(68, 110, 540, NY, "49 s", 150, YEL); label(68, 110, "UNTIL IT COMES BACK")
# flight clock: slams in, yields the slot to the speed beats, slams back (as sniper's clock did around 139 m)
for a, b in ((151, 221), (257, 372), (483, 505)):
    slam(540, NY, one(ip(CLK, a)), 150, a, a + 9)
    counter(a + 9, b, lambda f: ip(CLK, f), one, lambda f: WHT); label(a + (3 if a == 151 else 0), b, "SECONDS IN THE AIR")
slam(540, NY, "49.2", 150, 505, 527, YEL); label(505, 527, "SECONDS IN THE AIR")
txt(221, 257, 540, NY, "0 km/h", 150, YEL); label(221, 257, "DEAD STOP")
counter(372, 418, lambda f: ip(SPD, f), lambda v: f"{v:.0f}", lambda f: WHT); label(372, 418, "KM/H, FALLING")
slam(540, NY, "330 km/h", 150, 418, 483, YEL); label(418, 483, "TOP SPEED, FALLING")
txt(643, 672, 540, NY, "3 km", 150, YEL); label(643, 672, "POINT FIRST, STILL LETHAL")
txt(801, 842, 540, NY, "19", 150, YEL); label(801, 842, "PEOPLE HIT")
txt(842, 870, 540, NY, "1 DIED", 150, COR)
slam(540, NY, "1919", 150, 873, 949); label(910, 949, "U.S. ARMY TEST")
txt(949, 973, 540, NY, "MIAMI", 150, WHT); label(949, 973, "U.S. ARMY TEST")
counter(979, 1003, lambda f: 500 * min(1, (f - 979) / 24) ** .6, lambda v: f"{int(v)}", lambda f: YEL)
slam(540, NY, "500+", 150, 1003, 1021, YEL); label(979, 1021, "SHOTS STRAIGHT UP")
txt(1046, 1079, 540, NY, "2", 150, YEL); label(1046, 1079, "IN THE BUCKET")
STATS = list(ev); ev.clear()

# ---------------- one-word captions (sniper overlay.py + overlay_final.py) ----------------
KEY = {68: "COR", 136: "COR", 178: "YEL", 238: "YEL", 347: "YEL", 418: "YEL", 430: "YEL", 497: "YEL", 643: "YEL", 656: "YEL",
       801: "YEL", 849: "COR", 873: "YEL", 885: "YEL", 979: "YEL", 993: "YEL", 1046: "YEL", 1079: "YEL", 1168: "YEL"}
for i, w in enumerate(W):
    a = w["frame_start"]; n = W[i + 1]["frame_start"] if i + 1 < len(W) else N + 1
    b = n if n - w["frame_end"] <= 5 else w["frame_end"] + 3
    s = w["word"].strip()
    s = s if s == "U.S." else s.rstrip(".,?!"); s = s[:1].upper() + s[1:]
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
for name, e in (("sky_FINAL.ass", STATS + CAPS), ("sky_FINAL_nocap.ass", STATS)):
    open(os.path.join(C, name), "w", encoding="utf-8-sig").write(H + "\n".join(e) + "\n")
print(len(STATS), "stat events,", len(CAPS), "caption events; coloured:", [w["word"] for w in W if w["frame_start"] in KEY])
