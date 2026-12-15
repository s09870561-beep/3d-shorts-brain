import bpy, math
from mathutils import Vector
def log(*a): print("LD3|", *a, flush=True)
for n in ("Earth_Cutaway_Block", "Lawn_Top"):
    o = bpy.data.objects[n]
    for m in [m for m in o.modifiers if m.type == "BEVEL"]: o.modifiers.remove(m)
# sectioned pipes poke 2 cm proud of the Y=0 cut face so their section never z-fights
pipe = bpy.data.objects["French_Drain_Pipe"]; sp = pipe.data.splines[0]
pts = [tuple(p.co) for p in sp.points]
sp.points.add(2)
new = [(pts[0][0], -0.02, pts[0][2], 1)] + list(pts) + [(pts[-1][0], -0.02, pts[-1][2], 1)]
for p, q in zip(sp.points, new): p.co = q
log("drain pipe points", [tuple(round(v, 2) for v in p.co[:3]) for p in sp.points])
# neutral key on the sump pit for B11
ld = bpy.data.lights.get("LGT_Sump_Key") or bpy.data.lights.new("LGT_Sump_Key", "AREA")
ld.energy = 30; ld.use_temperature = True; ld.temperature = 5200; ld.shape = "RECTANGLE"; ld.size, ld.size_y = 0.7, 0.5
o = bpy.data.objects.get("LGT_Sump_Key") or bpy.data.objects.new("LGT_Sump_Key", ld)
if o.name not in bpy.data.collections["06_Lighting"].objects: bpy.data.collections["06_Lighting"].objects.link(o)
o.location = (2.45, -0.9, -2.05); tgt = Vector((2.45, 0.15, -2.85))
o.rotation_euler = (tgt - o.location).to_track_quat("-Z", "Y").to_euler()
# hero A: sump/pump above the 52-58 % caption band
ca = bpy.data.objects["CAM_HERO_A_Sump"]; loc = Vector((3.05, -9.2, -2.75)); t2 = Vector((3.05, 0.0, -3.15))
ca.location = loc; ca.rotation_euler = (t2 - loc).to_track_quat("-Z", "Y").to_euler()
bpy.ops.wm.save_mainfile(); log("SAVED")
