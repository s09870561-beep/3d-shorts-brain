"""Render one Gate-2 audit still from cave.blend WITHOUT saving the file.
blender -b cave.blend --python cv_still.py -- <state> <frame> <out.png> [pct=50] [samples=8] [pose=state]"""
import bpy, sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cv_states as ST, cv_cam as CM

a = sys.argv[sys.argv.index("--") + 1:]
state, frame, out = a[0], int(a[1]), a[2]
pct = int(a[3]) if len(a) > 3 else 50
spp = int(a[4]) if len(a) > 4 else 8
pose = a[5] if len(a) > 5 else state
sc = bpy.context.scene
sc.frame_set(frame)
ST.apply(state)
CM.set_pose(pose)
sc.render.resolution_percentage = pct
sc.eevee.taa_render_samples = spp
sc.render.use_overwrite = True
sc.render.filepath = out
sc.render.image_settings.color_management = "FOLLOW_SCENE"
# hero-zone report (screen fractions, y from top)
HERO = {
    "hook": ["Earth_Cutaway_Block:chamber", "SLAB_0", "SLAB_1", "SLAB_2", "SLAB_3"],
    "arch_drain": ["ARCH_Rib_1", "ARCH_Rib_2", "trench"],
    "wall_hearth": ["DOOR_Oak", "WINDOW_Frame", "HEARTH_Mantel", "HEARTH_Stone", "FX_Flames"],
    "thermal_10ft": ["OVL_10FT_TextOutline", "OVL_10FT_ArrowOutline", "CHIMNEY_Cap", "HEARTH_Mantel", "flue"],
    "cozy_payoff": ["HEARTH_Mantel", "HEARTH_Stone", "PROP_Kettle", "FIREWOOD_Stack", "FIREWOOD_Alcove", "FX_Flames", "RUG_Wool"] + [f"SHELF_{k}" for k in range(6)],
}
rep = {}
for n in HERO.get(state, []):
    if n == "Earth_Cutaway_Block:chamber":
        b = CM.project([(-2.25, 0, 0), (1.95, 0, 0), (-2.25, 0, 2.95), (1.95, 0, 2.95)])
        box = (min(p[0] for p in b), max(p[0] for p in b), min(p[1] for p in b), max(p[1] for p in b))
    else:
        if n == "flue":
            b = CM.project([(0.5, 0, 1.5), (1.0, 0, 1.5), (0.5, 0, 6.6), (1.0, 0, 6.6), (0.5, 1.95, 6.6), (1.0, 1.95, 6.6)])
            rep[n] = [round(v, 3) for v in (min(p[0] for p in b), max(p[0] for p in b), min(p[1] for p in b), max(p[1] for p in b))]; continue
        if n == "trench":
            b = CM.project([(-1.15, 4.35, 0), (-1.80, 3.55, 0), (-1.62, 2.80, 0), (-2.10, 1.95, 0)])
            rep[n] = [round(v, 3) for v in (min(p[0] for p in b), max(p[0] for p in b), min(p[1] for p in b), max(p[1] for p in b))]; continue
        o = bpy.data.objects.get(n) or next((x for x in bpy.data.objects if x.name.startswith(n + "_")), None)
        if o is None or o.hide_render: continue
        box = CM.obj_screen_box([o])
    rep[n] = [round(v, 3) for v in box] + ["OK" if CM.in_zone(box) else "OUTSIDE"]
print("ZONE_REPORT", json.dumps({"state": state, "frame": frame, "boxes": rep}))
bpy.ops.render.render(write_still=True)
print("WROTE", out)
