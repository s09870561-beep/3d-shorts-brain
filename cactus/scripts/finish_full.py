# finish_full.py : detached finisher for the cactus full-res render.
# waits for ALLDONE in render_full/manager.log -> verifies 894 frames -> loop-seam check -> captions solved on the
# final frames -> encodes the clean master and the captioned master with mix v5 -> loudness / true-peak check.
#   python finish_full.py            (launched detached; logs to cactus/render_full/finish.log)
import os, re, subprocess, sys, time
import numpy as np
from PIL import Image
R = "D:/3d shorts/cactus/"; RF = R + "render_full/"; FR = RF + "frames/"; LOG = RF + "finish.log"
AUD = R + "audio/cactus_mix_v5.wav"; N = 894
OUT0 = R + "cactus_FINAL_1080x1920_no_captions.mp4"; OUT1 = R + "cactus_FINAL_1080x1920.mp4"
def log(*a):
    with open(LOG, "a", encoding="utf8") as fh: fh.write(time.strftime("%H:%M:%S ") + " ".join(map(str, a)) + "\n")
log("finisher up, waiting for ALLDONE")
while "ALLDONE" not in open(RF + "manager.log", encoding="utf8", errors="ignore").read():
    time.sleep(120)
missing = [f for f in range(1, N + 1) if not os.path.isfile(FR + "f_%04d.png" % f) or os.path.getsize(FR + "f_%04d.png" % f) < 100000]
if missing:
    log("ABORT missing/short frames", missing[:40], len(missing)); sys.exit(1)
bad = [f for f in (1, 300, 600, 894) if Image.open(FR + "f_%04d.png" % f).size != (1080, 1920)]
if bad:
    log("ABORT wrong size", bad); sys.exit(1)
a = np.asarray(Image.open(FR + "f_0001.png").convert("RGB"), np.float32); b = np.asarray(Image.open(FR + "f_0894.png").convert("RGB"), np.float32)
log("frames ok", N, "| loop seam mean|d| f1 vs f894 =", round(float(np.abs(a - b).mean()), 2), "(0-255)")
r = subprocess.run([sys.executable, R + "scripts/post/captions.py", FR, "f_%04d.png"], capture_output=True, text=True, cwd=R + "scripts/post")
log("captions:", r.stdout.strip()[-300:], r.stderr.strip()[-300:])
ENC = ["-c:v", "libx264", "-preset", "slow", "-crf", "16", "-profile:v", "high", "-level", "4.2", "-pix_fmt", "yuv420p",
       "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", "-shortest"]
VF = "scale=1080:1920:flags=lanczos:out_color_matrix=bt709"
SUB = ",subtitles='D\\:/3d shorts/cactus/captions/cactus.ass':fontsdir='D\\:/3d shorts/assets/fonts/montserrat'"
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
