# bg: is apply(f) a pure function of f?  Fingerprint the scene after apply(f) reached sequentially (from f-1)
# and after jumping from far frames; print every property that differs.
#   blender -b cactus.blend --python purity_test.py -- <step>
import bpy, sys, numpy as np
g = {"__name__": "cactus_bg"}
exec(open("D:/3d shorts/cactus/scripts/bg_init.py", encoding="utf-8").read(), g)
sc = bpy.context.scene
step = int(sys.argv[sys.argv.index("--") + 1]) if "--" in sys.argv else 10

def fp():
    out = {}
    for o in bpy.data.objects:
        out[o.name + ".hide"] = o.hide_render
        if o.hide_render: continue
        out[o.name + ".mw"] = tuple(round(x, 5) for r in o.matrix_world for x in r)
        if o.type == "MESH" and len(o.data.vertices) < 400000:
            co = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", co)
            out[o.name + ".co"] = round(float(np.abs(co).sum()), 4)
        if o.type == "LIGHT": out[o.name + ".E"] = round(o.data.energy, 4)
        if o.type == "FONT": out[o.name + ".body"] = o.data.body
        for m in o.modifiers: out[o.name + ".mod." + m.name] = m.show_render
    for k in sc.keys():
        v = sc[k]
        if isinstance(v, (int, float)): out["prop." + k] = round(float(v), 5)
    c = bpy.data.objects["Camera"].data
    out["cam"] = (round(c.lens, 4), round(c.dof.focus_distance, 5), round(c.dof.aperture_fstop, 4))
    for k in ("SPINE_BEND",): out["ns." + k] = g.get(k)
    return out

def at(f):
    sc.frame_set(int(f)); g["apply"](float(f)); bpy.context.view_layer.update(); return fp()

bad = {}
frames = list(range(2, 895, step))
for f in frames:
    at(f - 1); ref = at(f)
    for src in (1, 250, 300, 460, 560, 640, 720, 870, 894):
        if abs(src - f) < 2: continue
        at(src); got = at(f)
        for k in set(ref) | set(got):
            if ref.get(k) != got.get(k):
                bad.setdefault(k, []).append((f, src, str(ref.get(k))[:40], str(got.get(k))[:40]))
for k, v in sorted(bad.items(), key=lambda x: -len(x[1])):
    print("LEAK", k, len(v), v[:3])
print("PURITY DONE", len(bad), "leaking keys over", len(frames), "frames")
