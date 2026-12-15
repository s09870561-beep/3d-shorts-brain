import json, re, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "master_whisper.json")
OUT = r"D:/3d shorts/_temp/cave_timestamps.json"
FPS = 30
meta = json.load(open(os.path.join(HERE, "work", "master_meta_main.json")))
W = [w for s in json.load(open(SRC, encoding="utf-8"))["segments"] for w in s["words"]]
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
T = [norm(w["word"]) for w in W]
fr = lambda t: int(math.floor(t * FPS + 1e-9)) + 1          # Blender frame 1 == 0.000 s


def seq(phrase, start=0):
    p = phrase.split()
    for i in range(start, len(T) - len(p) + 1):
        if T[i:i + len(p)] == p: return i, i + len(p) - 1
    raise SystemExit("not found: " + phrase)


def span(phrase, start=0):
    a, b = seq(phrase, start)
    return {"text": phrase, "t_start": round(W[a]["start"], 3), "t_end": round(W[b]["end"], 3),
            "frame_start": fr(W[a]["start"]), "frame_end": fr(W[b]["end"]), "i": a}


# 7 problem -> fix chains: (id, name, problem phrase, fix phrase, key build nouns)
CHAINS = [
    ("C1", "Collapse", "freezing air cracks the ceiling", "so you pry away", ["stone arch"]),
    ("C2", "Groundwater", "but groundwater still bleeds", "so you chisel", ["drain trench"]),
    ("C3", "Wind", "until freezing wind screams", "so you mortar", ["stone wall", "oak door", "recessed glass"]),
    ("C4", "Cold", "the wind dies", "so you light a fire", ["fire"]),
    ("C5", "Carbon monoxide", "big mistake", "so you bore", ["chimney flue", "intake vent"]),
    ("C6", "Thermal mass", "now 10 feet of bedrock", "turns into a giant", ["10 feet", "thermal battery"]),
    ("C7", "Finish", "lay gravel", "coat the dark stone", ["floorboards", "lime plaster", "wool rug"]),
]
chains, cur = [], 0
for cid, name, prob, fix, keys in CHAINS:
    p = span(prob, cur); f = span(fix, p["i"]); c = f["i"]; kk = []
    for k in keys:
        s = span(k, p["i"]); kk.append({k: s["text"], **{x: s[x] for x in ("t_start", "frame_start", "frame_end")}})
    chains.append({"id": cid, "name": name, "problem": p, "fix": f, "key_nouns": kk}); cur = f["i"] + 1
for i, c in enumerate(chains):                               # chain ends where the next begins
    nxt = chains[i + 1]["problem"]["i"] if i + 1 < len(chains) else seq("outside the blizzard")[0]
    c["frame_end"] = fr(W[nxt - 1]["end"])

peach = [span(p) for p in ("stone arch", "drain trench", "chimney flue", "lime plaster")]
stat = span("10 feet")
k0, _ = seq("kill you"); ctr = (W[k0]["start"] + W[k0 + 1]["end"]) / 2
sil = {"centre_s": round(ctr, 3), "t_start": round(ctr - 0.175, 3), "t_end": round(ctr + 0.175, 3),
       "frame_start": fr(ctr - 0.175), "frame_end_inclusive": fr(ctr + 0.175 - 1e-6),
       "note": "music/ambience/SFX hard-muted in this window; VO only"}
home = W[-1]
out = {"audio": r"D:\3d shorts\cave\cave_vo.wav", "fps": FPS, "frame_rule": "frame = floor(t*30)+1",
       "tempo_ratio": round(meta["r"], 4), "end_of_home_s": round(meta["end_home"], 3),
       "end_of_home_frame": fr(meta["end_home"]), "N": meta["N"], "duration_s": round(meta["N"] / FPS, 4),
       "speech_start_s": W[0]["start"], "word_count": len(W),
       "words": [{"i": k, "word": w["word"].strip(), "start": round(w["start"], 3), "end": round(w["end"], 3),
                  "frame_start": fr(w["start"]), "frame_end": fr(w["end"]), "prob": round(w["probability"], 3)}
                 for k, w in enumerate(W)],
       "chains": chains, "peach_terms": peach, "stat_yellow": stat, "dead_silence_kill_you": sil,
       "payoff": {"outside": span("outside the blizzard"), "inside": span("inside a kettle"),
                  "home_line": span("thats how a cave becomes a home")}}
for d in [out["peach_terms"], [out["stat_yellow"]], out["payoff"].values()] + [[c["problem"], c["fix"]] for c in chains]:
    for s in d: s.pop("i", None)
json.dump(out, open(OUT, "w", encoding="utf-8"), indent=1)

print(f"words {len(W)} | {len(W)/(meta['end_home']-W[0]['start']):.2f} w/s | tempo x{meta['r']:.4f} | 'home.' ends {meta['end_home']:.3f}s "
      f"= frame {fr(meta['end_home'])} | N = {meta['N']} | low-prob: {[(w['word'].strip(), round(w['probability'],2)) for w in W if w['probability'] < 0.6]}")
for c in chains:
    print(f"{c['id']} {c['name']:<15} f{c['problem']['frame_start']}-{c['frame_end']}  fix@f{c['fix']['frame_start']}  " +
          ", ".join(f"{list(k.values())[0]}@f{k['frame_start']}" for k in c["key_nouns"]))
for p in peach: print(f"PEACH {p['text'].upper():<13} f{p['frame_start']}-{p['frame_end']}  ({p['t_start']:.3f}-{p['t_end']:.3f}s)")
print(f"STAT  10 FEET       f{stat['frame_start']}-{stat['frame_end']}  ({stat['t_start']:.3f}-{stat['t_end']:.3f}s)")
print(f"SILENCE 'kill you' centre {ctr:.3f}s -> {sil['t_start']:.3f}-{sil['t_end']:.3f}s = f{sil['frame_start']}-f{sil['frame_end_inclusive']}")
for k, v in out["payoff"].items(): print(f"PAYOFF {k:<9} f{v['frame_start']}-{v['frame_end']}")
