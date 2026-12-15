"""Gate 6 render manager (detached, resumable): 20-frame animation chunks, auto-retry, per-frame fallback,
waits while any OTHER Blender is running (GUI + render would overflow the 4 GB GPU). Log: logs/g6.log
python g6_render.py   (re-run any time: finished frames are skipped)"""
import os, subprocess, time, datetime
B = r"D:/blender/blender-5.2.4-windows-x64/blender.exe"; BLEND = r"D:/3d shorts/dam/dam.blend"
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = r"D:/3d shorts/dam/render/final"; LOG = os.path.join(HERE, "logs", "g6.log")
N, CH = 1560, 20
os.makedirs(OUT, exist_ok=True)
def log(m):
    with open(LOG, "a") as f: f.write(f"[{datetime.datetime.now():%Y-%m-%d %H:%M:%S}] {m}\n")
def png(f): return os.path.join(OUT, "dam_%04d.png" % f)
def done(f): return os.path.exists(png(f)) and os.path.getsize(png(f)) > 0
def blender_running():
    o = subprocess.run(["tasklist", "/FI", "IMAGENAME eq blender.exe"], capture_output=True, text=True).stdout
    return "blender.exe" in o
def run(s, e, tag):
    for f in range(s, e + 1):                                   # drop placeholders of crashed frames
        if os.path.exists(png(f)) and os.path.getsize(png(f)) == 0: os.remove(png(f))
    waited = 0
    while blender_running():
        if waited % 600 == 0: log(f"waiting: another Blender is running (close the GUI to continue)")
        time.sleep(30); waited += 30
    t = time.time()
    p = subprocess.run([B, "-b", "--factory-startup", BLEND, "--python", os.path.join(HERE, "dm_final.py"), "--", OUT, str(s), str(e)],
                       capture_output=True, text=True, cwd=HERE)
    n = p.stdout.count("FINAL f")
    log(f"{tag} {s}-{e} rc={p.returncode} frames={n} {time.time() - t:.0f}s")
    if p.returncode != 0:
        tail = [l for l in (p.stdout + p.stderr).splitlines() if "rror" in l or "EXCEPTION" in l][-3:]
        for l in tail: log("   " + l.strip())
log("=== Gate 6 manager start ===")
t0 = time.time()
for s in range(1, N + 1, CH):
    e = min(N, s + CH - 1)
    for attempt in range(3):
        miss = [f for f in range(s, e + 1) if not done(f)]
        if not miss: break
        run(miss[0], e, f"chunk try{attempt + 1}")
    for f in [f for f in range(s, e + 1) if not done(f)]:       # fallback: one fresh process per frame
        for attempt in range(3):
            if done(f): break
            run(f, f, f"single try{attempt + 1}")
    ok = sum(done(f) for f in range(1, N + 1)); el = time.time() - t0
    log(f"progress {ok}/{N}")
missing = [f for f in range(1, N + 1) if not done(f)]
log(f"=== Gate 6 manager end: {N - len(missing)}/{N} frames, missing {missing[:20]} ===")
