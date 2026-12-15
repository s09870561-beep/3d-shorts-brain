"""v4 polish: power hook (dolly-zoom, flash, debris, dutch tilt, shake), vertigo + crash zoom, camera tilts,
jaw expressions, face/rim lighting, focus lock, brighter sky, fabric shading, eased character motion."""
exec(open(r"D:\3d shorts\tunnel57\scripts\t57_common.py").read())
import bpy, math, random
from mathutils import Vector
random.seed(64)
sc = bpy.context.scene
O = bpy.data.objects
rig, tgt, cam = O["CamRig"], O["CamTarget"], O["Cam"]; cd = cam.data

def clear_range(idb, path, f0, f1, idx=None):
    for fc in fcurves(idb):
        if fc.data_path != path or (idx is not None and fc.array_index != idx): continue
        kp = fc.keyframe_points
        for i in reversed(range(len(kp))):
            if f0 <= kp[i].co[0] <= f1: kp.remove(kp[i])
        fc.update()

def K(f, r=None, g=None, lens=None, roll=None, fs=None):
    f = int(f)
    if r is not None: rig.location = r; rig.keyframe_insert("location", frame=f)
    if g is not None: tgt.location = g; tgt.keyframe_insert("location", frame=f)
    if lens is not None: cd.lens = lens; cd.keyframe_insert("lens", frame=f)
    if roll is not None: cam.rotation_euler[2] = math.radians(roll); cam.keyframe_insert("rotation_euler", index=2, frame=f)
    if fs is not None: cd.dof.aperture_fstop = fs; cd.keyframe_insert("dof.aperture_fstop", frame=f)

def shake(f0, amp, frames=12):
    clear_range(cam, "location", f0 - 1, f0 + frames + 1)
    cam.location = (0, 0, 0); cam.keyframe_insert("location", frame=f0 - 1)
    for i in range(1, frames + 1):
        a = amp * (1 - i / frames) ** 2
        cam.location = (random.uniform(-a, a), random.uniform(-a, a), 0); cam.keyframe_insert("location", frame=f0 + i)
    cam.location = (0, 0, 0); cam.keyframe_insert("location", frame=f0 + frames + 1)

# ============ 1. POWER HOOK: breakthrough as a dolly-zoom (vertigo) + flash + dutch tilt
burst = C("east", -0.05)
h0, h1 = C("east", -0.55), C("outhouse1", 0.25)
for p in ("location",): clear_range(rig, p, h0, h1); clear_range(tgt, p, h0, h1)
clear_range(cd, "lens", h0, h1); clear_range(cam, "rotation_euler", h0, h1)
HOLE = Vector((36.25, 0.6, -0.2))
def vertigo(f, lens, roll, lift=0.0):
    d = 6.0 * lens / 24.0                              # keeps the hole the same size on screen
    K(f, HOLE + Vector((-0.4, -d, 0.6 + lift)), HOLE + Vector((0, 0, 0.3 + lift)), lens, roll)
vertigo(h0, 70, 0)                                     # long lens, far: compressed, tense
vertigo(burst - 4, 55, -2)
vertigo(burst + 4, 22, -7)                             # SNAP to wide & close on the burst: world stretches
vertigo(burst + 16, 20, -5, 0.9)                       # ride up with the debris
K(C("east", 0.9), (35.0, -8.0, 1.2), (36.2, 1.8, 1.0), 26, -2)
K(h1, (35.0, -7.6, 1.4), (36.2, 2.0, 1.1), 30, 0)
shake(burst, 0.32, 16)
# flash + light burst from the hole
fl = bpy.data.lights.get("BurstFlash") or bpy.data.lights.new("BurstFlash", 'POINT')
flo = O.get("BurstFlash") or bpy.data.objects.new("BurstFlash", fl)
if flo.name not in bpy.data.collections["FX"].objects: bpy.data.collections["FX"].objects.link(flo)
flo.location = HOLE + Vector((0, -0.4, 0.6)); fl.color = (1.0, 0.78, 0.5); fl.shadow_soft_size = 0.5
fl.animation_data_clear()
for f, e in ((1, 0), (burst - 1, 0), (burst, 60000), (burst + 3, 25000), (burst + 12, 0)):
    fl.energy = e; fl.keyframe_insert("energy", frame=f)
for ps in bpy.data.particles:
    if ps.name in ("BreakCrumbs", "BreakDust"):
        ps.count = int(ps.count * 2.2); ps.normal_factor *= 1.5; ps.factor_random *= 1.3
        ps.frame_start = burst - 2; ps.frame_end = burst + 10
# hook clip for the cold open: 82 frames ending ~2 s after the burst
HOOK_START = burst - 28

# ============ 2. FOCAL LENGTH: vertigo on "nine meters", crash zoom on "too late"
n0, n1 = C("nine", -0.35), C("nine", 0.5)
clear_range(rig, "location", n0 + 1, n1 - 1); clear_range(tgt, "location", n0 + 1, n1 - 1); clear_range(cd, "lens", n0 + 1, n1 - 1)
K(n0 + 2, (-29.2, -22.0, -4.6), (-29.6, 1.0, -4.8), 60, 4)
K(n1, (-29.2, -7.8, -4.6), (-29.6, 1.0, -4.8), 22, 0)
lt = C("late", 0.0)
K(lt - 2, lens=27); K(lt + 2, lens=46); K(lt + 26, lens=40)

# ============ 9. CAMERA TILTING (dutch) on tension beats
for f, r in ((C("caves", -0.1), 0), (C("caves", 0.15), -8), (C("caves", 0.6), 5), (C("boards", -0.4), 0),
             (C("guards", -0.3), -3), (C("crawl", -0.8), 4), (C("second", 0.05), -9), (C("too", -0.1), 6), (C("thats", -0.2), 0)):
    K(f, roll=r)
shake(C("caves", 0.0), 0.12, 12)

# smooth camera curves (keyframe appearance) except the hard-cut holds
for idb in (rig, tgt, cd, cam):
    for fc in fcurves(idb):
        if fc.data_path not in ("location", "lens", "rotation_euler", "dof.aperture_fstop"): continue
        if idb is cam and fc.data_path == "location": continue
        for k in fc.keyframe_points:
            if k.interpolation != 'CONSTANT':
                k.interpolation = 'BEZIER'; k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
        fc.update()

# ============ 2b. FACIAL EXPRESSIONS (jaw): gasp, shout, joy
def jaw(tag, keys):
    r = O.get(f"TOON{tag}.Rig")
    if not r: return
    jb = next(b for b in r.pose.bones if b.name.startswith("CC_Base_JawRoot") and "scaleComp" not in b.name)
    jb.rotation_mode = 'XYZ'
    path = f'pose.bones["{jb.name}"].rotation_euler'
    if r.animation_data and r.animation_data.action:
        for fc in list(fcurves(r)):
            if fc.data_path == path:
                kp = fc.keyframe_points
                for i in reversed(range(len(kp))): kp.remove(kp[i])
    jb.rotation_euler = (0, 0, 0); jb.keyframe_insert("rotation_euler", index=2, frame=1)
    for f, deg in keys:
        jb.rotation_euler[2] = math.radians(deg); jb.keyframe_insert("rotation_euler", index=2, frame=int(f))
cv = C("caves")
jaw("Digger", [(cv - 2, 0), (cv + 3, 24), (cv + 20, 18), (cv + 32, 0),                     # gasp at the cave-in
               (burst - 2, 0), (burst + 4, 20), (burst + 22, 8), (burst + 34, 0),            # breakthrough shout
               (C("f57", -0.3), 0), (C("f57", 0.0), 14), (C("second", -0.2), 8)])            # joy / sob at the reunion
for t in ("Family0", "Family1", "Family2"):
    jaw(t, [(C("f57", -0.3), 0), (C("f57", 0.05), 16 if t != "Family2" else 22), (C("second", -0.2), 9)])
for t in ("Guard1", "Soldier0", "Soldier1", "Soldier2"):
    jaw(t, [(C("second", -0.4), 0), (C("second", -0.1), 26), (C("too", -0.1), 20), (C("too", 0.4), 6)])  # shouting

# ============ 3. LIGHTING that tracks the hero: face fill underground + reunion rim
def follow_light(name, typ, parent, off, col, keys, size=1.0):
    d = bpy.data.lights.get(name) or bpy.data.lights.new(name, typ)
    o = O.get(name) or bpy.data.objects.new(name, d)
    if o.name not in bpy.data.collections["Lights"].objects: bpy.data.collections["Lights"].objects.link(o)
    o.parent = parent; o.location = off; d.color = col
    if typ == 'AREA': d.size = size
    d.animation_data_clear()
    for f, e in keys: d.energy = e; d.keyframe_insert("energy", frame=int(f))
    return o
dig = O["Digger"]
under = [(1, 0), (C("straight", -0.3), 0), (C("straight"), 60), (C("east", -0.3), 60), (C("east", 0.2), 0)]
follow_light("FaceFill", 'POINT', dig, (0.6, -0.9, 0.5), (1.0, 0.78, 0.6), under)
reu = [(1, 0), (C("f57", -0.2), 0), (C("f57"), 260), (C("second", 0.2), 260), (C("second", 0.3), 0)]
follow_light("ReunionKey", 'AREA', O["Family0"], (0.3, -1.6, 1.2), (1.0, 0.82, 0.62), reu, 1.5)
follow_light("ReunionRim", 'POINT', O["Family0"], (-0.4, 1.4, 1.0), (0.75, 0.85, 1.0), [(f, e * 0.6) for f, e in reu])

# ============ 7. CAMERA LOCK: focus locked onto the digger's face in close shots, else the camera target
ft = O.get("FocusTarget") or bpy.data.objects.new("FocusTarget", None)
if ft.name not in bpy.data.collections["CameraRig"].objects: bpy.data.collections["CameraRig"].objects.link(ft)
ft.constraints.clear()
c1 = ft.constraints.new('COPY_LOCATION'); c1.target = tgt
c2 = ft.constraints.new('COPY_LOCATION'); c2.target = O["TOONDigger.Rig"]; c2.subtarget = next(b.name for b in O["TOONDigger.Rig"].data.bones if b.name.startswith("CC_Base_Head") and "scaleComp" not in b.name)
c2.influence = 0; c2.keyframe_insert("influence", frame=1)
for a, b in ((C("straight", 0.1), C("deeper")), (C("crawl", -0.3), C("months", -0.3)), (C("f57", -0.1), C("second", -0.1))):
    c2.influence = 0; c2.keyframe_insert("influence", frame=a - 6)
    c2.influence = 1; c2.keyframe_insert("influence", frame=a)
    c2.influence = 1; c2.keyframe_insert("influence", frame=b - 6)
    c2.influence = 0; c2.keyframe_insert("influence", frame=b)
cd.dof.focus_object = ft

# ============ 4. SKY BRIGHTNESS
wt = sc.world.node_tree
for fc in fcurves(wt):
    if '"BG"' in fc.data_path and 'inputs[1]' in fc.data_path:
        for k in fc.keyframe_points:
            v = k.co[1] * 1.3 if k.co[1] >= 1.0 else max(1.15, k.co[1])
            k.co[1] = v; k.handle_left[1] = v; k.handle_right[1] = v
        fc.update()
ramp = next((n for n in wt.nodes if n.type == 'VALTORGB' and n.color_ramp.elements[0].color[2] > 0.9), None)
if ramp:
    ramp.color_ramp.elements[0].color = (0.88, 0.95, 1.0, 1); ramp.color_ramp.elements[1].color = (0.40, 0.66, 1.0, 1)

# ============ 5/6. CLOTHING QUALITY: fabric weave micro-bump + sheen + softer roughness
CLOTH = ("lambert3SG", "lambert4", "lambert7", "Z_SkirtWool", "lambert5")
done = 0
for m in bpy.data.materials:
    if not m.use_nodes or not m.name.startswith(CLOTH): continue
    t = m.node_tree; b = next((n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if not b or any(n.label == "weave" for n in t.nodes): continue
    try:
        b.inputs['Sheen Weight'].default_value = 0.35; b.inputs['Sheen Roughness'].default_value = 0.4
    except Exception: pass
    if not b.inputs['Roughness'].is_linked: b.inputs['Roughness'].default_value = 0.78
    tc = t.nodes.new('ShaderNodeTexCoord'); wv1 = t.nodes.new('ShaderNodeTexWave'); wv2 = t.nodes.new('ShaderNodeTexWave')
    for wv, d in ((wv1, 'X'), (wv2, 'Y')):
        wv.label = "weave"; wv.wave_type = 'BANDS'; wv.bands_direction = d; wv.inputs['Scale'].default_value = 420; t.links.new(tc.outputs['Object'], wv.inputs['Vector'])
    mx = t.nodes.new('ShaderNodeMath'); mx.operation = 'MULTIPLY'; t.links.new(wv1.outputs['Fac'], mx.inputs[0]); t.links.new(wv2.outputs['Fac'], mx.inputs[1])
    nz = t.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 9; nz.inputs['Detail'].default_value = 3; t.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    ad = t.nodes.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = 0.35
    t.links.new(nz.outputs['Fac'], ad.inputs[0]); t.links.new(mx.outputs[0], ad.inputs[2])
    bp = t.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.12; bp.inputs['Distance'].default_value = 0.004
    t.links.new(ad.outputs[0], bp.inputs['Height'])
    if b.inputs['Normal'].is_linked: t.links.new(b.inputs['Normal'].links[0].from_socket, bp.inputs['Normal'])
    t.links.new(bp.outputs[0], b.inputs['Normal']); done += 1
print("cloth materials upgraded:", done)

# ============ 8. KEYFRAME APPEARANCE: eased (ease-in/out) character travel instead of robotic linear
ROOTS = ["Digger", "Guard1", "Guard2"] + [f"Escapee{i}" for i in range(9)] + [f"Soldier{i}" for i in range(3)] + [f"Ped{i}" for i in range(4)]
for n in ROOTS:
    o = O.get(n)
    if not o: continue
    for fc in fcurves(o):
        if fc.data_path not in ("location", "rotation_euler"): continue
        kp = fc.keyframe_points
        for i, k in enumerate(kp):
            if k.interpolation == 'CONSTANT': continue
            nxt = kp[i + 1].co[0] if i + 1 < len(kp) else k.co[0] + 99
            if nxt - k.co[0] > 3:                       # leave 1-frame teleport keys alone
                k.interpolation = 'BEZIER'; k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
        fc.update()
import json
json.dump({"hook_start": HOOK_START, "burst": burst}, open(r"D:\3d shorts\tunnel57\scripts\hook_range.json", "w"))
bpy.ops.wm.save_mainfile()
print("v4 polish ok; hook frames", HOOK_START, "-", HOOK_START + 81, "burst", burst)
