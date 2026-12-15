# run_v3.py : resumable full render manager (system python). Launch detached:
#   python run_v3.py <outroot> <pct> <spp> [stride] [chunk]
# Runs background Blender over plan.json jobs in chunks, kills a hung process (no new file for 420 s), retries, and merges
# sub-frame moments in linear light as soon as a frame's set is complete (frees disk as it goes).
import subprocess, time, os, sys, json, glob, ctypes
import numpy as np
from PIL import Image
ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)          # keep the PC awake
ROOT, pct, spp = sys.argv[1], sys.argv[2], sys.argv[3]
stride = int(sys.argv[4]) if len(sys.argv) > 4 else 1
CH = int(sys.argv[5]) if len(sys.argv) > 5 else 36
BL = "D:/blender/blender-5.2.4-windows-x64/blender.exe"; BLEND = "D:/3d shorts/veins/veins_world.blend"
SCR = "D:/3d shorts/veins/scripts/world/render_v3.py"
P = json.load(open(os.environ.get("V3_PLAN", "D:/3d shorts/veins/render_v3/plan.json")))["jobs"]
os.makedirs(ROOT, exist_ok=True)
mlog = open(os.path.join(ROOT, "manager.log"), "a")
def say(*a):
    mlog.write(time.strftime("%H:%M:%S ") + " ".join(str(x) for x in a) + "\n"); mlog.flush()

def final_path(f, var):
    return os.path.join(ROOT, "frames", f"f_{f:04d}.png") if var is None else os.path.join(ROOT, "var", f"{var}_{f:04d}.png")
def moment_paths(f, K, var):
    pre = "M" if var is None else var
    return [os.path.join(ROOT, "tmp", f"{pre}_{f:04d}_{i:02d}of{K:02d}.png") for i in range(K)]
def s2l(x): return np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4)
def l2s(x): return np.where(x <= .0031308, x * 12.92, 1.055 * np.power(np.clip(x, 0, None), 1 / 2.4) - .055)
def merge_ready():
    n = 0
    for f, K, var in P:
        if K == 1 or (stride > 1 and (f - 1) % stride): continue
        out = final_path(f, var)
        if os.path.exists(out): continue
        ms = moment_paths(f, K, var)
        if not all(os.path.exists(m) for m in ms): continue
        try:
            acc = None
            for m in ms:
                a = s2l(np.asarray(Image.open(m).convert("RGB"), dtype=np.float32) / 255.)
                acc = a if acc is None else acc + a
            img = (np.clip(l2s(acc / K), 0, 1) * 255. + .5).astype(np.uint8)
            Image.fromarray(img).save(out + ".tmp.png", compress_level=4); os.replace(out + ".tmp.png", out)
            for m in ms: os.remove(m)
            n += 1
        except Exception as e:
            say("merge fail", f, var, repr(e))
    return n
def left(a, b):
    c = 0
    for f, K, var in P[a:b]:
        if stride > 1 and (f - 1) % stride: continue
        if os.path.exists(final_path(f, var)): continue
        if K > 1 and all(os.path.exists(m) for m in moment_paths(f, K, var)): continue
        c += 1
    return c
def nfiles():
    return sum(len(glob.glob(os.path.join(ROOT, d, "*.png"))) for d in ("frames", "var", "tmp"))

say("START", pct, spp, "stride", stride, "jobs", len(P))
T0 = time.time()
for a in range(0, len(P), CH):
    b = min(len(P), a + CH)
    tries = 0
    while left(a, b) and tries < 4:
        l0 = left(a, b)
        lg = open(os.path.join(ROOT, f"blender_{a:04d}.out"), "a")
        p = subprocess.Popen([BL, "-b", BLEND, "--python", SCR, "--", ROOT, pct, spp, str(a), str(b), str(stride)], stdout=lg, stderr=subprocess.STDOUT)
        last, tl = nfiles(), time.time()
        while p.poll() is None:
            time.sleep(5)
            n = nfiles()
            if n != last: last, tl = n, time.time()
            if time.time() - tl > 420: say("hang, killing", a, b); p.kill(); p.wait()
        merge_ready()
        tries = tries + 1 if left(a, b) >= l0 else 0
        if left(a, b): say("chunk", a, b, "exit", p.returncode, "left", left(a, b), "try", tries)
    merge_ready()
    say("chunk", a, b, "ok" if not left(a, b) else "GAVE UP", f"{(time.time() - T0) / 60:.1f} min")
merge_ready()
say("ALLDONE", f"{(time.time() - T0) / 3600:.2f} h", "missing", sum(left(i, min(len(P), i + CH)) for i in range(0, len(P), CH)))
