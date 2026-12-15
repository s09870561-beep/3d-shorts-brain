# finish_full.py : detached finisher for the stitches full-res render.
# waits for ALLDONE in render_full/manager.log -> verifies 816 frames -> loop-seam check -> captions solved on the
# final frames -> encodes the clean master and the captioned master with mix v2 -> loudness / true-peak check.
#   python finish_full.py            (launched detached; logs to stitches/render_full/finish.log)
import os, re, subprocess, sys, time
import numpy as np
from PIL import Image
R = "D:/3d shorts/stitches/"; RF = R + "render_full/"; FR = RF + "frames/"; LOG = RF + "finish.log"
AUD = R + "audio/stitches_mix_v2_final.wav"; N = 816
OUT0 = R + "stitches_FINAL_1080x1920_no_captions.mp4"; OUT1 = R + "stitches_FINAL_1080x1920.mp4"
def log(*a):
    with open(LOG, "a", encoding="utf8") as fh: fh.write(time.strftime("%H:%M:%S ") + " ".join(map(str, a)) + "\n")
log("finisher up, waiting for ALLDONE")
while "ALLDONE" not in open(RF + "manager.log", encoding="utf8", errors="ignore").read():
    time.sleep(120)
missing = [f for f in range(1, N + 1) if not os.path.isfile(FR + "f_%04d.png" % f) or os.path.getsize(FR + "f_%04d.png" % f) < 100000]
if missing:
    log("ABORT missing/short frames", missing[:40], len(missing)); sys.exit(1)
bad = [f for f in (1, 300, 600, 816) if Image.open(FR + "f_%04d.png" % f).size != (1080, 1920)]
if bad:
    log("ABORT wrong size", bad); sys.exit(1)
a = np.asarray(Image.open(FR + "f_0001.png").convert("RGB"), np.float32); b = np.asarray(Image.open(FR + "f_0816.png").convert("RGB"), np.float32)
log("frames ok", N, "| loop seam mean|d| f1 vs f816 =", round(float(np.abs(a - b).mean()), 2), "(0-255)")
import json
p = None; d = []
for f in range(1, N + 1):
    g_ = np.asarray(Image.open(FR + "f_%04d.png" % f).convert("L").resize((135, 240)), float); d.append(0. if p is None else float(np.abs(g_ - p).mean())); p = g_
d[0] = d[1]; json.dump({"diff": d}, open("D:/3d shorts/_temp/leg_v2/flow.json", "w")); log("motion p50/90/99/100", np.percentile(d, [50, 90, 99, 100]).round(1), "top frames", [int(q) + 1 for q in np.argsort(d)[-12:]])
for cmd, cwd in (([sys.executable, "mix_st2.py", "v2_final"], R + "audio"), ([sys.executable, "post_leg2.py"], R + "scripts/leg")):
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=cwd); log(cmd[1], r.returncode, r.stdout.strip()[-200:], r.stderr.strip()[-300:])
    if r.returncode: sys.exit(1)
ENC = ["-c:v", "libx264", "-preset", "slow", "-crf", "16", "-profile:v", "high", "-level", "4.2", "-pix_fmt", "yuv420p",
       "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", "-shortest"]
VF = "scale=1080:1920:flags=lanczos:out_color_matrix=bt709"
SUB = ",subtitles='D\\:/3d shorts/stitches/captions/stitches_v2.ass':fontsdir='D\\:/3d shorts/assets/fonts/montserrat'"
for out, vf in ((OUT0, VF), (OUT1, VF + SUB)):
    tmp = out[:-4] + ".part.mp4"
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "30", "-start_number", "1", "-i", FR + "f_%04d.png", "-i", AUD,
                        "-map", "0:v", "-map", "1:a", "-vf", vf] + ENC + [tmp], capture_output=True, text=True)
    if r.returncode: log("ENCODE FAIL", out, r.stderr[-600:]); sys.exit(1)
    os.replace(tmp, out); log("wrote", out, round(os.path.getsize(out) / 1e6, 1), "MB")
for out in (OUT0, OUT1):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", out, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    s = e[e.rfind("Summary:"):]
    I = re.search(r"I:\s+(-?[\d.]+) LUFS", s); LRA = re.search(r"LRA:\s+([\d.]+) LU", s); TP = re.search(r"Peak:\s+(-?[\d.]+) dBFS", s)
    d = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries", "stream=nb_read_frames,width,height",
                        "-of", "csv=p=0", out], capture_output=True, text=True).stdout.strip()
    log(os.path.basename(out), "| video", d, "| I", I and I.group(1), "LUFS | LRA", LRA and LRA.group(1), "| TP", TP and TP.group(1), "dBTP")
log("FINISHED")
