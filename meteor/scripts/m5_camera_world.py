# Meteor reel - world (rotated/clamped winter_river HDRI + matching sun lamp) and CAM_RIG_MASTER.
import bpy, math
from mathutils import Vector, Euler

sc = bpy.context.scene
LC = bpy.data.collections['07_Lights_Cams']

# ---------- world ----------
w = sc.world; nt = w.node_tree
env = next(n for n in nt.nodes if n.type == 'TEX_ENVIRONMENT')
mp = next(n for n in nt.nodes if n.type == 'MAPPING')
bg = next(n for n in nt.nodes if n.type == 'BACKGROUND')
SUN_AZ = 53.1            # atan2(y, x) of the desired sun direction (front-right of the +Y windows)
SUN_EL = 18.7
mp.inputs['Rotation'].default_value = (0, 0, math.radians(-35.6 - SUN_AZ))
bg.inputs['Strength'].default_value = 0.45
if not any(n.name == 'CLAMP_SUN' for n in nt.nodes):
    vm = nt.nodes.new('ShaderNodeVectorMath'); vm.name = 'CLAMP_SUN'; vm.operation = 'MINIMUM'
    vm.location = (env.location.x + 250, env.location.y - 200)
    vm.inputs[1].default_value = (6.0, 6.0, 6.0)
    nt.links.new(env.outputs['Color'], vm.inputs[0])
    nt.links.new(vm.outputs['Vector'], bg.inputs['Color'])
w.sun_threshold = 1e6 if hasattr(w, 'sun_threshold') else None

# sun lamp matching the HDRI sun
o = bpy.data.objects.get('L_Sun')
if o: bpy.data.objects.remove(o, do_unlink=True)
ld = bpy.data.lights.new('L_Sun', 'SUN')
ld.color = (1.0, 0.93, 0.84); ld.energy = 3.0; ld.angle = math.radians(1.2)
sun = bpy.data.objects.new('L_Sun', ld); LC.objects.link(sun)
a, e = math.radians(SUN_AZ), math.radians(SUN_EL)
to_sun = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
sun.rotation_mode = 'QUATERNION'
sun.rotation_quaternion = (-to_sun).to_track_quat('-Z', 'Y')
sun.location = (0, 30, 20)

# ---------- camera rig ----------
for n in ('CAM_RIG_MASTER', 'CAM_Main'):
    o = bpy.data.objects.get(n)
    if o: bpy.data.objects.remove(o, do_unlink=True)
rig = bpy.data.objects.new('CAM_RIG_MASTER', None); LC.objects.link(rig)
rig.empty_display_type = 'ARROWS'; rig.empty_display_size = 0.3
cd = bpy.data.cameras.new('CAM_Main')
cd.lens = 35; cd.sensor_fit = 'AUTO'; cd.sensor_width = 36
cd.clip_start = 0.02; cd.clip_end = 20000
cd.dof.use_dof = True; cd.dof.aperture_fstop = 2.0
cam = bpy.data.objects.new('CAM_Main', cd); LC.objects.link(cam)
cam.parent = rig
sc.camera = cam
rig.rotation_mode = 'XYZ'

def key(fr, loc, rot_deg, lens=None, focus=None, interp='BEZIER'):
    rig.location = loc; rig.rotation_euler = Euler([math.radians(v) for v in rot_deg])
    rig.keyframe_insert('location', frame=fr); rig.keyframe_insert('rotation_euler', frame=fr)
    if lens is not None:
        cd.lens = lens; cd.keyframe_insert('lens', frame=fr)
    if focus is not None:
        cd.dof.focus_distance = focus; cd.dof.keyframe_insert('focus_distance', frame=fr)

# S01A 1-49: slow push toward the glass, looking out at the fireball (focus at infinity)
key(1,  (0.45, -2.35, 1.25), (98.0, 0, 0), lens=35, focus=60.0)
key(49, (0.45, -2.07, 1.25), (98.0, 0, 0), focus=60.0)
# S01B 50-83: rack to the glass (50-58), push stops dead on "window" (56) with a 2-frame jolt
key(50, (0.45, -2.06, 1.25), (98.0, 0, 0), focus=60.0)
key(55, (0.45, -2.035, 1.25), (98.0, 0, 0), focus=2.17)
key(56, (0.45, -2.028, 1.252), (97.8, 0, 0))
key(58, (0.45, -2.03, 1.25), (98.0, 0, 0), focus=2.17)
key(83, (0.45, -2.025, 1.25), (98.0, 0, 0), focus=2.17)
print('camera rig ok')
