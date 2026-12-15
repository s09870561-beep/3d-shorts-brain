import sys, os, csv, json
import numpy as np
root = sys.argv[1]; m = os.path.join(root, "measure"); vid = os.path.basename(root)
ps = list(csv.DictReader(open(os.path.join(m, "per_second.csv"))))
pf = list(csv.DictReader(open(os.path.join(m, "per_frame.csv"))))
print("5-s bins: sec | mean colour | luma | luma_sd | p05 | p95 | sat% | CCT K | R-B | vignette(ctr-edge)")
for b in range(0, 71, 5):
    seg = [r for r in pf if b <= float(r["t"]) < b + 5]
    if not seg: break
    f = lambda k: np.mean([float(r[k]) for r in seg])
    print(f"{b:02d}-{b+5:02d} | #{int(f('R')):02X}{int(f('G')):02X}{int(f('B')):02X} | {f('luma'):5.1f} | {f('luma_std'):4.1f} | "
          f"{f('luma_p05'):5.1f} | {f('luma_p95'):5.1f} | {f('sat'):4.1f} | {np.nanmedian([float(r['cct']) for r in seg]):5.0f} | "
          f"{f('R')-f('B'):5.1f} | {f('vignette'):5.1f}")
# narration sync
js = json.load(open(os.path.join(root, vid + ".json")))
words = [w for s in js["segments"] for w in s.get("words", [])]
dur = [w["end"] - w["start"] for w in words]
gaps = [words[i + 1]["start"] - words[i]["end"] for i in range(len(words) - 1)]
sent = [words[0]["start"]] + [words[i + 1]["start"] for i, w in enumerate(words[:-1]) if w["word"].strip()[-1:] in ".,!?"]
moves = list(csv.DictReader(open(os.path.join(m, "moves.csv"))))
starts = [float(x["start"]) for x in moves if x["move"] != "hold" and float(x["start"]) > 0]
near = [min(abs(s - t) for t in sent) for s in starts]
print(f"\nwords={len(words)}  speech {words[0]['start']:.2f}-{words[-1]['end']:.2f}s  words/s={len(words)/(words[-1]['end']-words[0]['start']):.2f}")
print(f"word dur mean={np.mean(dur):.3f}s median={np.median(dur):.3f}s | gap mean={np.mean(gaps):.3f}s max={max(gaps):.2f}s | gaps>0.25s: {sum(g>0.25 for g in gaps)}")
print(f"clauses (split at . , ? !)={len(sent)}  mean clause length={ (words[-1]['end']-words[0]['start'])/len(sent):.2f}s")
print(f"camera move starts={len(starts)}  within 0.3s of a clause start: {sum(n<=0.3 for n in near)} ({sum(n<=0.3 for n in near)/len(starts)*100:.0f}%)  within 0.5s: {sum(n<=0.5 for n in near)/len(starts)*100:.0f}%  median offset={np.median(near):.2f}s")
