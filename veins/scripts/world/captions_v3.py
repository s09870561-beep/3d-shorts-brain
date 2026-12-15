# captions_v3.py : one word at a time, Title Case, white Montserrat ExtraBold with soft shadow; story words colour-coded.
# Height per shot so the caption never covers the action (checked on the v3 animatic): Y[] ranges below.
import json, os
R = "D:/3d shorts/veins/"; W = json.load(open(R + "veins_timestamps.json"))["words"]; os.makedirs(R + "captions", exist_ok=True)
ts = lambda f: (lambda cs: f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}")(int(round(((f - 1) / 30 + .002) * 100)))
RED, PUR, GRN, YEL, EGG, GLD = "FF4B3E", "B983FF", "7FE07A", "FFD23C", "8EE6DA", "FFC845"
KEY = {"through": RED, "bruise": PUR, "back": RED, "leaks": RED, "race": YEL, "platelets": GLD, "shut": GRN, "classic": YEL,
       "bend": YEL, "tears": RED, "bleeds": RED, "straight": GRN, "press": GRN, "eats": YEL,
       "red": RED, "purple": PUR, "green": GRN, "yellow": YEL, "robin's": EGG, "blue": EGG}
BIG = {"through", "race", "shut", "tears", "press", "red", "purple", "green", "yellow", "blue"}
# caption centre height (px of 1920) by frame range; default 70 % (lower skin), raised where the action sits low
Y = [(1, 82, 1350), (83, 171, 1420), (172, 263, 1380), (264, 333, 1400), (334, 421, 1430), (422, 518, 1450),
     (519, 632, 1440), (633, 739, 1420), (740, 832, 1460), (833, 890, 1440), (891, 973, 1500), (974, 1020, 1400),
     (1021, 1076, 470)]
def yat(f):
    for a, b, y in Y:
        if a <= f <= b: return y
    return 1344
cl = lambda w: w["word"].strip(".,!?")
T = lambda w: (lambda t: t[:1].upper() + t[1:])(cl(w))
GR = []
for w in W:                                    # very short words share the screen with the next one
    if GR and w["frame_start"] - GR[-1][0]["frame_start"] <= 4: GR[-1].append(w)
    else: GR.append([w])
bgr = lambda c: c[4:6] + c[2:4] + c[:2]
ev = []
for i, g in enumerate(GR):
    a = g[0]["frame_start"]; n = GR[i + 1][0]["frame_start"] if i + 1 < len(GR) else 1075
    b = n if n - g[-1]["frame_end"] <= 6 else g[-1]["frame_end"] + 4
    txt0 = " ".join(T(w) for w in g)
    txt1 = " ".join((r"{\1c&H" + bgr(KEY[cl(w).lower()]) + "&}" + T(w) + r"{\1c&HFFFFFF&}") if cl(w).lower() in KEY else T(w) for w in g)
    z = 150 if any(cl(w).lower() in BIG for w in g) else 128
    y = yat(a)
    pop = r"\t(0,80,\fscx108\fscy108)\t(80,160,\fscx100\fscy100)"
    ev.append(rf"Dialogue: 4,{ts(a)},{ts(b)},Sh,,0,0,0,,{{\an5\pos(544,{y + 8})\fs{z}\blur10}}{txt0}")
    ev.append(rf"Dialogue: 5,{ts(a)},{ts(b)},Cap,,0,0,0,,{{\an5\pos(540,{y})\fs{z}{pop}}}{txt1}")
H = open("D:/3d shorts/dragon/captions/dragon_preview.ass", encoding="utf8").read().split("[Events]")[0]
H += "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
open(R + "captions/veins_v3.ass", "w", encoding="utf8").write(H + "\n".join(ev) + "\n")
print(len(W), "words", len(GR), "captions")
