import json, re, math
from PIL import ImageFont
d = json.load(open(r"D:\3d shorts\_temp\basement_timestamps.json", encoding="utf-8")); W = d["words"]
END_F = int(__import__("os").environ.get("G7_NFR", 2200)); FS = 96; FONT = ImageFont.truetype(r"D:\3d shorts\_temp\g7\fonts\seguibl.ttf", FS); MAXW = 930
def clean(w): return re.sub(r"^[^\w']+|[^\w']+$", "", w).upper()
PEACH, YEL, CORAL = "&H008AB8F5&", "&H0066E0FF&", "&H006B6BFF&"
TERMS = {(50,): PEACH, (59, 60): YEL, (104, 105): PEACH, (127, 128): PEACH, (229, 230): PEACH, (210, 211): CORAL}
GLUE = {"A", "AN", "THE", "TO", "OF", "IN", "ON", "AT", "AND", "BUT", "SO", "IS", "IT", "YOU", "I", "BY", "FOR", "WITH", "FROM", "THAT", "YOUR", "ITS", "IT'S", "OR", "UP", "OUT", "AS", "THIS", "WHEN"}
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
        word = clean(W[u["idx"][0]]["word"])
        if (word in GLUE or len(u["idx"]) == 1) and len(u["idx"]) + len(nxt["idx"]) <= 2:
            nxt["idx"] = u["idx"] + nxt["idx"]; units.pop(k); changed = True; break
        if k > 0 and not units[k - 1]["color"] and len(units[k - 1]["idx"]) + len(u["idx"]) <= 2:
            units[k - 1]["idx"] += u["idx"]; units.pop(k); changed = True; break
def ts(fr):                                       # frame boundary -> ASS time (floored to centiseconds so the frame is hit exactly)
    t = (fr - 1) / 30.0; cs = int(math.floor(t * 100 + 1e-6)); return "%d:%02d:%02d.%02d" % (cs // 360000, cs // 6000 % 60, cs // 100 % 60, cs % 100)
events, out = [], []
SUPPRESSED = []
for k, u in enumerate(units):
    f0 = ustart(u)
    if k + 1 < len(units):
        f1 = ustart(units[k + 1]); gap_end = math.floor((uend_t(u) + 0.3) * 30) + 1
        if (W[units[k + 1]["idx"][0]]["start"] - uend_t(u)) > 0.5: f1 = min(f1, gap_end)
    else: f1 = min(END_F + 1, math.floor((uend_t(u) + 0.6) * 30) + 1)
    text = " ".join(clean(W[j]["word"]) for j in u["idx"]); w = FONT.getlength(text)
    if text == "40 TONS": SUPPRESSED.append((f0, f1)); continue        # v2: the giant yellow 3D "40 TONS" carries this beat alone
    sc = min(1.0, MAXW / w); col = u["color"]; px = 540; disp = text; lines = 1
    # the 3D peach radon-vent outline runs vertically through screen centre f1829-1846 and is fully faded by f1856 (v2 surgical patch)
    if text == "RADON VENT": px = 270; disp = "RADON" + chr(92) + "NVENT"; w = FONT.getlength("RADON"); lines = 2
    elif text == "NOW" and 1840 <= f0 <= 1850: px = 350
    pop = r"\fscx%d\fscy%d\t(0,33,\fscx%d\fscy%d)\t(33,67,\fscx%d\fscy%d)" % (92 * sc, 92 * sc, 104 * sc, 104 * sc, 100 * sc, 100 * sc) if col else r"\fscx%d\fscy%d" % (100 * sc, 100 * sc)
    shadow = r"{\an5\pos(%d,1043)\bord9\shad0\blur7\1c&H000000&\3c&H000000&\1a&H90&\3a&H90&%s}" % (px, pop)
    main = r"{\an5\pos(%d,1037)\blur0.6%s%s}" % (px, r"\1c" + col if col else "", pop)
    out.append(f"Dialogue: 0,{ts(f0)},{ts(f1)},Cap,,0,0,0,,{shadow}{disp}")
    out.append(f"Dialogue: 1,{ts(f0)},{ts(f1)},Cap,,0,0,0,,{main}{disp}")
    events.append({"f0": f0, "f1": f1, "text": text, "w": round(w * sc), "color": col, "x": px, "lines": lines})
hdr = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Segoe UI Black,%d,&H00FFFFFF,&H00FFFFFF,&H00141414,&H00000000,0,0,0,0,100,100,1,0,1,7,0,5,20,20,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" % FS
open(r"D:\3d shorts\_temp\g7\captions.ass", "w", encoding="utf-8").write(hdr + "\n".join(out) + "\n")
json.dump(events, open(r"D:\3d shorts\_temp\g7\captions.json", "w"), indent=0)
durs = [(e["f1"] - e["f0"]) / 30 for e in events]
print("CAP| units", len(events), "from", len(W), "words | shortest display %.3f s | pairs %d | widest %d px" % (min(durs), sum(1 for e in events if " " in e["text"]), max(e["w"] for e in events)))
print("CAP| accents", [(e["text"], e["f0"]) for e in events if e["color"]])
print("CAP| shortest", sorted([(round((e["f1"] - e["f0"]) / 30, 3), e["text"], e["f0"]) for e in events])[:6])
print("CAP| first 12", [(e["text"], e["f0"], e["f1"]) for e in events[:12]])
print("CAP| suppressed", SUPPRESSED, "| A TORNADO:", [(e["x"], e["w"]) for e in events if e["text"] == "A TORNADO"], "| last caption ends f", events[-1]["f1"] - 1)
