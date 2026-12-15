# Meteor reel - S06 (f448-535) "Two minutes. Forty-four kids run to the window to look."
# Exterior push-in on window W1; kids crowd the glass. Hero frame f520 ("look").
import bpy, math, random
from mathutils import Vector, Euler
exec(open(r"D:\3d shorts\meteor\scripts\m12_kids.py").read())

D = bpy.data; sc = bpy.context.scene

# ---------- shirt palette (multiply a palette colour onto the brightened texture) ----------
m = D.materials['mat7mat']; nt = m.node_tree
b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
if not any(n.name == 'SHIRT_PAL' for n in nt.nodes):
    tex = b.inputs['Base Color'].links[0].from_socket
    oi = nt.nodes.new('ShaderNodeObjectInfo'); oi.location = (-900, 700)
    ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.name = 'SHIRT_PAL'; ramp.location = (-700, 700)
    ramp.color_ramp.interpolation = 'CONSTANT'
    pal = [(0.08, 0.10, 0.22), (0.30, 0.06, 0.07), (0.45, 0.46, 0.48), (0.70, 0.70, 0.68), (0.10, 0.22, 0.14),
           (0.55, 0.38, 0.12), (0.18, 0.26, 0.42), (0.12, 0.12, 0.13)]
    els = ramp.color_ramp.elements
    els[0].color = (*pal[0], 1); els[1].position = 1 / len(pal); els[1].color = (*pal[1], 1)
    for i, c in enumerate(pal[2:], start=2):
        e = els.new(i / len(pal)); e.color = (*c, 1)
    nt.links.new(oi.outputs['Random'], ramp.inputs[0])
    bc = nt.nodes.new('ShaderNodeBrightContrast'); bc.location = (-700, 450)
    bc.inputs['Bright'].default_value = 0.35; bc.inputs['Contrast'].default_value = -0.2
    nt.links.new(tex, bc.inputs['Color'])
    mu = nt.nodes.new('ShaderNodeMix'); mu.data_type = 'RGBA'; mu.blend_type = 'MULTIPLY'; mu.location = (-450, 600)
    mu.inputs['Factor'].default_value = 1.0
    nt.links.new(bc.outputs['Color'], mu.inputs['A']); nt.links.new(ramp.outputs['Color'], mu.inputs['B'])
    sc2 = nt.nodes.new('ShaderNodeMath'); sc2.operation = 'MULTIPLY'
    vm = nt.nodes.new('ShaderNodeVectorMath'); vm.operation = 'SCALE'; vm.location = (-250, 600)
    vm.inputs['Scale'].default_value = 1.6
    nt.links.new(mu.outputs['Result'], vm.inputs[0])
    nt.links.new(vm.outputs['Vector'], b.inputs['Base Color'])

# ---------- kids ----------
exec(open(r"D:\3d shorts\meteor\scripts\m16_wardrobe.py").read())
random.seed(520)
LOOK = Vector((-14.0, 40.0, 26.0))     # up and left, toward the hanging trail
LOOKS = KID_LOOKS
CAST = WINDOW_CAST
for name, x, y, h, lean, hands in CAST:
    yaw = 180 + random.uniform(-8, 8)
    root, rig = make_kid(name, (x, y, 0), yaw, h, 'KID_idle', offset=random.randint(0, 200), lean=lean)
    hs, hc, sk, sh, pt, face = LOOKS[name]
    style_kid(name, hs, hc, sk, sh, pt)
    set_face(name, None, **face)
    bpy.context.view_layer.update()
    pose_at_window(name, rig, x, hands, LOOK)

# ---------- warm low sun on the faces for the exterior beat ----------
sun = D.objects['L_Sun']
sc.frame_set(400)      # read the sun's default direction OUTSIDE its keyed 448-535 cheat
for fr, col, en in ((447, (1.0, 0.93, 0.84), 3.0), (448, (1.0, 0.78, 0.55), 4.5), (535, (1.0, 0.78, 0.55), 4.5), (536, (1.0, 0.93, 0.84), 3.0)):
    sun.data.color = col; sun.data.energy = en
    sun.data.keyframe_insert('color', frame=fr); sun.data.keyframe_insert('energy', frame=fr)
# cheat the low morning sun for this shot: in through the window from the side the kids look at,
# raking across the faces so the frames throw hard shadows (rotation keyed only inside 448-535)
from mathutils import Vector as V3
dirn = V3((0.22, -1.0, -0.48)).normalized()            # direction the light travels
q_s06 = dirn.to_track_quat('-Z', 'Y')
q_def = sun.rotation_quaternion.copy() if sun.rotation_mode == 'QUATERNION' else sun.rotation_euler.to_quaternion()
if sun.animation_data and sun.animation_data.action:
    pass
sun.rotation_mode = 'QUATERNION'
for fr, q in ((447, q_def), (448, q_s06), (535, q_s06), (536, q_def)):
    sun.rotation_quaternion = q; sun.keyframe_insert('rotation_quaternion', frame=fr)
for fr, col, en in ((448, (1.0, 0.80, 0.58), 6.0), (535, (1.0, 0.80, 0.58), 6.0)):
    sun.data.color = col; sun.data.energy = en
    sun.data.keyframe_insert('color', frame=fr); sun.data.keyframe_insert('energy', frame=fr)
sun.data.specular_factor = 0.35
fb = D.objects["L_Fireball"]
for fr, en in ((447, 0.0), (448, 0.0), (535, 0.0), (536, 0.0)):
    fb.data.energy = en; fb.data.keyframe_insert('energy', frame=fr)

# ---------- camera S06: patient push toward the glass (the blast's point of view) ----------
rig_c = D.objects['CAM_RIG_MASTER']; cd = D.objects['CAM_Main'].data
def key(fr, loc, rot, lens=35, focus=None):
    rig_c.location = loc; rig_c.rotation_euler = Euler([math.radians(v) for v in rot])
    rig_c.keyframe_insert('location', frame=fr); rig_c.keyframe_insert('rotation_euler', frame=fr)
    cd.lens = lens; cd.keyframe_insert('lens', frame=fr)
    if focus: cd.dof.focus_distance = focus; cd.dof.keyframe_insert('focus_distance', frame=fr)
key(448, (0.80, 3.10, 1.70), (80.5, 0, 174), lens=40, focus=3.4)
key(535, (0.66, 1.80, 1.38), (85.5, 0, 174), lens=45, focus=2.2)
# linear push inside the shot, hard cut in at 448 (previous key holds CONSTANT)
def fcurves(idb):
    act = idb.animation_data.action
    try: return list(act.fcurves)
    except Exception:
        return [fc for l in act.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
for idb in (rig_c, cd):
    for fc in fcurves(idb):
        for k in fc.keyframe_points:
            if 448 <= k.co.x < 535: k.interpolation = 'LINEAR'
            if k.co.x < 448 and all(k2.co.x <= k.co.x or k2.co.x >= 448 for k2 in fc.keyframe_points):
                k.interpolation = 'CONSTANT'
# window kids exist only for S05-S07 (they leave the glass at the drop, f598)
def vis_range(root, a, b):
    for o in [root] + list(root.children_recursive):
        if o.type != 'MESH': continue
        for fr, hid in ((1, True), (a, False), (b + 1, True)):
            o.hide_render = hid; o.hide_viewport = hid
            o.keyframe_insert('hide_render', frame=fr); o.keyframe_insert('hide_viewport', frame=fr)
for name, *_ in CAST:
    vis_range(D.objects[name], 440, 611)
print('S06 ok')

# ---------- warm bounce for the back row (light off the snow and the pane), S06 only, shadowless ----------
ob = D.objects.get('L_FaceFill')
if ob: D.objects.remove(ob, do_unlink=True)
ld = D.lights.get('L_FaceFill') or D.lights.new('L_FaceFill', 'AREA')
ld.shape = 'RECTANGLE'; ld.size = 1.6; ld.size_y = 0.5; ld.color = (1.0, 0.82, 0.64); ld.use_shadow = False; ld.specular_factor = 0.2
ob = D.objects.new('L_FaceFill', ld); D.collections['07_Lights_Cams'].objects.link(ob)
ob.location = (0.35, 0.0, 1.05); ob.rotation_euler = Vector((0, -1.0, 0.35)).to_track_quat('-Z', 'Y').to_euler()
for fr, en in ((447, 0.0), (448, 9.0), (535, 9.0), (536, 0.0)):
    ld.energy = en; ld.keyframe_insert('energy', frame=fr)
act = ld.animation_data.action
for fc in [fc for l in act.layers for s_ in l.strips for cb in s_.channelbags for fc in cb.fcurves]:
    for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
print('face fill ok')
