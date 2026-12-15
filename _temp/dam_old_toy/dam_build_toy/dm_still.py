"""Render one Gate-2 verification still from dam.blend WITHOUT saving it.
blender -b dam.blend --python dm_still.py -- <state> <out.png> [pct=50] [spp=8] [pose=state]"""
import bpy, sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dm_states as ST, dm_cam as CM

a = sys.argv[sys.argv.index("--") + 1:]
state, out = a[0], a[1]
pct = int(a[2]) if len(a) > 2 else 50
spp = int(a[3]) if len(a) > 3 else 8
pose = a[4] if len(a) > 4 else state
sc = bpy.context.scene
ST.apply(state); CM.set_pose(pose)
sc.render.resolution_percentage = pct
sc.eevee.taa_render_samples = spp
sc.render.use_overwrite = True
sc.render.filepath = out
sc.render.image_settings.color_management = "FOLLOW_SCENE"
if os.environ.get("NOCOMP") == "1": sc.render.use_compositing = False
HERO = {
    "river": ["BOULDER_", "WATER_River"],
    "pressure": ["WALL_Thin", "OVL_Pressure_Thin", "CRACK_Glow"],
    "gravity": ["GATE_Housing", "TURBINE_Buckets", "GEN_Housing", "PIPE_Penstock"],
    "payoff": ["DAM_Gravity", "HOUSE_", "WIN_"],
}
rep = {}
for pre in HERO.get(state, []):
    obs = [o for o in bpy.data.objects if o.name.startswith(pre) and not o.hide_render and o.type == "MESH"]
    if not obs: continue
    if pre in ("DAM_Gravity", "WALL_Thin"):        # only the visible part above ground matters
        pass
    box = CM.obj_screen_box(obs)
    rep[pre] = [round(v, 3) for v in box] + ["OK" if CM.in_zone(box) else "OUTSIDE"]
print("ZONE_REPORT", json.dumps({"state": state, "boxes": rep}))
bpy.ops.render.render(write_still=True)
print("WROTE", out)
