# Real cumulus: JangaFX EmberGen CloudPack VDBs (CC0). 5 grids shared by many objects.
# A: a loose cluster around the bullet column (450-950 m) for the S02 climb / S06 fall to rush past.
# B: a fair-weather field (base ~1.0-1.3 km) out to 6 km for every sky and aerial shot.
import bpy, glob, math, numpy as np
from mathutils import Vector as V
D = bpy.data; rng = np.random.default_rng(23)
col = D.collections.get("05b_Clouds")
if not col:
    col = D.collections.new("05b_Clouds"); bpy.context.scene.collection.children.link(col)
for o in list(col.objects): D.objects.remove(o)
files = sorted(glob.glob(r"D:/3d shorts/assets/dragon/vdb/cloud/CloudPack/CloudPackVDB/*.vdb"))[:5]
vols = []
for k, f in enumerate(files):
    v = D.volumes.get("VDB_%d" % k) or D.volumes.new("VDB_%d" % k); v.filepath = f
    if not v.materials: v.materials.append(D.materials["M_CloudVol"])
    vols.append(v)
t = D.objects.get("CLOUD_test")
if t: D.objects.remove(t)
def put(name, v, loc, s, rz):
    o = D.objects.new(name, v); col.objects.link(o); o.location = loc; o.scale = (s, s, s); o.rotation_euler = (0, 0, rz); return o
# native VDB extent ~270 x 530 x 176 units, centre offset (-24, 32, -16)
n = 0
for i in range(9):                                   # A: column cluster
    a = rng.uniform(0, 2 * math.pi); r = rng.uniform(45, 170); z = rng.uniform(470, 980)
    put("CLOUD_A%d" % i, vols[i % 5], V((math.cos(a) * r, math.sin(a) * r, z)), rng.uniform(.28, .5), rng.uniform(0, 6.3)); n += 1
i = 0
while i < 34:                                        # B: field
    a = rng.uniform(0, 2 * math.pi); r = rng.uniform(700, 6500); x, y = math.cos(a) * r, math.sin(a) * r
    if abs(x - (-512)) < 500 and -3000 < y < 200: continue      # keep the S08b view of the arc and the target street open
    put("CLOUD_B%d" % i, vols[i % 5], V((x, y, rng.uniform(1000, 1350))), rng.uniform(1.6, 3.2), rng.uniform(0, 6.3)); i += 1
print("clouds", len(col.objects))
