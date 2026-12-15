exec(open(r"D:\3d shorts\tunnel57\scripts\t57_common.py").read())
import bpy
from mathutils import Matrix

T = clear_coll("Terrain")
K = clear_coll("Cutters")
K.hide_render = True

# ---- ground body (front cut face at y=0, camera looks +Y)
ground = box("Ground", -75, 85, 0, 45, -24, -0.18, c=T)
# ---- surface slabs per zone (top z=0)
street = box("Street_West", -75, -3.0, 0, 45, -0.18, 0.0, c=T)
strip = box("DeathStrip", -3.0, 21.0, 0, 45, -0.18, 0.0, c=T)
yard = box("Yard_East", 21.0, 85, 0, 45, -0.18, 0.0, c=T)


def cutter(name, x0, x1, y0, y1, z0, z1, origin):
    o = box(name, x0 - origin[0], x1 - origin[0], y0 - origin[1], y1 - origin[1], z0 - origin[2], z1 - origin[2], c=K)
    o.location = origin
    o.display_type = 'WIRE'
    return o


# basement of the bakery (static, open to camera)
cutter("Cut_Basement", -40.0, -26.5, -1, 9, -3.4, 0.05, (0, 0, 0))
# west shaft: origin at basement floor, grows downward (scale z)
shaft = cutter("Cut_ShaftW", -31.4, -30.0, -1, 1.3, -1.0, 0.0, (0, 0, -3.4))
# cave-in stub at -6 m (grows east, then collapses)
stub = cutter("Cut_Stub", 0.0, 1.0, -1, 1.1, -6.2, -5.1, (-30.2, 0, 0))
# main tunnel at 9 m: origin at west end, grows east (scale x)
tun = cutter("Cut_Tunnel", 0.0, 1.0, -1, 1.1, -9.7, -8.6, (-31.0, 0, 0))
# east exit shaft: origin at tunnel roof, grows up (scale z)
shaftE = cutter("Cut_ShaftE", 35.6, 36.9, -1, 1.3, 0.0, 1.0, (0, 0, -8.7))

E = lambda s: F(CUE[s]) if isinstance(s, str) else F(s)
# --- dig straight down (to -6.2), later deeper to -9.7
key(shaft, "scale", 1, Vector((1, 1, 0.001)))
key(shaft, "scale", C("straight", -0.1), Vector((1, 1, 0.001)))
key(shaft, "scale", C("sand", -0.9), Vector((1, 1, 2.8)))
key(shaft, "scale", C("deeper", -0.2), Vector((1, 1, 2.8)))
key(shaft, "scale", C("nine", 0.45), Vector((1, 1, 6.3)))
# --- stub: dig sideways, then cave in
key(stub, "scale", 1, Vector((0.001, 1, 1)))
key(stub, "scale", C("sand", -0.7), Vector((0.001, 1, 1)))
key(stub, "scale", C("caves", -0.2), Vector((4.5, 1, 1)))
key(stub, "scale", C("caves", 0.55), Vector((0.001, 1, 1)))
# --- main tunnel growth (crawl -> bucket -> time-lapse 145 m)
L_END = 36.9 - (-31.0)
for t_, L in ((1, 0.001), (C("nine", 0.45), 0.001), (C("crawl", -0.3), 1.6), (C("bucket"), 4.0),
              (C("months", -0.2), 6.5), (C("east", -0.9), L_END), (C("east"), L_END)):
    key(tun, "scale", t_, Vector((L, 1, 1)))
# --- breakthrough up into the outhouse
key(shaftE, "scale", 1, Vector((1, 1, 0.001)))
key(shaftE, "scale", C("until", -0.1), Vector((1, 1, 0.001)))
key(shaftE, "scale", C("east", 0.05), Vector((1, 1, 8.95)))

for ob in (ground, street, strip, yard):
    m = ob.modifiers.new("Cutaway", 'BOOLEAN')
    m.operand_type = 'COLLECTION'
    m.collection = K
    m.solver = 'EXACT'
bpy.ops.wm.save_mainfile()
print("terrain ok", [o.name for o in K.objects])
