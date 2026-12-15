"""Gate 7 (cave): single-word Title Case white rounded-bold captions at 52 % height, hard swap on the VO word frames.
Peach (#F5B88A) pop on the 3D callout terms, bold yellow pop on the "10 Feet" stat. -> g7c/captions.ass + captions.json"""
import json, re, math, os
from PIL import ImageFont
T = r"D:\3d shorts\_temp"; OUT = os.path.join(T, "g7c")
d = json.load(open(os.path.join(T, "cave_timestamps.json"), encoding="utf-8")); W = d["words"]; END_F = d["N"]
FS = 92; FONT = ImageFont.truetype(os.path.join(OUT, "fonts", "ARLRDBD.TTF"), FS); MAXW = 900
Y = round(0.52 * 1920)                                                     # 52 % height (998 px)
def clean(w): return re.sub(r"^[^\w']+|[^\w']+$", "", w)
def title(w): w = clean(w); return w[:1].upper() + w[1:].lower() if w else w
PEACH, YEL = "&H008AB8F5&", "&H0000D7FF&"                                  # ASS = &HBBGGRR& -> #F5B88A, #FFD700
TERMS = {(33, 34): PEACH, (56, 57): PEACH, (131, 132): PEACH, (180, 181): PEACH, (152, 153): YEL}
GLUE = {"a", "an", "the", "to", "of", "in", "on", "at", "and", "but", "so", "is", "it", "you", "i", "by", "for", "with", "from", "that", "your",
        "its", "it's", "or", "up", "out", "as", "this", "when"}
units, i = [], 0
while i < len(W):
    term = next((k for k in TERMS if k[0] == i), None)
    if term: units.append({"idx": list(term), "color": TERMS[term]}); i += len(term); continue
    units.append({"idx": [i], "color": None}); i += 1
def ustart(u): return W[u["idx"][0]]["frame_start"]
def uend_t(u): return W[u["idx"][-1]]["end"]
changed = True
while changed:                                   # pair units that would show < 0.14 s (hard-swap display time)
    changed = False
    for k, u in enumerate(units[:-1]):
        nxt = units[k + 1]; dur = (ustart(nxt) - ustart(u)) / 30.0
        if dur >= 0.14 or u["color"]: continue
        if nxt["color"]:
            if k > 0 and not units[k - 1]["color"] and len(units[k - 1]["idx"]) + len(u["idx"]) <= 2:
                units[k - 1]["idx"] += u["idx"]; units.pop(k); changed = True; break
            continue
        word = clean(W[u["idx"][0]]["word"]).lower()
        if (word in GLUE or len(u["idx"]) == 1) and len(u["idx"]) + len(nxt["idx"]) <= 2:
            nxt["idx"] = u["idx"] + nxt["idx"]; units.pop(k); changed = True; break
        if k > 0 and not units[k - 1]["color"] and len(units[k - 1]["idx"]) + len(u["idx"]) <= 2:
            units[k - 1]["idx"] += u["idx"]; units.pop(k); changed = True; break
def ts(fr):                                       # frame boundary -> ASS time (floored to centiseconds so the frame is hit exactly)
    t = (fr - 1) / 30.0; cs = int(math.floor(t * 100 + 1e-6)); return "%d:%02d:%02d.%02d" % (cs // 360000, cs // 6000 % 60, cs // 100 % 60, cs % 100)
OVR = json.load(open(os.path.join(OUT, "caption_overrides.json"))) if os.path.exists(os.path.join(OUT, "caption_overrides.json")) else {}
events, out = [], []
for k, u in enumerate(units):
    f0 = ustart(u)
    if k + 1 < len(units):
        f1 = ustart(units[k + 1]); gap_end = math.floor((uend_t(u) + 0.3) * 30) + 1
        if (W[units[k + 1]["idx"][0]]["start"] - uend_t(u)) > 0.5: f1 = min(f1, gap_end)
    else: f1 = min(END_F + 1, math.floor((uend_t(u) + 0.6) * 30) + 1)
    text = " ".join(title(W[j]["word"]) for j in u["idx"]); w = FONT.getlength(text)
    ov = OVR.get(str(f0), {})
    if ov.get("suppress"): continue
    sc = min(1.0, MAXW / w) * ov.get("scale", 1.0); col = u["color"]; px = ov.get("x", 540); py = ov.get("y", Y)
    pop = r"\fscx%d\fscy%d\t(0,33,\fscx%d\fscy%d)\t(33,67,\fscx%d\fscy%d)" % (90 * sc, 90 * sc, 106 * sc, 106 * sc, 100 * sc, 100 * sc) if col else r"\fscx%d\fscy%d" % (100 * sc, 100 * sc)
    shadow = r"{\an5\pos(%d,%d)\bord14\shad0\blur10\1c&H000000&\3c&H000000&\1a&H50&\3a&H50&%s}" % (px, py + 6, pop)   # stronger soft halo: readable on fire/plaster
    main = r"{\an5\pos(%d,%d)\blur0.6%s%s}" % (px, py, r"\1c" + col if col else "", pop)
    out.append(f"Dialogue: 0,{ts(f0)},{ts(f1)},Cap,,0,0,0,,{shadow}{text}")
    out.append(f"Dialogue: 1,{ts(f0)},{ts(f1)},Cap,,0,0,0,,{main}{text}")
    events.append({"f0": f0, "f1": f1, "text": text, "w": round(w * sc), "h": round(FS * 1.05 * sc), "color": col, "x": px, "y": py})
hdr = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Arial Rounded MT Bold,%d,&H00FFFFFF,&H00FFFFFF,&H00161616,&H00000000,0,0,0,0,100,100,1,0,1,7,0,5,20,20,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" % FS
open(os.path.join(OUT, "captions.ass"), "w", encoding="utf-8").write(hdr + "\n".join(out) + "\n")
json.dump(events, open(os.path.join(OUT, "captions.json"), "w"), indent=0)
durs = [(e["f1"] - e["f0"]) / 30 for e in events]
print("CAP| units", len(events), "from", len(W), "words | shortest display %.3f s | pairs %d | widest %d px | y %d" % (min(durs), sum(1 for e in events if " " in e["text"]), max(e["w"] for e in events), Y))
print("CAP| accents", [(e["text"], e["f0"]) for e in events if e["color"]])
print("CAP| shortest", sorted([(round((e["f1"] - e["f0"]) / 30, 3), e["text"], e["f0"]) for e in events])[:6])
print("CAP| first 14", [(e["text"], e["f0"], e["f1"]) for e in events[:14]])
print("CAP| last caption", events[-1]["text"], "ends f", events[-1]["f1"] - 1)
