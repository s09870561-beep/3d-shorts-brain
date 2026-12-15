"""Sequence the every-2nd-frame animatic PNGs and mux with cave_vo.wav -> cave/previews/gate4_animatic.mp4 (15 fps,
source-frame number burnt in bottom-left, outside the safe zone)."""
import os, shutil, subprocess
D = r"D:/3d shorts/_temp/animatic"; Q = os.path.join(D, "seq"); os.makedirs(Q, exist_ok=True)
for f in os.listdir(Q): os.remove(os.path.join(Q, f))
src = [f for f in range(1, 2000, 2)]
miss = [f for f in src if not os.path.exists(os.path.join(D, f"a_{f:04d}.png"))]
print("frames", len(src), "missing", len(miss), miss[:10])
for i, f in enumerate(src):
    p = os.path.join(D, f"a_{f:04d}.png")
    if os.path.exists(p): shutil.copyfile(p, os.path.join(Q, f"s_{i:04d}.png"))
    elif i: shutil.copyfile(os.path.join(Q, f"s_{i-1:04d}.png"), os.path.join(Q, f"s_{i:04d}.png"))
out = os.environ.get("ANIMATIC_OUT", r"D:/3d shorts/cave/previews/gate4_animatic.mp4")
vf = "drawtext=fontfile='C\\:/Windows/Fonts/consola.ttf':text='f%{eif\\:n*2+1\\:d}':x=8:y=h-24:fontsize=14:fontcolor=white@0.85:box=1:boxcolor=black@0.45"
cmd = ["ffmpeg", "-y", "-v", "error", "-framerate", "15", "-i", os.path.join(Q, "s_%04d.png"), "-i", r"D:/3d shorts/cave/cave_vo.wav",
       "-vf", vf, "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", "15",
       "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out]
r = subprocess.run(cmd, capture_output=True, text=True); print(r.stderr[-800:])
p = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height,r_frame_rate", "-of", "compact", out],
                   capture_output=True, text=True); print(p.stdout)
