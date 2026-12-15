import json, re, math
SRC = r"D:/3d shorts/_temp/basement_vo/master_whisper/basement_vo.json"
OUT = r"D:/3d shorts/_temp/basement_timestamps.json"
FPS = 30
d = json.load(open(SRC, encoding="utf-8"))
W = [w for s in d["segments"] for w in s["words"]]
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
toks = [norm(w["word"]) for w in W]
fr = lambda t: int(math.floor(t * FPS)) + 1          # Blender frame 1 == 0.000 s

# beat: (id, start phrase, [key nouns in order])
BEATS = [
 ("B01", "if you dig", ["hole", "tornadoes", "pit"]),
 ("B02", "but one rainstorm", ["mud"]),
 ("B03", "so you pour", ["walls"]),
 ("B04", "but theyre so", ["sink"]),
 ("B05", "so you stand", ["feet", "footing"]),
 ("B06", "but wet soil", ["40|forty", "tons"]),
 ("B07", "so you hide", ["rebar", "tar"]),
 ("B08", "but rain still", ["bottom"]),
 ("B09", "so you bury", ["pipe", "gravel", "french"]),
 ("B10", "but the water", ["go"]),
 ("B11", "so you dig", ["pit", "pump", "sump"]),
 ("B12", "but storms kill", ["power", "fills"]),
 ("B13", "so you hook", ["battery"]),
 ("B14", "then you build", ["house"]),
 ("B15", "and a white", ["white", "pipe"]),
 ("B16", "but down here", ["pitch", "noon"]),
 ("B17", "so you hang", ["lamp", "stairs"]),
 ("B18", "and that white", ["pipe", "mistake"]),
 ("B19", "the ground leaks", ["gas", "radon", "cancer"]),
 ("B20", "so a fan", ["fan", "floor", "roof", "vent"]),
 ("B21", "now when a", ["tornado"]),
 ("B22", "add a lumpy", ["couch", "jars", "cat", "lid"]),
 ("B23", "congratulations", ["basement"]),
]

def find_seq(seq, start):
    for i in range(start, len(toks) - len(seq) + 1):
        if all(toks[i + k] == seq[k] for k in range(len(seq))):
            return i
    raise SystemExit(f"phrase not found: {seq}")

def find_tok(alts, start):
    for i in range(start, len(toks)):
        if toks[i] in alts.split("|"):
            return i
    raise SystemExit(f"token not found: {alts}")

starts, cur = [], 0
for b in BEATS:
    i = find_seq(b[1].split(), cur); starts.append(i); cur = i + 1
beats, triggers = [], []
for n, (bid, ph, keys) in enumerate(BEATS):
    i0 = starts[n]; i1 = (starts[n + 1] - 1) if n + 1 < len(BEATS) else len(W) - 1
    c = i0; kk = []
    for k in keys:
        j = find_tok(k, c); c = j + 1
        kk.append({"beat": bid, "noun": W[j]["word"].strip(" ,.!?"), "t": round(W[j]["start"], 3),
                   "frame": fr(W[j]["start"])})
    triggers += kk
    beats.append({"beat": bid, "line": "".join(w["word"] for w in W[i0:i1 + 1]).strip(),
                  "t_start": round(W[i0]["start"], 3), "t_end": round(W[i1]["end"], 3),
                  "frame_start": fr(W[i0]["start"]), "frame_end": fr(W[i1]["end"]), "key_nouns": kk})

dur = 71.995
out = {"audio": r"D:\3d shorts\basement\basement_vo.wav", "fps": FPS, "frame_rule": "frame = floor(t*30)+1",
       "duration_s": dur, "speech_start_s": W[0]["start"], "speech_end_s": W[-1]["end"],
       "word_count": len(W), "wps_speech": round(len(W) / (W[-1]["end"] - W[0]["start"]), 3),
       "words": [{"i": k, "word": w["word"].strip(), "start": round(w["start"], 3), "end": round(w["end"], 3),
                  "frame_start": fr(w["start"]), "frame_end": fr(w["end"]), "prob": round(w.get("probability", 0), 3)}
                 for k, w in enumerate(W)],
       "beats": beats, "triggers": triggers}
json.dump(out, open(OUT, "w", encoding="utf-8"), indent=1)
print(f"words {len(W)} | speech {W[0]['start']:.2f}-{W[-1]['end']:.2f}s | wps {out['wps_speech']} | low-prob words:",
      [(w['word'], round(w['probability'], 2)) for w in W if w.get('probability', 1) < 0.6])
for b in beats:
    print(f"{b['beat']}|{b['t_start']:.2f}-{b['t_end']:.2f}|{b['frame_start']}-{b['frame_end']}|" +
          ", ".join(f"{k['noun']}@{k['frame']}" for k in b["key_nouns"]) + f"|{b['line']}")
