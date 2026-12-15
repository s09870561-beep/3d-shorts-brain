"""Post: frame remap (freeze + VHS rewind + black), grade/flash filters, HUD + captions -> ffmpeg filter script.
usage: python make_post.py <frames_dir> <prefix> <H> <out_dir>
writes <out_dir>/frames.txt (concat list) and <out_dir>/post_filter.txt"""
import json, sys, os
FR_DIR, PREFIX, H, OUT = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
W = H * 9 // 16
FPS = 30
CUE = json.load(open(r"D:\3d shorts\elevator\vo\cue_times_v2.json"))
WORDS = json.load(open(r"D:\3d shorts\elevator\vo\vo_words_v2.json", encoding="utf-8"))
# transcription fixes: "rock it" -> "rocket"
_fx = []
for w in WORDS:
    if _fx and _fx[-1]["w"].lower().strip(".,") == "rock" and w["w"].lower().strip(".,") == "it":
        _fx[-1] = dict(_fx[-1], w="rocket", e=w["e"]); continue
    _fx.append(dict(w))
WORDS = _fx
CLK = {int(k): v for k, v in json.load(open(r"D:\3d shorts\elevator\vo\fall_clock.json"))["clock"].items()}
def F(sec): return 1 + round(sec * FPS)
def C(n, off=0.0): return F(CUE[n] + off)
def T(f): return (f - 1) / FPS
END = F(CUE["end"])
BONK, OVER, CEIL = C("bonk"), C("over"), C("ceiling")

# ---------------- frame remap: output frame -> source frame (or BLACK)
src = {}
for f in range(1, END + 1):
    src[f] = f
for f in range(BONK, BONK + 4): src[f] = BONK                       # freeze on the BONK
rw = list(range(BONK - 2, 1, -9))                                       # fast rewind back to frame 1
for i, f in enumerate(range(BONK + 4, 100)): src[f] = rw[min(i, len(rw) - 1)]
for f in range(OVER, OVER + 7): src[f] = "BLACK"
os.makedirs(OUT, exist_ok=True)
black = os.path.join(OUT, "black.png")
first = os.path.join(FR_DIR, f"{PREFIX}0001.png")
import subprocess
wh = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", first],
                    capture_output=True, text=True).stdout.strip().split(",")
os.system(f'ffmpeg -v error -y -f lavfi -i color=c=black:s={wh[0]}x{wh[1]} -frames:v 1 -pix_fmt rgb24 "{black}"')
with open(os.path.join(OUT, "frames.txt"), "w") as fh:
    for f in range(1, END + 1):
        p = black if src[f] == "BLACK" else os.path.join(FR_DIR, f"{PREFIX}{src[f]:04d}.png")
        fh.write(f"file '{p}'\nduration {1 / FPS:.6f}\n")
    fh.write(f"file '{p}'\n")

# ---------------- filters
FONT = "C\\:/Windows/Fonts/seguibl.ttf"
SYM = "C\\:/Windows/Fonts/seguisym.ttf"
MONO = "C\\:/Windows/Fonts/consolab.ttf"
TYPE = "C\\:/Windows/Fonts/courbd.ttf"
RED, BLUE, LIME, WHITE, YEL = "0xFF3B30", "0x2EA8FF", "0x7CFF4F", "white", "0xFFD23F"
def en(f0, f1): return f"enable='between(n,{f0 - 1},{f1 - 1})'"
def dt(text, f0, f1, size, color, y, pop=0.30, font=FONT, border=0.12, x="(w-tw)/2"):
    bw = max(2, round(size * border)); t0 = T(f0)
    sz = f"{size}*(1+{pop}*max(0\\,1-(t-{t0:.3f})/0.10))" if pop else str(size)
    text = text.replace("'", "\u2019").replace(":", "\\:").replace("%", "\\%")
    return (f"drawtext=fontfile='{font}':text='{text}':fontsize='{sz}':fontcolor={color}:borderw={bw}:bordercolor=black@0.95:"
            f"shadowcolor=black@0.5:shadowx=0:shadowy={bw}:x={x}:y={y}-th/2:{en(f0, f1)}")
L = [f"scale={W}:{H}:flags=lanczos,setsar=1"]
# grade: S8 calmer blue, 1945 sepia + grain + vignette, warm back on "lives"
L.append(f"colorbalance=bs=0.10:bm=0.05:rs=-0.05:{en(659, 800)}")
L.append(f"colorchannelmixer=.393:.769:.189:0:.349:.686:.168:0:.272:.534:.131:{en(922, C('lives') - 1)}")
L.append(f"noise=alls=18:allf=t:{en(922, C('lives') - 1)}")
L.append(f"vignette=PI/4:{en(922, 1217)}")
# flashes
for f in (BONK, CEIL, C("brakes")):
    L.append(f"drawbox=x=0:y=0:w=iw:h=ih:color=white@0.85:t=fill:{en(f, f + 1)}")
L.append(f"drawbox=x=0:y=0:w=iw:h=ih:color=white@0.5:t=fill:{en(C('snapped'), C('snapped'))}")
# VHS rewind look on the remapped section
L.append(f"noise=alls=40:allf=t:{en(BONK + 4, 99)}")
L.append(f"drawbox=x=0:y=ih*0.62:w=iw:h=ih*0.04:color=white@0.25:t=fill:{en(BONK + 4, 99)}")
L.append(dt("\u25c0\u25c0", BONK + 4, 99, round(H * 0.06), WHITE, "h*0.08", pop=0, font=SYM, x="w*0.08"))
SPLIT = len(L)   # car-crash inset is overlaid here (above the grade, below all text)
# ---------------- HUD: fall timer + speed (from the physics clock)
t0h = C("two_half")
last = None; start = None; segs = []
for f in range(t0h, OVER):
    c = CLK.get(f)
    if not c: continue
    s = f"{c['remain']:.2f}"
    if s != last:
        if last: segs.append((last, start, f - 1))
        last, start = s, f
segs.append((last, start, OVER - 1))
for s, a, b in segs:
    L.append(dt(s, a, b, round(H * 0.075), RED, "h*0.085", pop=0.25 if a == t0h else 0, font=MONO))
for k in range(3):                                                   # 0.00 flashes after the black
    a = OVER + 7 + k * 8
    L.append(dt("0.00", a, a + 4, round(H * 0.075), RED, "h*0.085", pop=0, font=MONO))
last = None; segs = []
for f in range(t0h, OVER):
    c = CLK.get(f)
    if not c: continue
    s = f"{int(round(c['mph']))} MPH"
    if s != last:
        if last: segs.append((last, start, f - 1))
        last, start = s, f
segs.append((last, start, OVER - 1))
for s, a, b in segs:
    L.append(dt(s, a, b, round(H * 0.032), WHITE, "h*0.135", pop=0, font=FONT))
# ---------------- callouts
L.append(dt("54 MPH", C("m54"), C("crash") - 2, round(H * 0.085), RED, "h*0.30"))
L.append(dt("\u25bc", C("bestjump"), C("m47") - 1, round(H * 0.16), RED, "h*0.30", pop=0.2, font=SYM, x="w*0.18"))
L.append(dt("54", C("bestjump"), C("m47") - 1, round(H * 0.10), RED, "h*0.42", pop=0.2, x="w*0.12"))
L.append(dt("\u25b2", C("seven"), 416, round(H * 0.045), BLUE, "h*0.33", pop=0.3, font=SYM, x="w*0.72"))
L.append(dt("7", C("seven"), 416, round(H * 0.04), BLUE, "h*0.39", pop=0.3, x="w*0.735"))
L.append(dt("\u25bc", C("m47"), 416, round(H * 0.15), RED, "h*0.30", pop=0, font=SYM, x="w*0.18"))
L.append(dt("47", C("m47"), 416, round(H * 0.10), RED, "h*0.42", pop=0.35, x="w*0.12"))
L.append(dt("LIE FLAT", C("lie"), C("relax") - 1, round(H * 0.06), LIME, "h*0.20", font=FONT, x="(w-tw)/2-h*0.025"))
L.append(dt("\u2714", C("lie") + 3, C("relax") - 1, round(H * 0.06), LIME, "h*0.20", font=SYM, x="w*0.5+h*0.115"))
fe, fe8 = C("elevators") + 8, C("eight")
step = (fe8 - fe) / 8
for i in range(8):
    a = round(fe + i * step); b = round(fe + (i + 1) * step) - 1 if i < 7 else C("brakes") - 1
    L.append(dt(f"{i + 1}", a, b, round(H * 0.10), "0x00E5FF", "h*0.17", pop=0.25))
L.append(dt("CABLES", fe, C("brakes") - 1, round(H * 0.032), WHITE, "h*0.24", pop=0))
L.append(dt("BRAKES", C("brakes"), C("rails") + 20, round(H * 0.07), YEL, "h*0.20"))
L.append(dt("1945", C("y1945"), C("bomber") + 25, round(H * 0.10), "0xF2E6C9", "h*0.18", font=TYPE, pop=0.1))
L.append(dt("75 FLOORS", C("f75"), C("lives") - 1, round(H * 0.08), WHITE, "h*0.20"))
L.append(dt("WORLD RECORD · 75 FLOORS", C("lives"), 1217, round(H * 0.034), YEL, "h*0.27", pop=0.2))
# ---------------- captions: 1-3 word chunks, keywords coloured, lower third
KEY = {"54": RED, "47": RED, "seven": BLUE, "ceiling": YEL, "lie": LIME, "flat": LIME, "eight": "0x00E5FF",
       "1945": YEL, "75": YEL, "lives": YEL, "jump": YEL, "jump.": YEL, "weightless": YEL, "over": RED}
SKIP_RANGES = [(C("y1945"), C("bomber") + 5), (C("f75") - 2, C("f75") + 20), (C("lie") - 2, C("lie") + 20)]
chunks, cur = [], []
for w in WORDS:
    raw = w["w"].strip(".,!?\u2026")
    if not raw: continue
    if cur:
        gap = w["s"] - cur[-1]["e"]
        txt_len = sum(len(x["w"]) for x in cur) + len(raw)
        if gap > 0.12 or len(cur) >= 3 or txt_len > 13 or cur[-1]["w"].rstrip()[-1:] in ".!?,":
            chunks.append(cur); cur = []
    cur.append(w)
if cur: chunks.append(cur)
fs = round(H * 0.058)
for i, ch in enumerate(chunks):
    a = F(ch[0]["s"]); b = F(chunks[i + 1][0]["s"]) - 1 if i + 1 < len(chunks) else F(ch[-1]["e"] + 0.4)
    b = min(b, F(ch[-1]["e"] + 0.45))
    if any(x0 <= a <= x1 for x0, x1 in SKIP_RANGES): continue
    toks = [x["w"].strip(".,!?\u2026") for x in ch]
    col = next((KEY[t.lower()] for t in toks if t.lower() in KEY), WHITE)
    text = " ".join(toks).upper()
    size = fs if len(text) <= 11 else round(fs * 11.5 / len(text))
    L.append(dt(text, a, b, size, col, "h*0.70"))
import subprocess as _sp
_sp.run([sys.executable, r"D:\3d shorts\elevator\scripts\make_inset.py", str(H), os.path.join(OUT, "inset.mov")], check=True)
_ins = json.load(open(os.path.join(OUT, "inset.mov.json")))
graph = (f"movie=inset.mov,setpts=PTS+{T(_ins['start']):.4f}/TB[ins];\n[in]" + ",\n".join(L[:SPLIT]) + "[pre];\n"
         f"[pre][ins]overlay=x=(W-w)/2:y=H*0.30-h/2:eof_action=pass:enable='between(n,{_ins['start'] - 1},{_ins['end'] - 1})',\n"
         + ",\n".join(L[SPLIT:]) + "[out]")
open(os.path.join(OUT, "post_filter.txt"), "w", encoding="utf-8").write(graph)
print("frames:", END, "| filter layers:", len(L), "| caption chunks:", len(chunks))
