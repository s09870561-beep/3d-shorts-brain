"""Score every music track against the video's emotional energy arc, and find the transient of every SFX file."""
import subprocess, glob, os, json
import numpy as np
SR = 22050
A = r"D:\3d shorts\assets\derinkuyu\audio"

def load(path, sr=SR, mono=True):
    cmd = ["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1" if mono else "2", "-ar", str(sr), "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32)

# target arc (0..1 loudness) for 0..69.6 s, from ANIMATION_PLAN beats
T = 70
tgt = np.zeros(T)
for s0, s1, v in [(0, 5, .75), (5, 19, .6), (19, 21, .3), (21, 24, .12), (24, 43, .62), (43, 51, .95), (51, 60, .4),
                  (60, 66, .22), (66, 70, .7)]:
    tgt[s0:s1] = v

def curve(x, sr=SR, n=T, off=0.0):
    seg = x[int(off * sr):int((off + n) * sr)]
    if len(seg) < n * sr * 0.9: return None
    r = np.array([np.sqrt(np.mean(seg[i * sr:(i + 1) * sr] ** 2) + 1e-12) for i in range(n)])
    db = 20 * np.log10(r); db = np.clip(db - db.max() + 30, 0, 30) / 30        # 30 dB window -> 0..1
    return db

res = []
for p in sorted(glob.glob(os.path.join(A, "*.mp3"))):
    x = load(p); dur = len(x) / SR; best = None
    for off in np.arange(0, max(0.5, dur - T), 2.0):                            # best 70 s window inside the track
        c = curve(x, off=off)
        if c is None: continue
        sc = np.corrcoef(c, tgt)[0, 1] - 0.5 * np.mean(np.abs(c - tgt))
        if best is None or sc > best[0]: best = (sc, off, c)
    if best:
        res.append((round(best[0], 3), os.path.basename(p), round(best[1], 1), round(dur, 1),
                    "".join(" .:-=+*#%@"[min(9, int(v * 9.99))] for v in best[2])))
res.sort(reverse=True)
print("TARGET ARC  ", "".join(" .:-=+*#%@"[min(9, int(v * 9.99))] for v in tgt))
for r in res: print(f"{r[0]:6.3f}  {r[1][:44]:44s} from {r[2]:5.1f}s (len {r[3]}s)  {r[4]}")

# SFX: onset (first point reaching 30% of peak) + peak time, duration
on = {}
for p in sorted(glob.glob(os.path.join(A, "sfx", "*"))):
    x = load(p);
    if not len(x): continue
    env = np.abs(x); pk = env.max(); i_on = int(np.argmax(env > 0.3 * pk)); i_pk = int(np.argmax(env))
    on[os.path.basename(p)] = dict(onset=round(float(i_on) / SR, 3), peak=round(float(i_pk) / SR, 3), dur=round(len(x) / SR, 2), peak_db=round(float(20 * np.log10(pk + 1e-9)), 1))
json.dump(on, open(os.path.join(A, "sfx_onsets.json"), "w"), indent=1)
print("\nSFX onsets written:", len(on))
