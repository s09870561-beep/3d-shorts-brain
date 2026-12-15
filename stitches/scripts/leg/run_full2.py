# run_full.py : resumable full-res render manager (system python, launch detached).
#   python run_full.py <outroot> <spp> [chunk]
# Runs background Blender over plan.json in chunks, kills a hung process (no new file for 900 s), retries,
# and merges each frame's sub-frame moments in linear light as soon as its set is complete (frees disk as it goes).
import subprocess, time, os, sys, json, glob, ctypes
import numpy as np
from PIL import Image
ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)          # keep the PC awake
ROOT, spp = sys.argv[1], sys.argv[2]
CH = int(sys.argv[3]) if len(sys.argv) > 3 else 30
BL = "D:/blender/blender-5.2.4-windows-x64/blender.exe"; BLEND = "D:/3d shorts/stitches/leg_anim_v2.blend"
SCR = "D:/3d shorts/stitches/scripts/leg/render_full2.py"
P = json.load(open(os.path.join(ROOT, "plan.json")))["jobs"]
mlog = open(os.path.join(ROOT, "manager.log"), "a")
def say(*a):
    mlog.write(time.strftime("%H:%M:%S ") + " ".join(str(x) for x in a) + "\n"); mlog.flush()
def final_path(f): return os.path.join(ROOT, "frames", f"f_{f:04d}.png")
def moment_paths(f, K): return [os.path.join(ROOT, "tmp", f"M_{f:04d}_{i:02d}of{K:02d}.png") for i in range(K)]
def s2l(x): return np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4)
def l2s(x): return np.where(x <= .0031308, x * 12.92, 1.055 * np.power(np.clip(x, 0, None), 1 / 2.4) - .055)
def merge_ready():
    n = 0
    for f, K, _ in P:
        if K == 1 or os.path.exists(final_path(f)): continue
        ms = moment_paths(f, K)
        if not all(os.path.exists(m) for m in ms): continue
        try:
            acc = None
            for m in ms:
                a = s2l(np.asarray(Image.open(m).convert("RGB"), dtype=np.float32) / 255.)
                acc = a if acc is None else acc + a
            img = (np.clip(l2s(acc / K), 0, 1) * 255. + .5).astype(np.uint8)
            Image.fromarray(img).save(final_path(f) + ".tmp.png", compress_level=6); os.replace(final_path(f) + ".tmp.png", final_path(f))
            for m in ms: os.remove(m)
            n += 1
        except Exception as e:
            say("merge fail", f, repr(e))
    return n
def left(a, b):
    return sum(1 for f, K, _ in P[a:b] if not os.path.exists(final_path(f)) and not (K > 1 and all(os.path.exists(m) for m in moment_paths(f, K))))
def nfiles(): return sum(len(glob.glob(os.path.join(ROOT, d, "*.png"))) for d in ("frames", "tmp"))

say("START spp", spp, "jobs", len(P), "renders", sum(j[1] for j in P))
T0 = time.time()
for a in range(0, len(P), CH):
    b = min(len(P), a + CH); tries = 0
    while left(a, b) and tries < 4:
        l0 = left(a, b)
        lg = open(os.path.join(ROOT, f"blender_{a:04d}.out"), "a")
        p = subprocess.Popen([BL, "-b", BLEND, "--python", SCR, "--", ROOT, spp, str(a), str(b)], stdout=lg, stderr=subprocess.STDOUT)
        last, tl = nfiles(), time.time()
        while p.poll() is None:
            time.sleep(5)
            n = nfiles()
            if n != last: last, tl = n, time.time()
            if time.time() - tl > 900: say("hang, killing", a, b); p.kill(); p.wait()
        merge_ready()
        tries = tries + 1 if left(a, b) >= l0 else 0
        if left(a, b): say("chunk", a, b, "exit", p.returncode, "left", left(a, b), "try", tries)
    merge_ready()
    say("chunk", a, b, "ok" if not left(a, b) else "GAVE UP", f"{(time.time() - T0) / 60:.1f} min")
merge_ready()
say("ALLDONE", f"{(time.time() - T0) / 3600:.2f} h", "missing", sum(left(i, min(len(P), i + CH)) for i in range(0, len(P), CH)))
