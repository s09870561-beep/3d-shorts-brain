"""Word-level Whisper (medium) timestamps of the mastered dam_vo.wav -> D:/3d shorts/_temp/dam_timestamps.json
frame = floor(t*30)+1 (Blender frame 1 == 0.000 s). Prints the 8-beat frame map."""
import json, re, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = r"D:/3d shorts/_temp/dam_timestamps.json"
FPS = 30
meta = json.load(open(os.path.join(HERE, "master_meta.json")))
W = [w for s in json.load(open(os.path.join(HERE, "master_whisper.json"), encoding="utf-8"))["segments"] for w in s["words"]]
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
T = [norm(w["word"]) for w in W]
fr = lambda t: int(math.floor(t * FPS + 1e-9)) + 1
N = meta["N"]


def seq(phrase, start=0):
    p = phrase.split()
    for i in range(start, len(T) - len(p) + 1):
        if T[i:i + len(p)] == p: return i, i + len(p) - 1
    raise SystemExit("not found: " + phrase)


def span(phrase, start=0):
    a, b = seq(phrase, start)
    return {"text": phrase, "t_start": round(W[a]["start"], 3), "t_end": round(W[b]["end"], 3),
            "frame_start": fr(W[a]["start"]), "frame_end": fr(W[b]["end"]), "i": a}


BEATS = [  # id, name, first phrase, key nouns (build/landing words), set state
    ("B1", "Boulders fail", "drop boulders", ["boulders", "rushing river", "gaps"], "river_valley"),
    ("B2", "Clay seal / lake rises", "pack those gaps", ["wet clay", "calm lake", "wall"], "clay_lake"),
    ("B3", "Overtopping washout", "until it hits", ["rim", "spills over", "washes"], "washout"),
    ("B4", "Stone side-spillway", "rebuild it with", ["stone spillway", "floodwater", "never over"], "spillway"),
    ("B5", "Hydrostatic pressure kills thin wall", "build taller", ["hidden killer", "pressure", "bottom", "cracks"], "pressure_cutaway"),
    ("B6", "Gravity dam (pressure triangle)", "match that pressure", ["triangle", "solid concrete", "thick"], "gravity_dam"),
    ("B7", "Penstock + gate -> jet", "now run a", ["steel pipe", "gate", "roaring jet"], "penstock_jet"),
    ("B8", "Turbine -> generator -> village lights", "aim it at", ["turbine", "generator", "village", "lights up"], "village_payoff"),
]
beats, cur = [], 0
for bid, name, first, keys, state in BEATS:
    s = span(first, cur); kk = []
    for k in keys:
        x = span(k, s["i"]); kk.append({"word": k, "t_start": x["t_start"], "frame_start": x["frame_start"], "frame_end": x["frame_end"]})
    beats.append({"id": bid, "name": name, "state": state, "first_word": s, "key_nouns": kk}); cur = s["i"] + 1
for i, b in enumerate(beats):
    b["frame_start"] = 1 if i == 0 else b["first_word"]["frame_start"]
    b["frame_end"] = beats[i + 1]["first_word"]["frame_start"] - 1 if i + 1 < len(beats) else N
    b["text"] = " ".join(w["word"].strip() for w in W[b["first_word"]["i"]:(beats[i + 1]["first_word"]["i"] if i + 1 < len(beats) else len(W))])
for b in beats: b["first_word"].pop("i", None)

out = {"audio": r"D:\3d shorts\dam\dam_vo.wav", "fps": FPS, "frame_rule": "frame = floor(t*30)+1", "N": N,
       "duration_s": meta["duration_s"], "loudness": {"I_LUFS": meta["I"], "TP_dBTP": meta["TP"], "LRA_LU": meta["LRA"]},
       "tempo": 1.0, "speech_end_s": meta["speech_end_s"], "speech_end_frame": fr(meta["speech_end_s"]), "word_count": len(W),
       "words": [{"i": k, "word": w["word"].strip(), "start": round(w["start"], 3), "end": round(w["end"], 3),
                  "frame_start": fr(w["start"]), "frame_end": fr(w["end"]), "prob": round(w["probability"], 3)} for k, w in enumerate(W)],
       "beats": beats,
       "peach_terms": [{k: v for k, v in span(p).items() if k != "i"} for p in ("stone spillway", "pressure triangle", "steel pipe", "turbine")],
       "stat_yellow": {k: v for k, v in span("massively thick").items() if k != "i"}}
json.dump(out, open(OUT, "w", encoding="utf-8"), indent=1)
lp = [(w["word"].strip(), round(w["probability"], 2)) for w in W if w["probability"] < 0.6]
print(f"words {len(W)} | {len(W)/meta['speech_end_s']:.2f} w/s | last word ends {meta['speech_end_s']:.3f}s = f{fr(meta['speech_end_s'])} | N = {N} | low-prob {lp}")
print("| Beat | Frames | Time (s) | Dur | VO | Key nouns @frame |")
for b in beats:
    t0 = (b["frame_start"] - 1) / FPS; t1 = b["frame_end"] / FPS
    print(f"| {b['id']} {b['name']} | f{b['frame_start']}-{b['frame_end']} | {t0:.2f}-{t1:.2f} | {t1-t0:.2f}s | \"{b['text']}\" | " +
          ", ".join(f"{k['word']}@f{k['frame_start']}" for k in b["key_nouns"]) + " |")
