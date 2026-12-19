"""S01-S03 (f1-103): fingertip push-in, thread whips out on "cell" (f11), chase up, low wide "taller than you".
Cues from dna_timestamps.json. exec in Blender after g1_thread, e1_pose. Re-runnable: clears its own keys first."""
import bpy, json, math, mathutils
V = mathutils.Vector
TS = json.load(open(r"D:\3d shorts\dna\dna_timestamps.json"))
CUE = TS["cues"]
e1 = bpy.app.driver_namespace["dna_e1"]; g1 = bpy.app.driver_namespace["dna_g1"]
sc = bpy.context.scene


def rig_camera():
    rig = bpy.data.objects.get("CAM_RIG_MASTER")
    if rig is None:
        rig = bpy.data.objects.new("CAM_RIG_MASTER", None); rig.empty_display_size = 0.3
        bpy.data.collections["07_Camera"].objects.link(rig)
    cd = bpy.data.cameras.get("CAM_MAIN") or bpy.data.cameras.new("CAM_MAIN")
    cam = bpy.data.objects.get("CAM_MAIN") or bpy.data.objects.new("CAM_MAIN", cd)
    if cam.name not in bpy.data.collections["07_Camera"].objects:
        bpy.data.collections["07_Camera"].objects.link(cam)
    cam.parent = rig; cam.location = (0, 0, 0); cam.rotation_euler = (0, 0, 0)
    cd.sensor_fit = "AUTO"; cd.clip_start = 0.01; cd.clip_end = 5000
    sc.camera = cam
    return rig, cam


def look(rig, cam, frame, pos, target, lens, interp="BEZIER", roll=0.0):
    rig.location = pos
    q = (V(target) - V(pos)).to_track_quat("-Z", "Y")
    if roll:
        q = q @ mathutils.Quaternion((0, 0, 1), math.radians(roll))
    rig.rotation_mode = "QUATERNION"; rig.rotation_quaternion = q
    cam.data.lens = lens
    for path in ("location", "rotation_quaternion"):
        rig.keyframe_insert(path, frame=frame)
    cam.data.keyframe_insert("lens", frame=frame)
    for fc in fcurves(rig) + fcurves(cam.data):
        for kp in fc.keyframe_points:
            if int(round(kp.co.x)) == frame:
                kp.interpolation = interp


def fcurves(idb):
    ad = idb.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    if hasattr(act, "fcurves") and len(getattr(act, "fcurves", [])):
        return list(act.fcurves)
    out = []
    for layer in getattr(act, "layers", []):          # Blender 4.4+/5.x slotted actions
        for strip in layer.strips:
            for cb in strip.channelbags:
                out += list(cb.fcurves)
    return out


def clear_range(idb, f0, f1):
    for fc in fcurves(idb):
        for kp in [k for k in fc.keyframe_points if f0 <= k.co.x <= f1][::-1]:
            fc.keyframe_points.remove(kp)


def ease(idb, f, kind):
    """kind: 'expo_in', 'expo_out', 'linear', 'const' on the key at frame f"""
    for fc in fcurves(idb):
        for kp in fc.keyframe_points:
            if int(round(kp.co.x)) == f:
                if kind == "linear": kp.interpolation = "LINEAR"
                elif kind == "const": kp.interpolation = "CONSTANT"
                else:
                    kp.interpolation = "EXPO"; kp.easing = "EASE_IN" if kind == "expo_in" else "EASE_OUT"


def thread_keys():
    ob = bpy.data.objects["THREAD_S01"]; md = ob.modifiers["DNA"]
    path, ident = g1["socket_path"](md, "Trim End")
    slot = getattr(md.properties.inputs, ident)
    clear_range(ob, -10000, 10000)
    # (frame, trim): whip out on "cell", chase up through S02, finish coiling over the head by f84
    for f, v in [(1, 0.0), (10, 0.0), (11, 0.04), (20, 0.16), (38, 0.30), (63, 0.80), (84, 1.0)]:
        slot.value = v; ob.keyframe_insert(path, frame=f)
    ease(ob, 11, "expo_out"); ease(ob, 20, "linear"); ease(ob, 38, "expo_out"); ease(ob, 63, "expo_out")
    ob.hide_render = False


def eric_keys():
    a = e1["rig"](); clear_range(a, 1, 110)
    import json as J
    P = J.load(open(r"D:\3d shorts\dna\scripts\poses.json"))["fingertip_up"]
    def base():
        for pb in a.pose.bones:
            pb.rotation_quaternion = P.get(pb.name, (1, 0, 0, 0)); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
        bpy.context.view_layer.update()
    REACT = ["spine_01_03", "spine_02_04", "spine_03_05", "neck_06", "head_07", "shoulder_r_048", "shoulder_l_023",
             "upperarm_l_024", "lowerarm_l_025"]
    keyset = list(P.keys()) + REACT
    base(); e1["key"](1, keyset); e1["key"](9, keyset)            # calm, then 2 f anticipation before the whip
    base(); e1["twist"]("spine_03_05", -2, (1, 0, 0)); e1["twist"]("head_07", 3, (1, 0, 0)); e1["key"](11, keyset)
    # flinch f42 (3 f anticipation f39): head snaps back, shoulders up a touch, left hand lifts
    base(); e1["key"](39, keyset)
    base(); e1["twist"]("spine_03_05", -6, (1, 0, 0)); e1["twist"]("neck_06", -8, (1, 0, 0)); e1["twist"]("head_07", -14, (1, 0, 0))
    e1["aim"]("upperarm_l_024", (0.25, -0.15, -0.95)); e1["aim"]("lowerarm_l_025", (0.05, -0.75, 0.2)); e1["key"](42, keyset)
    # settle, then lean back and look up at the coil (S03) f64-80, hold
    base(); e1["twist"]("spine_02_04", -4, (1, 0, 0)); e1["twist"]("neck_06", -10, (1, 0, 0)); e1["twist"]("head_07", -12, (1, 0, 0))
    e1["aim"]("upperarm_l_024", (0.22, -0.1, -0.97)); e1["key"](52, keyset)
    base(); e1["twist"]("spine_02_04", -9, (1, 0, 0)); e1["twist"]("spine_03_05", -6, (1, 0, 0)); e1["twist"]("neck_06", -14, (1, 0, 0))
    e1["twist"]("head_07", -22, (1, 0, 0)); e1["twist"]("head_07", 10, (0, 0, 1))
    e1["aim"]("upperarm_l_024", (0.2, -0.05, -0.98)); e1["key"](80, keyset); e1["key"](103, keyset)


def camera_keys(rig, cam):
    clear_range(rig, 1, 110); clear_range(cam.data, 1, 110)
    tip = V(sc["fingertip"])
    # S01 f1-37: 50 mm push in on the raised fingertip (already moving on f1)
    # v2: finger AND his whole face in frame (v1 cut the face in half)
    look(rig, cam, 1, tip + V((0.16, -1.15, 0.0)), tip + V((0.09, 0.10, 0.03)), 50, "LINEAR")
    look(rig, cam, 37, tip + V((0.13, -0.85, 0.01)), tip + V((0.08, 0.10, 0.06)), 50, "CONSTANT")
    # S02 f38-63: cut to 24 mm by the face, whip-tilt up chasing the tip, 2 f overshoot
    face = V((0.0, -0.05, 1.62))
    look(rig, cam, 38, face + V((0.32, -0.55, -0.18)), tip + V((-0.05, -0.1, 0.25)), 24, "EXPO")
    look(rig, cam, 58, face + V((0.30, -0.52, -0.22)), V((-0.42, -0.35, 2.25)), 24, "BEZIER")
    look(rig, cam, 60, face + V((0.30, -0.52, -0.22)), V((-0.45, -0.35, 2.32)), 24, "BEZIER")
    look(rig, cam, 63, face + V((0.30, -0.52, -0.22)), V((-0.44, -0.35, 2.29)), 24, "CONSTANT")
    ease(rig, 38, "expo_in")
    # S03 f64-103: 35 mm low wide, slow ease out, hold f94-103
    # v2: closer low angle, 24 mm, the coil towers over him; slow push instead of a still hold
    look(rig, cam, 64, V((0.95, -2.10, 0.35)), V((-0.10, 0, 1.55)), 24, "BEZIER")
    look(rig, cam, 103, V((0.80, -1.85, 0.42)), V((-0.10, 0, 1.60)), 24, "BEZIER")


def build():
    rig, cam = rig_camera()
    thread_keys(); eric_keys(); camera_keys(rig, cam)
    return rig, cam
