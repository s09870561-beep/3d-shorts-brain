"""Animate facial shape keys per hero character (own mesh copy so faces act independently)."""
exec(open(r"D:\3d shorts\tunnel57\scripts\t57_common.py").read())
import bpy, json
O = bpy.data.objects
W = json.load(open(r"D:\3d shorts\audio\vo_words.json", encoding="utf-8"))
f_trap = F(next(x["s"] for x in W if x["w"].lower().startswith("trapped")))
burst = C("east", -0.05)

def head_of(tag):
    r = O[f"TOON{tag}.Rig"]
    h = next(o for o in r.children if o.type == 'MESH' and any(s.material and s.material.name.startswith("Std_Skin_Head") for s in o.material_slots))
    if h.data.users > 1: h.data = h.data.copy()
    sk = h.data.shape_keys
    sk.animation_data_clear()
    for kb in sk.key_blocks[1:]: kb.value = 0.0
    return sk

def anim(tag, track):
    sk = head_of(tag)
    for name, keys in track.items():
        kb = sk.key_blocks[name]
        kb.value = 0.0; kb.keyframe_insert("value", frame=1)
        for f, v in keys:
            kb.value = v; kb.keyframe_insert("value", frame=int(f))

cv = C("caves")
anim("Digger", {
    "BrowsUp": [(cv - 3, 0), (cv + 2, 1.0), (cv + 30, 0.6), (cv + 45, 0), (burst - 2, 0), (burst + 6, 0.9), (burst + 30, 0.5),
                (C("outhouse1", 0.5), 0), (C("f57", -0.3), 0), (C("f57"), 0.35)],
    "Worry":   [(C("crawl", -0.4), 0), (C("crawl"), 0.65), (C("months", -0.2), 0.65), (C("months"), 0)],
    "Smile":   [(burst + 4, 0), (burst + 14, 0.6), (burst + 40, 0.3), (C("outhouse1", 0.5), 0), (C("f57", -0.35), 0), (C("f57", 0.05), 1.0)],
})
for tag in ("Family0", "Family1", "Family2"):
    anim(tag, {
        "Worry":   [(1, 0.85), (f_trap - 2, 0.85), (f_trap + 20, 1.0), (C("wall"), 1.0), (C("step", -1.0), 0.7), (C("f57", -0.4), 0.7), (C("f57", -0.2), 0)],
        "BrowsUp": [(f_trap - 2, 0.0), (f_trap + 4, 1.0), (f_trap + 26, 0.4), (C("wall"), 0.2), (C("f57", -0.35), 0), (C("f57"), 0.35)],
        "Smile":   [(C("f57", -0.35), 0), (C("f57", 0.05), 1.0 if tag != "Family0" else 0.9)],
    })
bpy.ops.wm.save_mainfile()
print("faces animated; trapped frame", f_trap)
