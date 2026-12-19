# LUCAS reel, base. Run in background on a factory-startup file:
#   blender -b --factory-startup --python lucas/scripts/b0_base.py
# Scene settings, collections, CAM_RIG_MASTER/CAM, 9 mm FMJ round-nose bullet (+ "mush" shape key), compositor,
# Scene settings, collections, CAM_RIG_MASTER/CAM, compositor, VO strip; saves lucas/lucas.blend.
import bpy, math, bmesh, numpy as np
from mathutils import Vector as V
D = bpy.data; sc = bpy.context.scene
OUT = r"D:\3d shorts\lucas\lucas.blend"

# ---------- scene
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
sc.render.fps = 30; sc.frame_start = 1; sc.frame_end = 1062
for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
    try: sc.render.engine = eng; break
    except TypeError: pass
sc.view_settings.view_transform = "AgX"
try: sc.view_settings.look = "AgX - Medium High Contrast"
except TypeError: sc.view_settings.look = "Medium High Contrast"
sc.render.image_settings.color_management = "FOLLOW_SCENE"
e = sc.eevee; e.taa_render_samples = 48; e.use_raytracing = True; e.light_threshold = .02
try: e.ray_tracing_options.resolution_scale = "2"
except Exception as x: print("rt scale", x)
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .5; sc.render.motion_blur_position = "CENTER"
sc.unit_settings.system = "METRIC"

NAMES = ["01_Terrain", "02_Sets", "03_Characters", "04_Props", "05_FX", "06_Graphics", "07_Lights", "08_Asset_Anchors"]
for n in NAMES:
    if n not in D.collections: sc.collection.children.link(D.collections.new(n))
col = lambda n: D.collections[n]
for o in list(D.objects):
    if o.name in ("Cube", "Light", "Camera"): D.objects.remove(o)

# ---------- camera rig
rig = D.objects.new("CAM_RIG_MASTER", None); rig.empty_display_type = "ARROWS"; col("05_FX").objects.link(rig); rig.rotation_mode = "QUATERNION"
cd = D.cameras.new("CAM"); cd.lens = 35; cd.clip_start = .005; cd.clip_end = 2000; cd.sensor_width = 36
ca = D.objects.new("CAM", cd); ca.parent = rig; col("05_FX").objects.link(ca); sc.camera = ca

# ---------- compositor: fog glow, micro dispersion, 12 % vignette, warm mids / cool shadows
ng = D.node_groups.new("CMP_LUCAS", "CompositorNodeTree")
if not any(i.in_out == "OUTPUT" for i in ng.interface.items_tree): ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
N, L = ng.nodes.new, ng.links.new
def menu(s, op):
    for o in op:
        try: s.default_value = o; return
        except Exception: pass
rl = N("CompositorNodeRLayers"); gl = N("CompositorNodeGlare"); menu(gl.inputs["Type"], ["Fog Glow", "Bloom"]); menu(gl.inputs["Quality"], ["High", "Medium"])
gl.inputs["Threshold"].default_value = 1.6; gl.inputs["Strength"].default_value = .28; gl.inputs["Size"].default_value = .6
ld = N("CompositorNodeLensdist"); ld.inputs["Dispersion"].default_value = .004
el_ = N("CompositorNodeEllipseMask"); el_.inputs["Value"].default_value = 1; el_.inputs["Size"].default_value = (.98, .98); bl = N("CompositorNodeBlur"); bl.inputs["Size"].default_value = (320, 320)
vg = N("ShaderNodeMix"); vg.data_type = "RGBA"; vg.blend_type = "MULTIPLY"; vg.inputs[0].default_value = .12; cb = N("CompositorNodeColorBalance")
for s in cb.inputs:
    if s.type == "RGBA" and s.name == "Lift": s.default_value = (.975, .995, 1.035, 1)
    if s.type == "RGBA" and s.name == "Gamma": s.default_value = (1.03, 1, .97, 1)
go = N("NodeGroupOutput")
L(rl.outputs["Image"], gl.inputs["Image"]); L(gl.outputs["Image"], ld.inputs["Image"]); L(ld.outputs["Image"], vg.inputs[6]); L(el_.outputs["Mask"], bl.inputs["Image"]); L(bl.outputs["Image"], vg.inputs[7]); L(vg.outputs[2], cb.inputs["Image"]); L(cb.outputs["Image"], go.inputs[0])
sc.compositing_node_group = ng; sc.render.use_compositing = True


# ---------- audio at frame 1 (AUDIO_SYNC) + beat markers
sc.sequence_editor_create()
s = sc.sequence_editor.strips.new_sound("AUDIO_SYNC", r"D:\3d shorts\lucas\lucas_vo_LOCKED.wav", 1, 1)
sc.render.ffmpeg.audio_codec = "AAC"
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("saved", OUT)
