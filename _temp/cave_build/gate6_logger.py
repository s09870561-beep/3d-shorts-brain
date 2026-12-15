"""Gate 6 per-frame logger (loaded by render_gate6.ps1): appends 'frame, seconds, timestamp' for every written frame.
Does not change any render setting (production settings live in cave.blend)."""
import bpy, time, datetime
LOG = r"D:/3d shorts/cave/frames/gate6_frame_times.csv"
_t = {}
def _pre(s, *a): _t[s.frame_current] = time.time()
def _post(s, *a):
    f = s.frame_current
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(f"{f},{time.time() - _t.get(f, time.time()):.2f},{datetime.datetime.now().isoformat(timespec='seconds')}\n")
bpy.app.handlers.render_pre.append(_pre)
bpy.app.handlers.render_write.append(_post)
r = bpy.context.scene.render
print(f"GATE6 {r.resolution_x}x{r.resolution_y}@{r.resolution_percentage}% overwrite={r.use_overwrite} placeholders={r.use_placeholder} out={r.filepath}", flush=True)
