"""Build the ffmpeg drawtext filter for the final edit: big captions (2-3 words, keyword yellow, pop-in)
+ graphic callouts (145 m counter, date, 57 / PEOPLE ESCAPED, TUNNEL 57). usage: python make_overlays.py <out> <H>"""
import json, sys
words = json.load(open(r"D:\3d shorts\audio\vo_words.json", encoding="utf-8"))
D = json.load(open(r"D:\3d shorts\tunnel57\scripts\overlay_data.json"))
out, H = sys.argv[1], int(sys.argv[2])
OFF = 82 / 30.0                                   # cold-open hook length
HOOKW = json.load(open(r"D:/3d shorts/audio/VO_hook_v2_words.json", encoding="utf-8"))
CUE = {k: v + OFF for k, v in D["cues"].items()}
END = OFF + D["end_frame"] / 30.0
LOOP = OFF + (D["loop_cut"] - 1) / 30.0
FONT = "C\\:/Windows/Fonts/seguibl.ttf"
YEL, WHITE = "0xFFD23F", "white"
KEY = {"1964", "berlin", "wall", "west", "sand", "caves", "nine", "meters", "guards", "crawl", "dark", "145", "death", "strip",
       "east", "outhouse", "october", "57", "freedom", "soldiers", "late", "tunnel", "trapped", "family", "escaped", "hole", "people"}

def dt(text, t0, t1, size, color, y, pop=0.30, border=0.12):
    size = min(size, int((H * 9 / 16) * 0.86 / (0.70 * max(1, len(text)) * (1 + pop))))   # always fits the frame width
    bw = max(3, round(size * border))
    sz = f"{size}*(1+{pop}*max(0\\,1-(t-{t0:.3f})/0.10))" if pop else str(size)
    text = text.replace("'", "\u2019").replace(":", "\\:").replace("%", "\\%")
    return (f"drawtext=fontfile='{FONT}':text='{text}':fontsize='{sz}':fontcolor={color}:borderw={bw}:bordercolor=black@0.95:"
            f"shadowcolor=black@0.55:shadowx=0:shadowy={bw}:x=(w-tw)/2:y={y}-th/2:enable='between(t,{t0:.3f},{t1:.3f})'")

L = []
# ---------- captions: chunk 2-3 words on fast lines
fs = round(H * 0.063)
chunks, cur = [], []
words = [dict(x) for x in HOOKW] + [dict(x, s=x["s"] + OFF, e=x["e"] + OFF) for x in words]
for i, w in enumerate(words):
    raw = w["w"].strip(".,!?…")
    if not raw: continue
    if cur:
        gap = w["s"] - cur[-1]["e"]
        txt_len = sum(len(x["w"]) for x in cur) + len(raw)
        ends_sentence = cur[-1]["w"].rstrip()[-1:] in ".!?"
        if gap > 0.12 or len(cur) >= 3 or txt_len > 13 or ends_sentence:
            chunks.append(cur); cur = []
    cur.append(w)
if cur: chunks.append(cur)
for i, ch in enumerate(chunks):
    t0 = ch[0]["s"]
    t1 = chunks[i + 1][0]["s"] if i + 1 < len(chunks) else ch[-1]["e"] + 0.5
    t1 = min(t1, ch[-1]["e"] + 0.45)
    if t0 >= END: continue
    t1 = min(t1, END)
    toks = [x["w"].strip(".,!?…") for x in ch]
    low = " ".join(toks).lower()
    # don't duplicate words that a hero graphic is already showing
    if "1964" in low and (t0 < OFF + 3.0 or abs(t0 - CUE["night"]) < 1.5): continue
    if "57" in low and (CUE["f57"] - 0.3 <= t0 <= CUE["second"] or t0 >= CUE["tunnel"] - 0.6): continue
    if "october" in low or "third" in low: continue
    hot = any(t.lower() in KEY for t in toks)
    text = " ".join(toks).upper()
    size = fs if len(text) <= 11 else round(fs * 11.5 / len(text))
    L.append(dt(text, t0, t1, size, YEL if hot else WHITE, "h*0.66"))
# ---------- 145 m counter (big, top third)
cnt = {int(k): v for k, v in D["counter"].items()}
fa, fb = min(cnt), max(cnt)
prev, start = None, None
items = []
for f in range(fa, fb + 1):
    v = cnt[f]
    if v != prev:
        if prev is not None: items.append((prev, start, f))
        prev, start = v, f
items.append((prev, start, fb + 1))
items[-1] = (145, items[-1][1], fb + 1 + 30)            # hold 145 m for 1 s
for v, f0, f1 in items:
    L.append(dt(f"{v} m", OFF + (f0 - 1) / 30, OFF + (f1 - 1) / 30, round(H * 0.095), YEL, "h*0.17", pop=0.12 if v == 145 else 0))
L.append(dt("TUNNEL LENGTH", OFF + (fa - 1) / 30, OFF + (fb + 30) / 30, round(H * 0.026), WHITE, "h*0.105", pop=0))
# ---------- callouts
L.append(dt("WEST BERLIN", CUE["west"] - 0.1, CUE["breakin"] + 0.3, round(H * 0.042), WHITE, "h*0.12"))
L.append(dt("EAST BERLIN", CUE["wall"] + 0.3, CUE["west"] - 0.15, round(H * 0.042), WHITE, "h*0.12"))
L.append(dt("3 OCTOBER 1964", CUE["night"] - 0.05, CUE["step"] + 0.2, round(H * 0.05), WHITE, "h*0.16"))
L.append(dt("57", CUE["f57"] - 0.05, CUE["second"] - 0.1, round(H * 0.17), YEL, "h*0.17", pop=0.35))
L.append(dt("PEOPLE ESCAPED", CUE["f57"] + 0.15, CUE["second"] - 0.1, round(H * 0.045), WHITE, "h*0.27"))
L.append(dt("TUNNEL 57", CUE["tunnel"] - 0.05, LOOP, round(H * 0.11), YEL, "h*0.2", pop=0.35))
open(out, "w", encoding="utf-8").write(",\n".join(L))
print(len(chunks), "caption chunks;", len(L), "drawtext layers")
