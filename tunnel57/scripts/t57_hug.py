"""Build TOON_Hug action: Breathing Idle base + arms wrapped forward (armature-space aiming)."""
import bpy
from mathutils import Vector, Matrix
O = bpy.data.objects
d = O["RETARGET_DUMMY"]
for pb in d.pose.bones:
    for c in list(pb.constraints): pb.constraints.remove(c)
    pb.rotation_mode = 'QUATERNION'
d.animation_data_create()
base = bpy.data.actions["TOON_Breathing Idle"]
P = "CC_Base_"
ARMS = {"L": ("L_Upperarm_050", "L_Forearm_051", "L_Hand_055"), "R": ("R_Upperarm_078", "R_Forearm_079", "R_Hand_083")}
UP = {"L": Vector((0.62, -0.72, -0.30)), "R": Vector((-0.62, -0.72, -0.30))}
FORE = {"L": Vector((-0.55, -0.83, 0.08)), "R": Vector((0.55, -0.83, 0.08))}

def aim(pb, target):
    b = pb.bone
    rest_dir = (b.matrix_local.to_3x3() @ Vector((0, 1, 0))).normalized()
    cur = pb.matrix.copy()
    cur_dir = (cur.to_3x3() @ Vector((0, 1, 0))).normalized()
    q = cur_dir.rotation_difference(target.normalized())
    head = cur.translation
    pb.matrix = Matrix.Translation(head) @ q.to_matrix().to_4x4() @ Matrix.Translation(-head) @ cur
    bpy.context.view_layer.update()

def make_hug(NAME, UP, FORE, lean):
  act = bpy.data.actions.get(NAME)
  if act: bpy.data.actions.remove(act)
  d.animation_data.action = None
  d.animation_data.action = base
  try: d.animation_data.action_slot = base.slots[0]
  except Exception: pass
  keys = {}
  for f_src, f_dst, sway in ((1, 1, 0.0), (45, 30, 0.04), (90, 60, 0.0)):
      bpy.context.scene.frame_set(f_src); bpy.context.view_layer.update()
      pose = {pb.name: pb.matrix_basis.copy() for pb in d.pose.bones}
      keys[f_dst] = (pose, sway)
  d.animation_data.action = None
  new = None
  for f_dst, (pose, sway) in keys.items():
      for pb in d.pose.bones: pb.matrix_basis = pose[pb.name]
      bpy.context.view_layer.update()
      for s in ("L", "R"):
          ua, fa, _ = ARMS[s]
          aim(d.pose.bones[P + ua], UP[s]); aim(d.pose.bones[P + fa], FORE[s])
      sp = d.pose.bones[P + "Spine02_035"]; sp.rotation_quaternion = sp.rotation_quaternion @ Matrix.Rotation(sway, 4, 'Z').to_quaternion() @ Matrix.Rotation(lean, 4, 'X').to_quaternion()
      for pb in d.pose.bones:
          if pb.name.startswith(P) and "scaleComp" not in pb.name:
              pb.keyframe_insert("rotation_quaternion", frame=f_dst, group=pb.name)
              if pb.name == P + "Hip_02": pb.keyframe_insert("location", frame=f_dst, group=pb.name)
  act = d.animation_data.action; act.name = NAME; act.use_fake_user = True
  d.animation_data.action = None
  print(NAME, act.frame_range[:])

make_hug("TOON_HugHigh", {"L": Vector((0.30, -0.80, 0.35)), "R": Vector((-0.30, -0.80, 0.35))},
         {"L": Vector((-0.80, -0.55, -0.05)), "R": Vector((0.80, -0.55, -0.05))}, 0.10)
make_hug("TOON_HugLow", {"L": Vector((0.38, -0.80, -0.42)), "R": Vector((-0.38, -0.80, -0.42))},
         {"L": Vector((-0.82, -0.52, 0.05)), "R": Vector((0.82, -0.52, 0.05))}, 0.14)
