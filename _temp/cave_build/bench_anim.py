"""Gate-4 per-frame benchmark on the ANIMATED cave.blend at locked production settings (never saves).
blender -b cave.blend --python bench_anim.py -s A -e B -a"""
import bpy, time
T0 = time.time(); sc = bpy.context.scene; r = sc.render
r.filepath = "D:/3d shorts/_temp/bench/g4_####"; r.use_overwrite = True
print(f"BENCH {r.resolution_x}x{r.resolution_y}@{r.resolution_percentage}% taa {sc.eevee.taa_render_samples} vol {sc.eevee.volumetric_samples} "
      f"tile {sc.eevee.volumetric_tile_size} mb {r.use_motion_blur} {r.motion_blur_shutter} persist {r.use_persistent_data}", flush=True)
_t = {}
def pre(s, *a): _t[s.frame_current] = time.time()
def post(s, *a): print(f"BENCH f{s.frame_current} pure_frame_s {time.time() - _t.get(s.frame_current, T0):.2f}", flush=True)
bpy.app.handlers.render_pre.append(pre); bpy.app.handlers.render_write.append(post)
