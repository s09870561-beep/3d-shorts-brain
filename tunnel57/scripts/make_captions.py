"""Word-by-word captions for ffmpeg: pop-in scale bounce, yellow keywords.
usage: python make_captions.py <out_filter.txt> <video_height>"""
import json, sys

words = json.load(open(r"D:\3d shorts\audio\vo_words.json", encoding="utf-8"))
out, H = sys.argv[1], int(sys.argv[2])
fs = round(H * 0.042)
bw = max(3, round(fs * 0.12))
font = "C\\:/Windows/Fonts/seguibl.ttf"
KEY = {"1964", "berlin", "wall", "west", "sand", "caves", "nine", "guards", "crawl", "dark", "145", "death", "strip",
       "east", "outhouse", "october", "57", "freedom", "soldiers", "late", "tunnel"}
lines = []
for i, w in enumerate(words):
    t0 = w["s"]
    t1 = words[i + 1]["s"] if i + 1 < len(words) else w["e"] + 0.6
    t1 = min(t1, w["e"] + 0.45)
    raw = w["w"].strip(".,!?…")
    if not raw:
        continue
    txt = (raw[0].upper() + raw[1:]).replace("'", "\u2019").replace(":", "\\:")
    col = "0xFFD23F" if raw.lower() in KEY else "white"
    size = f"{fs}*(1+0.30*max(0\\,1-(t-{t0:.2f})/0.10))"
    lines.append(
        f"drawtext=fontfile='{font}':text='{txt}':fontsize='{size}':fontcolor={col}:borderw={bw}:bordercolor=black@0.95:"
        f"shadowcolor=black@0.55:shadowx=0:shadowy={bw}:x=(w-tw)/2:y=h*0.66-th/2:enable='between(t,{t0:.2f},{t1:.2f})'")
open(out, "w", encoding="utf-8").write(",\n".join(lines))
print(len(lines), "caption words,", sum(1 for w in words if w["w"].strip(".,!?…").lower() in KEY), "highlighted")
