"""Per-frame Gate-4 audit of the animated cave.blend (never saves):
 - overlays (peach outlines, 10 FEET text/bracket) inside the 9:16 safe zone whenever visible
 - arrows / dust puffs / steam never cropped by the frame edge (top especially)
 - hero payoffs inside the safe zone during their payoff windows
blender -b cave.blend --python cv_check.py -- [step=2]"""
import bpy, sys, os, json
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cv_cam as CM, cv_set as S

a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
STEP = int(a[0]) if a else 2
sc = bpy.context.scene; N = sc.frame_end; Z = CM.ZONE
cap = bpy.data.objects["CHIMNEY_Cap"]
CAPTOP = max((cap.matrix_world @ Vector(c)).z for c in cap.bound_box)
import cv_campath as CP
PAYOFF = [(a_, min(b_, N), h_) for a_, b_, h_ in CP.PAYOFF]


def box_pts(pts):
    pr = [p for p in CM.project(pts) if p[2] > 0]
    return (min(p[0] for p in pr), max(p[0] for p in pr), min(p[1] for p in pr), max(p[1] for p in pr)) if pr else None


def obj_box(o, shrink=1.0):
    if o.type == "EMPTY" and o.instance_collection: return CM.obj_screen_box([o])
    mw = o.matrix_world; bb = [Vector(c) for c in o.bound_box]
    if shrink != 1.0:
        c = sum(bb, Vector()) / 8; bb = [c + (v - c) * shrink for v in bb]
    return box_pts([mw @ v for v in bb])


def union(bs):
    bs = [b for b in bs if b]
    return (min(b[0] for b in bs), max(b[1] for b in bs), min(b[2] for b in bs), max(b[3] for b in bs)) if bs else None


def inz(b, m=0.0): return b[0] >= Z[0] - m and b[1] <= Z[1] + m and b[2] >= Z[2] - m and b[3] <= Z[3] + m
def inframe(b): return b[0] >= 0.0 and b[1] <= 1.0 and b[2] >= 0.0 and b[3] <= 1.0


viol = {}
def add(kind, name, f, b):
    k = (kind, name); v = viol.setdefault(k, {"frames": [], "worst": None})
    v["frames"].append(f); v["worst"] = b if v["worst"] is None else (min(v["worst"][0], b[0]), max(v["worst"][1], b[1]), min(v["worst"][2], b[2]), max(v["worst"][3], b[3]))


frames = list(range(1, N + 1, STEP)) + [N]
for f in frames:
    sc.frame_set(f)
    for o in bpy.data.objects:
        if o.hide_render: continue
        n = o.name
        if n.startswith(("FXA_Peach", "OVL_10FT")):
            if n.startswith("FXA_Peach") and o.get("alpha", 1.0) < 0.05: continue
            if n.startswith("OVL") and o.scale.x < 0.3: continue
            b = obj_box(o)
            if b and not inz(b, 0.005): add("overlay_outside_zone", n, f, b)
        elif n.startswith(("FXA_Arrow", "FXA_Puff", "FXA_Steam")):
            if n.startswith("FXA_Arrow") and o.scale.x < 0.3: continue
            if n.startswith(("FXA_Puff", "FXA_Steam")) and o.get("fade", 1.0) < 0.08: continue
            b = obj_box(o, 0.6 if n.startswith("FXA_Puff") else 1.0)
            if b and b[2] < 0.0: add("TOP_CROP", n, f, b)
            elif b and not inframe(b): add("edge_crop", n, f, b)
    for f0, f1, heroes in PAYOFF:
        if not (f0 <= f <= f1): continue
        bs = []
        for h in heroes:
            if h.startswith("@"): bs.append(box_pts(CP.hero_points(h, CAPTOP))); continue
            for o in bpy.data.objects:
                if o.name.startswith(h) and not o.hide_render: bs.append(obj_box(o))
        b = union(bs)
        if b and not inz(b): add("hero_outside_zone", f"{f0}-{f1}:" + "+".join(heroes), f, b)

def spans(fs):
    out = []; s = p = fs[0]
    for x in fs[1:]:
        if x - p > STEP: out.append((s, p)); s = x
        p = x
    out.append((s, p)); return out

rep = {f"{k[0]} | {k[1]}": {"spans": spans(v["frames"]), "n": len(v["frames"]), "worst_box": [round(x, 3) for x in v["worst"]]} for k, v in viol.items()}
print("CHECK_FRAMES", len(frames), "violations", len(rep))
for k, v in sorted(rep.items()): print("CHECK", k, json.dumps(v))
json.dump(rep, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "g2logs", "check_g4.json"), "w"), indent=1)
