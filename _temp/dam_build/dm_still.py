"""Render one still from dam.blend WITHOUT saving it.
blender -b dam.blend --python dm_still.py -- <state> <out.png> [pct=100] [spp=64] [pose=state] [flow=1.3]"""
import bpy, sys, os, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import dm_states as ST, dm_cam as CM, dm_perf as PF
a = sys.argv[sys.argv.index("--") + 1:]
state, out = a[0], a[1]
pct = int(a[2]) if len(a) > 2 else 100
spp = int(a[3]) if len(a) > 3 else 64
pose = a[4] if len(a) > 4 and a[4] != "-" else state
flow = float(a[5]) if len(a) > 5 else 1.3
sc = bpy.context.scene
if ";" in pose:
    p_, t_, l_ = pose.split(";"); t3 = tuple(map(float, t_.split(",")))
    CM.POSES["_tmp"] = (tuple(map(float, p_.split(","))), t3, float(l_), 11.0, t3); pose = "_tmp"
ST.apply(state, flow=flow); CM.set_pose(pose)
if os.environ.get('PERF', '1') != '0': PF.apply(bpy.context.scene)
sc.render.resolution_percentage = pct; sc.eevee.taa_render_samples = spp
sc.render.use_overwrite = True; sc.render.filepath = out
sc.render.image_settings.color_management = "FOLLOW_SCENE"
t = time.time()
bpy.ops.render.render(write_still=True)
print(f"STILL {state} pct {pct} spp {spp} render_s {time.time()-t:.1f} -> {out}")
