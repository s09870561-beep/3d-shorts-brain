# finish_v3.py : waits for the full render (manager.log ALLDONE), checks it, assembles the release files. Run detached.
import time, os, subprocess, glob, json
import numpy as np
from PIL import Image
R = "D:/3d shorts/veins/render_v3/"; LOG = open(R + "finish.log", "a")
def say(*a): LOG.write(time.strftime("%H:%M:%S ") + " ".join(str(x) for x in a) + "\n"); LOG.flush()
while True:
    try:
        if "ALLDONE" in open(R + "manager.log").read(): break
    except Exception: pass
    time.sleep(60)
miss = [f for f in range(1, 1077) if not os.path.exists(R + f"frames/f_{f:04d}.png")]
vmiss = [p for p in [f"N_{f:04d}" for f in list(range(1007, 1014)) + list(range(1060, 1076))] + [f"S_{f:04d}" for f in range(1014, 1018)]
         if not os.path.exists(R + f"var/{p}.png")]
say("render done; missing main", miss, "missing var", vmiss)
a = np.asarray(Image.open(R + "frames/f_0001.png"), np.float32); b = np.asarray(Image.open(R + "frames/f_1076.png"), np.float32)
say("loop seam f1 vs f1076 mean abs diff /255:", round(float(np.abs(a - b).mean()), 2))
r = subprocess.run([r"C:\Program Files\Git\bin\bash.exe", "-lc",
                    'bash "/d/3d shorts/veins/scripts/world/assemble_v3.sh" "D:/3d shorts/veins/render_v3" "D:/3d shorts/veins/veins_FINAL_v3_1080x1920"'],
                   capture_output=True, text=True)
say("assemble rc", r.returncode, r.stdout[-800:], r.stderr[-800:])
for p in glob.glob("D:/3d shorts/veins/veins_FINAL_v3_1080x1920*.mp4"):
    s = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,nb_frames,duration", "-of", "compact", p], capture_output=True, text=True).stdout
    say(os.path.basename(p), os.path.getsize(p) // 1024 // 1024, "MB", s.replace("\n", " | "))
say("FINISHED")
