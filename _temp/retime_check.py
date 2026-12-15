import bpy
sc = bpy.context.scene
print("CHK frame_end", sc.frame_end, "markers", [(m.name, m.frame) for m in sorted(sc.timeline_markers, key=lambda m: m.frame)][:6])
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE" and o.animation_data and any(t.name.startswith("DAD_") for t in o.animation_data.nla_tracks))
print("CHK dad strips", [(t.strips[0].name[:22], round(t.strips[0].frame_start), round(t.strips[0].frame_end)) for t in arm.animation_data.nla_tracks])
for n in ("Flash_nuke",):
    o = bpy.data.objects[n]
    ks = [round(k.co.x) for fc in o.data.animation_data.action.layers[0].strips[0].channelbags[0].fcurves for k in fc.keyframe_points]
    print("CHK", n, ks)
print("CHK seq", [s.sound.filepath[-30:] for s in sc.sequence_editor.strips])
