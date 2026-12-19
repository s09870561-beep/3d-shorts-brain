# VEST reel, base. Run in background on a factory-startup file:
#   blender -b --factory-startup --python vest/scripts/b0_base.py
# Scene settings, collections, CAM_RIG_MASTER/CAM, 9 mm FMJ round-nose bullet (+ "mush" shape key), compositor,
# appends the BlenderKit police officer and the Renderpeople Eric (from skybullet.blend), saves vest/vest.blend.
import bpy, math, bmesh, numpy as np
from mathutils import Vector as V
D = bpy.data; sc = bpy.context.scene
OUT = r"D:\3d shorts\vest\vest.blend"

# ---------- scene
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
sc.render.fps = 30; sc.frame_start = 1; sc.frame_end = 1066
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

# ---------- bullet: 9x19 mm FMJ round nose (NIJ level II test round), 124 gr. Diameter 9.02 mm, length 15.6 mm. Axis +X = nose.
SEG = 128; R = .00451; X0 = -.0078; XB = -.0012; X1 = .0078           # base, end of bearing surface, tip
def nose(x):                                                          # round-nose ogive, tip radius ~1.6 mm
    u = (x - XB) / (X1 - XB); return R * max(0., 1 - u ** 2.3) ** .55
pr = [(X0, 0), (X0, .0033), (X0 + .0002, .0041), (X0 + .0006, .00445)]
pr += [(x, R) for x in np.linspace(X0 + .0009, XB, 20)]
pr += [(x, nose(x)) for x in np.linspace(XB + .0003, X1 - .0003, 40)] + [(X1 - .00005, .0007), (X1, 0)]
bm = bmesh.new(); rings = []
for x, r in pr:
    if r < 1e-7: rings.append([bm.verts.new((x, 0, 0))]); continue
    rings.append([bm.verts.new((x, r * math.cos(2 * math.pi * i / SEG), r * math.sin(2 * math.pi * i / SEG))) for i in range(SEG)])
for (xa, ra), (xb, rb), A, B in zip(pr, pr[1:], rings, rings[1:]):
    for i in range(SEG):
        j = (i + 1) % SEG
        f = bm.faces.new((A[0], B[j], B[i]) if len(A) == 1 else (A[i], A[j], B[0]) if len(B) == 1 else (A[i], A[j], B[j], B[i]))
        f.smooth = True; f.material_index = 1 if (len(A) == 1 and xa == X0) else 0
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
for ed in bm.edges:
    if len(ed.link_faces) == 2 and ed.calc_face_angle(0) > math.radians(38): ed.smooth = False
me = D.meshes.new("BULLET"); bm.to_mesh(me); bm.free()
bu = D.objects.new("BULLET", me); col("05_FX").objects.link(bu); bu.rotation_mode = "QUATERNION"
# shape key "mush": the nose squashes into a flat mushroom 1.7x the calibre (petal folds), base barely changes
bu.shape_key_add(name="Basis"); sk = bu.shape_key_add(name="mush"); sk.value = 0
for v, kv in zip(me.vertices, sk.data):
    x, y, z = v.co; r = math.hypot(y, z); a = math.atan2(z, y)
    u = max(0., (x - X0) / (X1 - X0))                                 # 0 base .. 1 tip
    w = u ** 1.6
    nx = X0 + (x - X0) * (1 - .55 * w)                                # 45 % shorter at the tip
    grow = 1 + .95 * w ** .8 * (1 + .12 * math.cos(6 * a))            # flare with 6 soft petals
    nr = r * grow if r > 1e-6 else 0
    if u > .82: nx -= (u - .82) * .004                                # flattened face
    kv.co = (nx, nr * math.cos(a), nr * math.sin(a))

def metal(name, c0, c1, r0, r1, soot):
    m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes.new; L = nt.links.new
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Metallic"].default_value = 1; tc = N("ShaderNodeTexCoord")
    def ns(s3, sc_, det, lo, hi):
        mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = s3; n = N("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = sc_; n.inputs["Detail"].default_value = det
        L(tc.outputs["Object"], mp.inputs[0]); L(mp.outputs[0], n.inputs["Vector"]); r = N("ShaderNodeMapRange"); r.inputs[1].default_value = lo; r.inputs[2].default_value = hi; L(n.outputs[0], r.inputs[0]); return r.outputs[0]
    big = ns((1, 1, 1), 260, 4, .35, .68); fine = ns((150, 4000, 4000), 1, 3, .42, .62); spots = ns((1, 1, 1), 1500, 3, .60, .70)
    def mx(a, bb, f):
        m_ = N("ShaderNodeMix"); m_.data_type = "RGBA"; cs = [s for s in m_.inputs if s.type == "RGBA"]
        for s_, v in ((cs[0], a), (cs[1], bb), (m_.inputs[0], f)):
            if hasattr(v, "links"): L(v, s_)
            else: s_.default_value = v
        return next(o for o in m_.outputs if o.type == "RGBA")
    c = mx((*c0, 1), (*c1, 1), big)
    s2 = N("ShaderNodeMath"); s2.operation = "MULTIPLY"; s2.inputs[1].default_value = .45; L(spots, s2.inputs[0]); c = mx(c, (.16, .08, .05, 1), s2.outputs[0])
    ao = N("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = .002; L(c, ao.inputs["Color"]); c = mx(c, ao.outputs["Color"], .6); L(c, b.inputs["Base Color"])
    rr = N("ShaderNodeMapRange"); rr.inputs[3].default_value = r0; rr.inputs[4].default_value = r1; L(fine, rr.inputs[0])
    ad = N("ShaderNodeMath"); ad.operation = "ADD"; L(rr.outputs[0], ad.inputs[0]); s3 = N("ShaderNodeMath"); s3.operation = "MULTIPLY"; s3.inputs[1].default_value = .18; L(big, s3.inputs[0]); L(s3.outputs[0], ad.inputs[1]); L(ad.outputs[0], b.inputs["Roughness"])
    bp = N("ShaderNodeBump"); bp.inputs["Strength"].default_value = .22; bp.inputs["Distance"].default_value = .0001; L(fine, bp.inputs["Height"]); L(bp.outputs[0], b.inputs["Normal"]); return m
me.materials.append(metal("M_Copper", (.62, .27, .13), (.80, .42, .23), .16, .34, .3))
lead = metal("M_LeadBase", (.10, .095, .09), (.24, .23, .22), .45, .66, 0); next(n for n in lead.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Metallic"].default_value = .7
me.materials.append(lead)

# ---------- compositor: fog glow, micro dispersion, 12 % vignette, warm mids / cool shadows
ng = D.node_groups.new("CMP_VEST", "CompositorNodeTree")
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

# ---------- characters
def append_collection(path, name, dest):
    with D.libraries.load(path, link=False) as (src, dst):
        dst.collections = [name]
    c = dst.collections[0]; col(dest).children.link(c); return c
pc = append_collection(r"D:\3d shorts\assets\vest\bk\police.blend", "Police officer character rigged", "03_Characters")
for o in list(pc.all_objects):
    if o.name.startswith("TAC_50"): D.objects.remove(o)
ec = append_collection(r"D:\3d shorts\skybullet\skybullet.blend", "ERIC_SRC", "03_Characters")
for o in D.objects:
    if o.name.startswith("WGT-"):
        for c in list(o.users_collection): c.objects.unlink(o)
        o.use_fake_user = True
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("BASE OK", len(me.vertices), "verts; bullet dims", tuple(round(v * 1000, 2) for v in bu.dimensions), "mm; objs", len(D.objects))
