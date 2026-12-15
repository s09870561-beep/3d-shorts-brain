exec(open(r"D:\3d shorts\tunnel57\scripts\t57_common.py").read())
import bpy, math, random
random.seed(7)
P = clear_coll("Props")
BR = clear_coll("Bracing")
O = bpy.data.objects
M_WOOD = bpy.data.materials["WoodOld"]
M_PLANK = mat("PlankFresh", (0.46, 0.31, 0.17), 0.75)

# ---- imported props -> Props collection, real-world scale already
def adopt(names):
    for n in names:
        o = O[n]
        for c in list(o.users_collection):
            c.objects.unlink(o)
        P.objects.link(o)
adopt(["Lantern_01", "Lantern_01_glass", "rusted_spade_01", "wooden_bucket_01", "wooden_bucket_01_handle", "street_lamp_01"])
lan = O["Lantern_01"]; O["Lantern_01_glass"].parent = lan; O["Lantern_01_glass"].matrix_parent_inverse = lan.matrix_world.inverted()
lan.scale = (2.2,) * 3   # slightly hero-scaled so it reads in a cutaway
bk = O["wooden_bucket_01"]; O["wooden_bucket_01_handle"].parent = bk; O["wooden_bucket_01_handle"].matrix_parent_inverse = bk.matrix_world.inverted()
bk.scale = (1.4,) * 3
sp = O["rusted_spade_01"]; sp.scale = (1.15,) * 3
# lantern light (warm, flickering)
ld = bpy.data.lights.new("LanternLight", 'POINT'); ld.energy = 60; ld.color = (1.0, 0.62, 0.28); ld.shadow_soft_size = 0.05
ll = bpy.data.objects.new("LanternLight", ld); P.objects.link(ll); ll.parent = lan; ll.location = (0, 0, 0.12)
fl = ld.driver_add("energy").driver; fl.expression = "55 + 14*sin(frame*1.7) + 9*sin(frame*0.63+1.3)"
# glass emission so the lantern glows
gm = O["Lantern_01_glass"].active_material
b = next(n for n in gm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
b.inputs['Emission Color'].default_value = (1.0, 0.6, 0.25, 1); b.inputs['Emission Strength'].default_value = 12

# street lamps on the West side of Bernauer Strasse (instances of the downloaded lamp)
src = O["street_lamp_01"]
for i, x in enumerate((-70, -55, -40, -24, -12)):
    o = src if i == 0 else src.copy()
    if i:
        P.objects.link(o)
    o.location = (x, 0.6, 0.0); o.scale = (1.25,) * 3
    d = bpy.data.lights.new(f"StreetLampLight{i}", 'POINT'); d.energy = 400; d.color = (1, 0.72, 0.42); d.shadow_soft_size = 0.2
    lo = bpy.data.objects.new(f"StreetLampLight{i}", d); P.objects.link(lo); lo.location = (x, 0.6, 4.3)

# basement bulb (warm) - the bakery basement
d = bpy.data.lights.new("BasementBulb", 'POINT'); d.energy = 250; d.color = (1, 0.7, 0.4)
bo = bpy.data.objects.new("BasementBulb", d); P.objects.link(bo); bo.location = (-33, 4.0, -0.9)

# ---- SHAFT bracing: boards on the back wall of the west shaft, pop in on "boards"
f0 = C("boards", -1.4)
zs = [-3.6 - 0.42 * i for i in range(15)]
for i, z in enumerate(zs):
    o = box("ShaftBoard", -31.45, -29.95, 1.22, 1.3, z - 0.17, z + 0.17, M_PLANK, BR, 0.01)
    show_between(o, f0 + i)
    pop_in(o, f0 + i, 6)
for x in (-31.38, -30.07):
    o = box("ShaftPost", x - 0.07, x + 0.07, 1.0, 1.28, -9.76, -3.4, M_WOOD, BR)
    show_between(o, f0)
# ladder rungs down the shaft (diggers need it)
for i in range(14):
    z = -3.7 - 0.43 * i
    o = box("LadderRung", -31.2, -30.2, 0.55, 0.6, z - 0.03, z + 0.03, M_WOOD, BR)
    show_between(o, f0 + 6 + i)

# ---- TUNNEL bracing: frames every 1.5 m, appear when the tunnel face passes them
tun = O["Cut_Tunnel"]
sc = bpy.context.scene
x_face = {}
for f in range(C("nine", 0.45), C("east") + 2):
    sc.frame_set(f)
    x_face[f] = -31.0 + tun.scale.x
def frame_when(x):
    for f in sorted(x_face):
        if x_face[f] >= x:
            return f
    return None
x = -29.8
while x < 35.0:
    f = frame_when(x + 0.6)
    if f:
        post = box("TunnelPost", x - 0.08, x + 0.08, 0.86, 1.02, -9.68, -8.6, M_WOOD, BR)
        cap = box("TunnelCap", x - 0.1, x + 0.1, -0.02, 1.04, -8.78, -8.6, M_WOOD, BR)
        lag = box("TunnelLagging", x - 0.75, x + 0.75, -0.02, 1.04, -8.66, -8.6, M_PLANK, BR)
        for o in (post, cap, lag):
            show_between(o, f)
    x += 1.5
# rope along the tunnel floor for the bucket
rope = box("BucketRope", -30.6, 35.4, 0.55, 0.57, -9.665, -9.645, mat("Rope", (0.55, 0.45, 0.3), 0.9), BR)
show_between(rope, C("bucket", -0.3))
sc.frame_set(1)
bpy.ops.wm.save_mainfile()
print("props ok", len(BR.objects))
