"""DNA v3 mux: frames through the edit list (edit_v3.KEEP), sniper captions shifted by ass_cut.py, sound v2.
python mux_v3.py <frames dir> <out.mp4> --audio <wav> --ass <ass>"""
import sys, os, subprocess
import importlib; sys.path.insert(0, os.path.dirname(__file__)); _E = importlib.import_module(os.environ.get("EDIT", "edit_v4")); KEEP, N = _E.KEEP, _E.N
src, dst = sys.argv[1], os.path.abspath(sys.argv[2])
AUD = os.path.abspath(sys.argv[sys.argv.index("--audio") + 1]); ASS = os.path.abspath(sys.argv[sys.argv.index("--ass") + 1])
_old = _E.frames() if hasattr(_E, "frames") else [f for a, b in KEEP for f in range(a, b + 1)]   # picture list (edit_v6 retimes a join)
frames = [os.path.abspath(os.path.join(src, f"f{f:04d}.png")) for f in _old]
miss = [p for p in frames if not os.path.exists(p)]
assert len(frames) == N and not miss, (len(frames), miss[:5])
lst = os.path.join(os.path.dirname(ASS), "_v3_frames.txt")
with open(lst, "w", encoding="utf-8") as fh:
    for p in frames: fh.write(f"file '{p}'\nduration {1/30:.10f}\n")
    fh.write(f"file '{frames[-1]}'\n")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", AUD,
                "-vf", f"fps=30,ass={os.path.basename(ASS)}:fontsdir=fonts,scale=out_color_matrix=bt709", "-frames:v", str(N),
                "-c:v", "libx264", "-crf", "14", "-preset", "slow", "-profile:v", "high", "-pix_fmt", "yuv420p",
                "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", dst], check=True, cwd=os.path.dirname(ASS))
print("ok", dst, "frames", N)
