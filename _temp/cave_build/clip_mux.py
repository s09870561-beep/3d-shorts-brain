"""Sequence every-2nd-frame clip PNGs (15 fps), burn in source frame numbers, mux the matching VO slice.
python clip_mux.py <frame_dir> <f_start> <f_end> <out.mp4>"""
import os, sys, shutil, subprocess
D, fa, fb, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
Q = os.path.join(D, "seq"); os.makedirs(Q, exist_ok=True)
for f in os.listdir(Q): os.remove(os.path.join(Q, f))
src = list(range(fa, fb + 1, 2)); miss = [f for f in src if not os.path.exists(os.path.join(D, f"c_{f:04d}.png"))]
print("frames", len(src), "missing", len(miss), miss[:10])
for i, f in enumerate(src):
    p = os.path.join(D, f"c_{f:04d}.png")
    if os.path.exists(p): shutil.copyfile(p, os.path.join(Q, f"s_{i:04d}.png"))
    elif i: shutil.copyfile(os.path.join(Q, f"s_{i-1:04d}.png"), os.path.join(Q, f"s_{i:04d}.png"))
t0 = (fa - 1) / 30.0; dur = len(src) / 15.0
vf = r"drawtext=fontfile='C\:/Windows/Fonts/consola.ttf':text='f%{eif\:n*2+" + str(fa) + r"\:d}':x=8:y=h-24:fontsize=14:fontcolor=white@0.85:box=1:boxcolor=black@0.45"
cmd = ["ffmpeg", "-y", "-v", "error", "-framerate", "15", "-i", os.path.join(Q, "s_%04d.png"),
       "-ss", f"{t0:.4f}", "-t", f"{dur:.4f}", "-i", r"D:/3d shorts/cave/cave_vo.wav",
       "-vf", vf, "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", "15",
       "-c:a", "aac", "-b:a", "192k", "-t", f"{dur:.4f}", "-movflags", "+faststart", out]
r = subprocess.run(cmd, capture_output=True, text=True); print(r.stderr[-600:])
p = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height,r_frame_rate,nb_frames", "-of", "compact", out],
                   capture_output=True, text=True); print(p.stdout)
