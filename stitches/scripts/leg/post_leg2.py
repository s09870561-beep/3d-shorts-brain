# v2 captions: one word at a time, ONE fixed height (a second one only in UP ranges). Time tags run like a counter. No frame analysis.
import json
R = "D:/3d shorts/stitches/"; W = json.load(open(R + "stitches_timestamps_v2.json", encoding="utf8"))["words"]; N = 816
LOW, HIGH = 1372, 560; UP = []                      # (first, last) frames that use HIGH
RED, YEL, GRN, TEAL, ORG = "FF5A4A", "FFD23C", "7FE07A", "5FE3DA", "FF9A2E"
KEY = {"rip": RED, "open": RED, "healed": GRN, "don't": RED, "hold": YEL, "shut": GRN, "cells": TEAL, "rope": YEL, "collagen": YEL, "strong": GRN, "vitamin": ORG, "c": ORG, "fifty-year-old": YEL, "scurvy": RED, "orange": ORG}
BIG = {"rip", "open", "healed", "shut", "collagen", "strong", "c", "scurvy", "orange"}
ts = lambda f: (lambda cs: f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}")(int(round(((f - 1) / 30 + .002) * 100)))
bgr = lambda c: c[4:6] + c[2:4] + c[:2]; cl = lambda w: w["word"].strip(".,!?")
T = lambda w: "-".join(p[:1].upper() + p[1:] for p in cl(w).split("-"))
GR = []
for w in W:
    if GR and w["frame_start"] - GR[-1][0]["frame_start"] <= 4: GR[-1].append(w)
    else: GR.append([w])
ev = []; SKIP = range(436, 455)                     # "ten percent" is the big <10%
pop = r"\t(0,70,\fscx107\fscy107)\t(70,140,\fscx100\fscy100)"
for i, g in enumerate(GR):
    a = g[0]["frame_start"]; n = GR[i + 1][0]["frame_start"] if i + 1 < len(GR) else N + 1
    if a in SKIP: continue
    b = n if n - g[-1]["frame_end"] <= 6 else g[-1]["frame_end"] + 4
    b = min(b, N + 1); z = 164 if any(cl(w).lower() in BIG for w in g) else 140; y = HIGH if any(p <= a <= q for p, q in UP) else LOW
    t0 = " ".join(T(w) for w in g); t1 = " ".join((r"{\1c&H" + bgr(KEY[cl(w).lower()]) + "&}" + T(w) + r"{\1c&HFFFFFF&}") if cl(w).lower() in KEY else T(w) for w in g)
    ev.append(rf"Dialogue: 4,{ts(a)},{ts(b)},Sh,,0,0,0,,{{\an5\pos(544,{y + 8})\fs{z}\blur10}}{t0}"); ev.append(rf"Dialogue: 5,{ts(a)},{ts(b)},Cap,,0,0,0,,{{\an5\pos(540,{y})\fs{z}{pop}}}{t1}")
def put(a, b, txt, y, z, c, fx):
    ev.append(rf"Dialogue: 6,{ts(a)},{ts(b)},Sh,,0,0,0,,{{\an5\pos(545,{y + 8})\fs{z}\blur11{fx}}}{txt}"); ev.append(rf"Dialogue: 7,{ts(a)},{ts(b)},Cap,,0,0,0,,{{\an5\pos(540,{y})\fs{z}\1c&H{bgr(c)}&{fx}}}{txt}")
def counter(steps, hold, z=138, y=372, arrow=""):
    """steps = [(frame, text)...]; the last one lands with a pop and holds"""
    for (a, t), (b, _) in zip(steps, steps[1:]): put(a, b, arrow + t, y, z, "FFFFFF", "")
    a, t = steps[-1]; put(a, hold, t, y, z, "FFD400", r"\fscx124\fscy124\t(0,110,\fscx100\fscy100)\fad(0,120)")
back = "{\fnSegoe UI Symbol}\u25c0\u25c0{\fnMontserrat ExtraBold} "
fr = lambda a, b, n: [round(a + (b - a) * k / (n - 1)) for k in range(n)]
counter(list(zip(fr(155, 171, 8), ["DAY %d" % d for d in (14, 12, 10, 8, 6, 4, 2, 1)])), 209, arrow=back)
counter(list(zip(fr(390, 409, 8), ["DAY %d" % d for d in (1, 3, 5, 7, 9, 11, 13, 14)])), 433)
counter(list(zip((490, 498, 507), ("MONTH 1", "MONTH 2", "MONTH 3"))), 536)
counter(list(zip(fr(646, 664, 6), ("3 MONTHS", "10 YEARS", "20 YEARS", "30 YEARS", "40 YEARS", "50 YEARS LATER"))), 696, z=118)
pp = r"\fscx5\fscy5\t(0,110,\fscx116\fscy116)\t(110,200,\fscx100\fscy100)\fad(0,110)"; put(436, 480, "<10%", 430, 250, "FFD400", pp)
H = open("D:/3d shorts/dragon/captions/dragon_preview.ass", encoding="utf8").read().split("[Events]")[0]
open(R + "captions/stitches_v2.ass", "w", encoding="utf8").write(H + "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n" + "\n".join(ev) + "\n"); print(len(W), "words", len(GR), "captions", H[-700:])
