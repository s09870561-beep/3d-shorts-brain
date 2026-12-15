"""Re-time the whole project from the old VO to the new VO (word-anchored piecewise-linear time warp)."""
import bpy, json, re, difflib
AUD = r"D:\3d shorts\audio"
OLD = json.load(open(AUD + r"\vo_words.json", encoding="utf-8"))
NEW = json.load(open(AUD + r"\VO_main_v2_words.json", encoding="utf-8"))
NUM = {"57": "fiftyseven", "1964": "nineteensixtyfour", "145": "onefortyfive", "3rd": "third"}
def tok(w):
    s = re.sub(r"[^a-z0-9']", "", w.lower()); return NUM.get(s, s)
a, b = [tok(x["w"]) for x in OLD], [tok(x["w"]) for x in NEW]
sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
anchors = [(0.0, 0.0)]
for blk in sm.get_matching_blocks():
    for k in range(blk.size):
        o, n = OLD[blk.a + k]["s"], NEW[blk.b + k]["s"]
        if o > anchors[-1][0] + 0.05 and n > anchors[-1][1] + 0.02:
            anchors.append((o, n))
old_tail = 52.433 - OLD[-1]["e"]                       # finale + loop shot after the last word
anchors.append((OLD[-1]["e"], NEW[-1]["e"]))
anchors.append((52.433, NEW[-1]["e"] + old_tail))
def warp_t(t):
    if t <= anchors[0][0]: return t
    for (o0, n0), (o1, n1) in zip(anchors, anchors[1:]):
        if t <= o1: return n0 + (t - o0) * (n1 - n0) / (o1 - o0)
    o0, n0 = anchors[-1]; return n0 + (t - o0)
def warp_f(f):  # frame (1-based, 30 fps) -> frame
    return 1 + warp_t((f - 1) / 30.0) * 30.0

if __name__ == "__main__" or True:
    n_keys = 0
    for act in bpy.data.actions:
        if act.name.startswith(("TOON_", "MXA_")): continue
        try: fcs = list(act.fcurves)
        except Exception:
            fcs = []
            for lay in act.layers:
                for st in lay.strips:
                    for cb in st.channelbags: fcs += list(cb.fcurves)
        for fc in fcs:
            for k in fc.keyframe_points:
                k.handle_left.x = warp_f(k.handle_left.x); k.handle_right.x = warp_f(k.handle_right.x)
                k.co.x = warp_f(k.co.x); n_keys += 1
            fc.update()
    for ps in bpy.data.particles:
        fs, fe = ps.frame_start, ps.frame_end
        ps.frame_end = warp_f(fe); ps.frame_start = warp_f(fs)
    for o in bpy.data.objects:
        for m in o.modifiers:
            if m.type == 'PARTICLE_SYSTEM':
                s = m.particle_system.settings; pc = m.particle_system.point_cache
                pc.frame_start = max(1, int(s.frame_start) - 1); pc.frame_end = int(s.frame_end + s.lifetime * 1.5) + 2
    sc = bpy.context.scene
    sc.frame_end = int(round(warp_f(sc.frame_end)))
    json.dump({"anchors": anchors}, open(r"D:\3d shorts\tunnel57\scripts\timewarp_anchors.json", "w"))
    print("warped keys:", n_keys, "anchors:", len(anchors), "new end frame:", sc.frame_end)
