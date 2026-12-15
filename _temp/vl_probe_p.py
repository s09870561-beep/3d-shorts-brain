import bpy
from mathutils import Vector
sc = bpy.context.scene; sc.frame_set(1850)
c = bpy.data.objects["Sump_Discharge_Pipe"]; mw = c.matrix_world
for sp in c.data.splines:
    pts = sp.bezier_points if sp.type == "BEZIER" else sp.points
    print("PP| pipe", sp.type, [tuple(round(v,2) for v in (mw @ Vector(p.co[:3]))) for p in pts], c.data.bevel_depth, c.parent.name if c.parent else None)
for n in ("Sump_Pump_Body","Sump_Pump_Motor","Sump_Pump_Float","Sump_Float_Rod","Sump_Check_Valve","Sump_Lid","Radon_Fan_Housing","Radon_Pipe_Exterior","Radon_Fan_Coupler_Hi","FX_Mud_Clod_01","FX_Mud_Puddle","Window_Glow_L","PROP_Couch","ANCHOR_Couch","PROP_Shelf"):
    o = bpy.data.objects[n]; ad = o.animation_data
    print("PP|", n, "par", o.parent.name if o.parent else None, "anim", [ (fc.data_path, len(fc.keyframe_points), int(fc.keyframe_points[0].co[0]), int(fc.keyframe_points[-1].co[0])) for fc in (ad.action.layers[0].strips[0].channelbags[0].fcurves if ad and ad.action and hasattr(ad.action,'layers') and ad.action.layers else [])][:6])
rp = bpy.data.objects["Radon_Pipe_Exterior"]
for sp in rp.data.splines:
    pts = sp.bezier_points if sp.type == "BEZIER" else sp.points
    print("PP| radon ext", [tuple(round(v,2) for v in (rp.matrix_world @ Vector(p.co[:3]))) for p in pts], rp.data.bevel_depth)
rf = bpy.data.objects["Roof_Front"]
for p in rf.data.polygons:
    n = rf.matrix_world.to_3x3() @ p.normal
    if n.z > 0.5: print("PP| roof top face", [tuple(round(v,3) for v in rf.matrix_world @ rf.data.vertices[i].co) for i in p.vertices], tuple(round(v,3) for v in n))
hd = bpy.data.objects["HOUSE_DROP"]; print("PP| HOUSE_DROP", tuple(hd.location), [ (f, tuple(round(v,2) for v in (sc.frame_set(f) or hd.location))) for f in (1190,1211,1230,1250)])
