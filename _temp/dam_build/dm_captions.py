"""Gate 5 captions: 2-4 word chunks from dam_timestamps.json, frame-accurate hard swaps, active-word pop (subtle scale punch, no
bounce), colour-coded danger / engineering / payoff terms, Montserrat ExtraBold (Arial Black fallback), dark outline + soft drop
shadow, centred at 69 % height. Every word is its own positioned event so the active-word punch never reflows its neighbours.
-> D:/3d shorts/dam/captions/dam_captions.ass (+ _temp/g5_captions.json for checks)"""
import json, re, math, os
from PIL import ImageFont
T = r"D:\3d shorts\_temp"; CAPD = r"D:\3d shorts\dam\captions"; FONTS = os.path.join(CAPD, "fonts")
d = json.load(open(os.path.join(T, "dam_timestamps.json"), encoding="utf-8")); W = d["words"]; END_F = d["N"]
SCRIPT = ("Drop boulders across a rushing river, and the water should stop. It doesn't—it blasts straight through the gaps. Pack those gaps "
          "with wet clay, and a calm lake rises behind your wall. Until it hits the rim—water spills over the top and washes the entire wall away. "
          "Rebuild it with a stone spillway carved into the side. Now floodwater routes around your wall, never over it. Build taller for a deeper "
          "lake, and a hidden killer shows up. Water pressure explodes with depth—pushing hardest at the very bottom until your thin wall cracks. "
          "Match that pressure triangle in solid concrete: narrow at the top, massively thick at the base. Now run a steel pipe through the bottom "
          "with a gate. Open it—and deep pressure blasts out a roaring jet. Aim it at a turbine, spin a generator— and the entire village below lights up.")
TXT = [re.sub(r"[^\w']", "", w) for w in re.split(r"[\s—]+", SCRIPT) if re.sub(r"[^\w']", "", w)]   # locked script words, 1:1 with Whisper timings
assert len(TXT) == len(W), (len(TXT), len(W))
FIXES = [(j, W[j]["word"], TXT[j]) for j in range(len(W)) if re.sub(r"[^\w']", "", W[j]["word"]).lower() != TXT[j].lower()]
FONTNAME, FONTFILE = "Montserrat ExtraBold", "Montserrat-ExtraBold.ttf"
if not os.path.exists(os.path.join(FONTS, FONTFILE)): FONTNAME, FONTFILE = "Arial Black", "ariblk.ttf"     # fallback
EM = 72                                                   # rendered em in px (libass: em = Fontsize * 1000 / (winAscent + winDescent))
FS = round(EM * 1562 / 1000) if FONTFILE.startswith("Montserrat") else EM
PF = ImageFont.truetype(os.path.join(FONTS, FONTFILE), EM)          # chunking metric (keeps the approved Gate-5 segmentation)
EMC = 64                                                  # v2 ALL CAPS render size (cap height 44 px)
FS = round(EMC * 1562 / 1000) if FONTFILE.startswith("Montserrat") else EMC
PC = ImageFont.truetype(os.path.join(FONTS, FONTFILE), EMC); SPACE_C = PC.getlength(" ") * 1.35; MAXW_C = 960
def caps(j): return TXT[j].upper()
Y = round(0.69 * 1920)                                    # 69 % down from the top (1325 px): above the bottom-25 % UI bar (1440 px)
HPF = os.path.join(T, "g5_capcheck.json"); HP = json.load(open(HPF)) if os.path.exists(HPF) else {}
CLEAR, Y_MIN, Y_MAX = 80, round(0.60 * 1920), round(0.72 * 1920)   # >= 80 px from hero points; band stays above the 1440 px UI bar
MAXW = 940; SPACE = PF.getlength(" ") * 1.35
def clean(w): return re.sub(r"^[^\w']+|[^\w']+$", "", w)
def title(w): w = clean(w); return w[:1].upper() + w[1:].lower() if w else w
def hexc(rgb): r, g, b = int(rgb[1:3], 16), int(rgb[3:5], 16), int(rgb[5:7], 16); return "&H%02X%02X%02X&" % (b, g, r)
RED, CYAN, GOLD, WHITE = hexc("#FF3B30"), hexc("#40E0FF"), hexc("#FFD15C"), hexc("#FFFFFF")
TERMS = [(("doesn't",), RED), (("blasts",), RED), (("washes",), RED), (("hidden", "killer"), RED), (("explodes",), RED), (("cracks",), RED),
         (("wet", "clay"), CYAN), (("spillway",), CYAN), (("pressure",), CYAN), (("solid", "concrete"), CYAN), (("roaring", "jet"), CYAN),
         (("turbine",), CYAN), (("lights", "up"), GOLD)]
low = [clean(w["word"]).lower() for w in W]
units, i = [], 0                                          # unit = word or colour term (never split across chunks)
while i < len(W):
    hit = next(((t, c) for t, c in TERMS if tuple(low[i:i + len(t)]) == t), None)
    n = len(hit[0]) if hit else 1
    units.append({"idx": list(range(i, i + n)), "color": hit[1] if hit else WHITE}); i += n
def wlen(ix): return sum(PF.getlength(title(TXT[j])) for j in ix) + SPACE * (len(ix) - 1)
def brk_after(j):                                         # sentence/clause end or a real pause after word j
    return bool(re.search(r"[.,!?;:]$", W[j]["word"])) or (j + 1 < len(W) and W[j + 1]["start"] - W[j]["end"] > 0.45)
GLUE = {"a", "an", "the", "and", "with", "at", "your", "in", "into", "for", "of", "to", "it", "through", "over", "around", "until", "never"}
clauses, cur = [], []                                     # clauses end at punctuation or a real pause
for u in units:
    cur.append(u)
    if brk_after(u["idx"][-1]): clauses.append(cur); cur = []
if cur: clauses.append(cur)
k = 0
while k < len(clauses):                                   # a 1-word clause rides with the next one
    if sum(len(u["idx"]) for u in clauses[k]) == 1 and k + 1 < len(clauses): clauses[k] += clauses.pop(k + 1)
    k += 1
def ccost(c):
    ix = sum((u["idx"] for u in c), []); n = len(ix)
    if n > 4 or wlen(ix) > MAXW: return 1e9
    cost = {1: 6.0, 2: 1.0, 3: 0.0, 4: 0.7}[n]
    if low[ix[-1]] in GLUE and not brk_after(ix[-1]): cost += 2.5
    if (W[ix[-1]]["end"] - W[ix[0]]["start"]) < 0.45: cost += 0.6
    return cost
chunks = []
for cl in clauses:                                        # optimal segmentation of each clause (DP over unit boundaries)
    n = len(cl); best = [0.0] + [1e18] * n; arg = [0] * (n + 1)
    for e in range(1, n + 1):
        for s_ in range(max(0, e - 4), e):
            c_ = best[s_] + ccost(cl[s_:e])
            if c_ < best[e]: best[e], arg[e] = c_, s_
    seg, e = [], n
    while e > 0: seg.append(cl[arg[e]:e]); e = arg[e]
    chunks += seg[::-1]
def nw(c): return sum(len(u["idx"]) for u in c)
# director fix: "UNTIL YOUR THIN WALL" then a standalone red slam "CRACKS" on f1004
jc = next(j for j in range(len(W)) if low[j] == "cracks"); assert W[jc]["frame_start"] == 1004
k0 = next(k for k, c in enumerate(chunks) if any(j == jc - 4 for u in c for j in u["idx"]))
k1 = next(k for k, c in enumerate(chunks) if any(j == jc for u in c for j in u["idx"]))
pool = [u for c in chunks[k0:k1 + 1] for u in c]
chunks[k0:k1 + 1] = [[u for u in pool if u["idx"][0] < jc], [u for u in pool if u["idx"][0] >= jc]]
SLAM = {jc}
Y_OVR = {907: 1415}                                                # director nudges: chunk first frame -> y px
def ts(fr):                                               # frame -> ASS time, floored to centiseconds so frame fr is hit exactly
    t = (fr - 1) / 30.0; cs = int(math.floor(t * 100 + 1e-6)); return "%d:%02d:%02d.%02d" % (cs // 360000, cs // 6000 % 60, cs // 100 % 60, cs % 100)
out, events = [], []; prev_y = Y
for k, c in enumerate(chunks):
    ix = sum((u["idx"] for u in c), []); col = {j: u["color"] for u in c for j in u["idx"]}
    f0 = W[ix[0]]["frame_start"]; t_end = W[ix[-1]]["end"]
    if k + 1 < len(chunks):
        nxt = sum((u["idx"] for u in chunks[k + 1]), [])[0]; f1 = W[nxt]["frame_start"]
        if W[nxt]["start"] - t_end > 0.5: f1 = min(f1, math.floor((t_end + 0.3) * 30) + 1)
    else: f1 = min(END_F + 1, math.floor((t_end + 0.6) * 30) + 1)
    widths = [PC.getlength(caps(j)) for j in ix]; tot = sum(widths) + SPACE_C * (len(ix) - 1)
    ks = min(1.0, MAXW_C / tot)                           # tiny per-chunk squeeze for the 2 widest chunks
    yc = Y                                                # hero clearance: keep 69 % unless a hero point sits in the band
    if HP:
        pts = [(x_, y_) for f in range(f0, f1) for _, x_, y_ in HP.get(str(f), []) if 540 - tot / 2 - 40 <= x_ <= 540 + tot / 2 + 40]
        def clr(yy): return min([abs(y_ - yy) for _, y_ in pts] or [999])
        fpts = {f: [y_ for _, x_, y_ in HP.get(str(f), []) if 540 - tot / 2 - 40 <= x_ <= 540 + tot / 2 + 40] for f in range(f0, f1)}
        def nconf(yy, c=CLEAR): return sum(1 for f, ys in fpts.items() if any(abs(y_ - yy) < c for y_ in ys))
        if clr(Y) < CLEAR:
            cand = [yy for yy in range(Y_MIN, Y_MAX + 1, 5) if clr(yy) >= CLEAR]
            yc = min(cand, key=lambda yy: abs(yy - (prev_y if prev_y != Y else Y))) if cand else                 min(range(Y_MIN, Y_MAX + 1, 5), key=lambda yy: (nconf(yy, 45), nconf(yy), abs(yy - Y)))
    yc = Y_OVR.get(f0, yc)
    x = 540 - tot / 2; cx = []
    for w_ in widths: cx.append(540 + (x + w_ / 2 - 540) * ks); x += w_ + SPACE_C
    # active-word windows inside the chunk
    starts = [max(f0, W[j]["frame_start"]) for j in ix]; ends = starts[1:] + [f1]
    for n_, j in enumerate(ix):
        txt = caps(j); px = round(cx[n_]); z = 100 * ks
        segs = [(f0, starts[n_], False), (starts[n_], ends[n_], True), (ends[n_], f1, False)]
        for a, b, act in segs:
            if b <= a: continue
            if j in SLAM:                                 # slam: drops in at 145 % and lands hard on 112 % in 70 ms, no bounce
                zs = 112
                pop = (r"\fscx%d\fscy%d\t(0,70,0.6,\fscx%d\fscy%d)" % (zs * 1.45, zs * 1.45, zs, zs)) if (act and a == starts[n_]) else r"\fscx%d\fscy%d" % (zs, zs)
            else:
                pop = (r"\fscx%.1f\fscy%.1f\t(0,50,\fscx%.1f\fscy%.1f)\t(50,160,\fscx%.1f\fscy%.1f)" % (z, z, z * 1.09, z * 1.09, z * 1.04, z * 1.04)) if act else r"\fscx%.1f\fscy%.1f" % (z, z)
            out.append(f"Dialogue: 0,{ts(a)},{ts(b)},Shadow,,0,0,0,,{{\\an5\\pos({px + 4},{yc + 7}){pop}}}{txt}")
            out.append(f"Dialogue: 1,{ts(a)},{ts(b)},Cap,,0,0,0,,{{\\an5\\pos({px},{yc}){pop}\\1c{col[j]}}}{txt}")
    events.append({"f0": f0, "f1": f1, "text": " ".join(caps(j) for j in ix), "w": round(tot * ks), "n": len(ix),
                   "colored": [caps(j) for j in ix if col[j] != WHITE], "y": yc}); prev_y = yc
hdr = f"""[Script Info]
; Reel #5 "How to Invent a Dam" captions, 30 fps frame-accurate to dam_vo.wav. Font {FONTNAME} (fallback Arial Black), fontsdir = captions/fonts
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,{FONTNAME},{FS},&H00FFFFFF,&H00FFFFFF,&H00141414,&H00000000,0,0,0,0,100,100,0,0,1,6,0,5,20,20,0,1
Style: Shadow,{FONTNAME},{FS},&H70000000,&H70000000,&H70000000,&H00000000,0,0,0,0,100,100,0,0,1,9,0,5,20,20,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
hdr = hdr.replace("Style: Shadow", "Style: Shadow")
lines = [l.replace("Shadow,,0,0,0,,{", "Shadow,,0,0,0,,{\\blur9") for l in out]
os.makedirs(CAPD, exist_ok=True)
open(os.path.join(CAPD, "dam_captions.ass"), "w", encoding="utf-8-sig").write(hdr + "\n".join(lines) + "\n")
json.dump(events, open(os.path.join(T, "g5_captions.json"), "w"), indent=0)
nws = [e["n"] for e in events]; durs = [(e["f1"] - e["f0"]) / 30 for e in events]
print("CAP| script fixes", FIXES, "| caps em", EMC)
print("CAP| font", FONTNAME, "FS", FS, "em", EMC, "| y", Y, "| chunks", len(events), "| words/chunk min %d max %d mean %.2f" % (min(nws), max(nws), sum(nws) / len(nws)),
      "| widest %d px | shortest %.2f s | dialogue lines %d" % (max(e["w"] for e in events), min(durs), len(lines)))
print("CAP| moved for hero clearance", [(e["text"], e["f0"], e["y"], "%.1f%%" % (100 * e["y"] / 1920)) for e in events if e["y"] != Y])
print("CAP| single-word chunks", [(e["text"], e["f0"]) for e in events if e["n"] == 1])
print("CAP| coloured", [(c, e["f0"]) for e in events for c in e["colored"]])
for e in events: print("   f%4d-%4d  %s" % (e["f0"], e["f1"] - 1, e["text"]))
