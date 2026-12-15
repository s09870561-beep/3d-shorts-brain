"""Final word timestamps without re-running ASR: map each take's Whisper word times through the
pause-cut map (build_report.json), then align to the SCRIPT words (correct spelling for captions).
Outputs: ../vo/vo_words.json  ../vo/VO_derinkuyu_words.srt  (one word per cue, like the reference captions)"""
import json, re, difflib, bisect
W = r"D:\3d shorts\derinkuyu\vo_work"; OUT = r"D:\3d shorts\derinkuyu\vo"; SR = 44100
R = json.load(open(f"{W}\\build_report.json"))
SCRIPT = {"hook": "A_hook", "main": "B_main", "ending": "C_ending"}
FIX = {"Deh-rin-koo-YOO.": "Derinkuyu."}            # caption spelling of the pronunciation respelling

def remap(t, tmap, is_end):
    s = t * SR
    for sa, sb, pos in tmap:
        if sa <= s <= sb: return (pos + (s - sa)) / SR
    # inside a removed stretch of silence: snap to the edge of the kept audio
    if is_end:
        prev = [m for m in tmap if m[1] <= s]
        return (prev[-1][2] + prev[-1][1] - prev[-1][0]) / SR if prev else 0.0
    nxt = [m for m in tmap if m[0] >= s]
    return nxt[0][2] / SR if nxt else (tmap[-1][2] + tmap[-1][1] - tmap[-1][0]) / SR

norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
out = []
for part in ("hook", "main", "ending"):
    tm, off, tempo = R[part]["tmap"], R["part_offsets_s"][part], R["part_tempo"][part]
    ws = [w for s in json.load(open(f"{W}\\{part}.json"))["segments"] for w in s["words"]]
    timed = [(w["word"].strip(), off + remap(w["start"], tm, False) / tempo, off + remap(w["end"], tm, True) / tempo) for w in ws]
    script = open(rf"D:\3d shorts\derinkuyu\vo_parts\{SCRIPT[part]}.txt", encoding="utf-8-sig").read().split()
    a = [norm(w) for w, _, _ in timed]; b = [norm(w) for w in script]
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == "equal":
            for k in range(j2 - j1): out.append([script[j1 + k], timed[i1 + k][1], timed[i1 + k][2]])
        else:   # e.g. "50" -> "fifty", "20,000" -> "twenty thousand": spread script words over the whisper span
            if i2 > i1: t0, t1 = timed[i1][1], timed[i2 - 1][2]
            else: t0 = t1 = out[-1][2] if out else off
            n = max(1, j2 - j1)
            for k in range(j2 - j1):
                out.append([script[j1 + k], t0 + (t1 - t0) * k / n, t0 + (t1 - t0) * (k + 1) / n])
            if j2 == j1: print(f"  [{part}] spoken but not in script: {' '.join(w for w,_,_ in timed[i1:i2])}")
for w in out: w[0] = FIX.get(w[0], w[0])
# monotonic clean-up
for i in range(1, len(out)):
    out[i][1] = max(out[i][1], out[i - 1][1] + 0.02); out[i][2] = max(out[i][2], out[i][1] + 0.05)
json.dump([dict(word=w, start=round(s, 3), end=round(e, 3)) for w, s, e in out], open(f"{OUT}\\vo_words.json", "w"), indent=0)
def ts(t): h, r = divmod(t, 3600); m, s = divmod(r, 60); return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s % 1) * 1000)):03d}"
with open(f"{OUT}\\VO_derinkuyu_words.srt", "w", encoding="utf8") as fh:
    for i, (w, s, e) in enumerate(out):
        nxt = out[i + 1][1] if i + 1 < len(out) else e + 0.4
        fh.write(f"{i+1}\n{ts(s)} --> {ts(nxt)}\n{re.sub(r'[.,!?]$', '', w).title()}\n\n")   # caption holds until next word
print(f"words {len(out)} | first {out[0][1]:.2f}s | last end {out[-1][2]:.2f}s | {len(out)/(out[-1][2]-out[0][1]):.2f} w/s")
for k in (0, 1, 22, 23, 60, 120, 196, 197, len(out) - 1): print(k, out[k][0], round(out[k][1], 2), round(out[k][2], 2))
