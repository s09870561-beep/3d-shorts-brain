"""RETIME: the scene is authored on the original VO timeline; this maps every time-based thing onto the
locked v2 VO through the 270 word anchors (piecewise linear between word starts). exec'd last, before baking.
Remaps: keyframes (+handles) of every non-clip action, NLA strip placement/length, particle emission windows,
timeline markers, scene length."""
import bpy, json, re, difflib

VO_OLD = ROOT + r"\vo\bunker_vo_LOCKED_words.json"
VO_NEW = ROOT + r"\vo\bunker_vo_LOCKED_v2_words.json"
A = json.load(open(VO_OLD, encoding="utf-8")); B = json.load(open(VO_NEW, encoding="utf-8"))
nrm = lambda w: re.sub(r"[^a-z']", "", w["w"].lower())
sm = difflib.SequenceMatcher(None, [nrm(w) for w in A], [nrm(w) for w in B], autojunk=False)
ANCH = [(A[i]["s"] * 30 + 1, B[j]["s"] * 30 + 1) for a, b, n in sm.get_matching_blocks() for i, j in zip(range(a, a + n), range(b, b + n))]
ANCH = [(1.0, 1.0)] + [p for p in ANCH if p[0] > 1.5]
OLD_END, NEW_END = A[-1]["e"] * 30 + 1, B[-1]["e"] * 30 + 1
ANCH.append((OLD_END, NEW_END))

def M(f):
    if f <= ANCH[0][0]: return f
    if f >= ANCH[-1][0]: return f - ANCH[-1][0] + ANCH[-1][1]
    lo, hi = 0, len(ANCH) - 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if ANCH[mid][0] <= f: lo = mid
        else: hi = mid
    (a0, b0), (a1, b1) = ANCH[lo], ANCH[hi]
    return b0 + (f - a0) * (b1 - b0) / (a1 - a0) if a1 > a0 else b0

CLIP_PREFIX = ("DAD_", "MOM_", "KID_", "NEIGHBOUR_", "Take 001")
def all_fcurves(act):
    try: return list(act.fcurves)
    except AttributeError:
        return [fc for l in act.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]

done = set(); n_keys = 0
ids = []
for coll in (bpy.data.objects, bpy.data.meshes, bpy.data.curves, bpy.data.lights, bpy.data.cameras, bpy.data.materials,
             bpy.data.node_groups, bpy.data.worlds, bpy.data.scenes, bpy.data.textures, bpy.data.particles):
    for idb in coll:
        ids.append(idb)
        nt = getattr(idb, "node_tree", None)
        if nt: ids.append(nt)
for idb in ids:
    ad = getattr(idb, "animation_data", None)
    if not ad: continue
    act = ad.action
    if act and act.name not in done and not act.name.startswith(CLIP_PREFIX):
        done.add(act.name)
        for fc in all_fcurves(act):
            for k in fc.keyframe_points:
                x = k.co.x; nx = M(x)
                k.handle_left.x = M(k.handle_left.x); k.handle_right.x = M(k.handle_right.x); k.co.x = nx
                n_keys += 1
            fc.update()
    for tr in ad.nla_tracks:
        for st in tr.strips:
            s0, s1 = st.frame_start, st.frame_end
            n0, n1 = M(s0), M(s1)
            if s1 > s0: st.scale = st.scale * (n1 - n0) / (s1 - s0)
            st.frame_start_ui = n0

for ps in bpy.data.particles:
    a, b = M(ps.frame_start), M(ps.frame_end)
    ps.frame_end = max(ps.frame_end, b); ps.frame_start = a; ps.frame_end = b
for mk in sc.timeline_markers: mk.frame = round(M(mk.frame))
sc.frame_end = int(round(NEW_END + 1.5 * 30))
RETIMED = True
print(f"RETIME: {len(ANCH)} anchors, {n_keys} keys in {len(done)} actions, scene now f1-{sc.frame_end}")
