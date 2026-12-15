# Meteor reel - hook "ghost crack" rebuilt as real glass fracture: straight radial cracks with kinks and forks,
# partial concentric arcs, width tapering from the impact, a crushed zone of tiny chips at the impact point.
import bpy, bmesh, math, random
from mathutils import Vector
D = bpy.data
FX = D.collections['06_FX']
random.seed(71)
YP = 0.052
IMP = Vector((0.50, YP - 0.004, 1.62))
GX0, GX1, GZ0, GZ1 = 0.09, 0.79, 0.96, 2.21
def inside(p): return GX0 < p.x < GX1 and GZ0 < p.z < GZ1

old = D.objects.get('FX_GhostCrack')
keep_anim = None
if old:
    D.objects.remove(old, do_unlink=True)
me = D.meshes.new('FX_GhostCrack'); bm = bmesh.new()

def ribbon(pts, w0, w1):
    n = len(pts)
    if n < 2: return
    L = [p.copy() for p in pts]
    left, right = [], []
    for i, p in enumerate(L):
        t = (L[min(i + 1, n - 1)] - L[max(i - 1, 0)]).normalized()
        nrm = Vector((-t.z, 0, t.x))
        w = w0 + (w1 - w0) * (i / (n - 1))
        w *= random.uniform(0.7, 1.3)
        left.append(bm.verts.new(p + nrm * w / 2)); right.append(bm.verts.new(p - nrm * w / 2))
    for i in range(n - 1):
        bm.faces.new((left[i], left[i + 1], right[i + 1], right[i]))

def walk(start, d, max_len, kink=0.10):
    pts = [start.copy()]; p = start.copy(); travelled = 0.0
    while travelled < max_len:
        if random.random() < 0.18:
            d = (d + Vector((random.uniform(-kink * 3, kink * 3), 0, random.uniform(-kink * 3, kink * 3)))).normalized()
        else:
            d = (d + Vector((random.uniform(-kink, kink) * 0.3, 0, random.uniform(-kink, kink) * 0.3))).normalized()
        step = random.uniform(0.012, 0.03)
        q = p + d * step
        if not inside(q):
            # run to the sash edge
            pts.append(Vector((min(max(q.x, GX0 + 0.002), GX1 - 0.002), q.y, min(max(q.z, GZ0 + 0.002), GZ1 - 0.002))))
            break
        p = q; pts.append(p.copy()); travelled += step
    return pts

# radial cracks (+ forks)
rays = []
nr = 12
for k in range(nr):
    a = (k + random.uniform(-0.3, 0.3)) / nr * 2 * math.pi
    d = Vector((math.cos(a), 0, math.sin(a)))
    pts = walk(IMP + d * 0.012, d, 2.0)
    rays.append(pts)
    ribbon(pts, 0.0042, 0.0009)
    for j in range(2, len(pts) - 4):
        if random.random() < 0.06:
            fa = a + random.choice((-1, 1)) * random.uniform(0.35, 0.7)
            fd = Vector((math.cos(fa), 0, math.sin(fa)))
            fp = walk(pts[j], fd, random.uniform(0.05, 0.22))
            ribbon(fp, 0.0018, 0.0006)

# concentric arcs between neighbouring rays (bowed slightly outward), not complete rings
def point_at(pts, r):
    for p in pts:
        if (p - IMP).length >= r: return p
    return None
for r in (0.035, 0.07, 0.12, 0.19, 0.27):
    for i in range(nr):
        if random.random() > 0.72 - r: continue
        a = point_at(rays[i], r * random.uniform(0.9, 1.1)); b = point_at(rays[(i + 1) % nr], r * random.uniform(0.9, 1.1))
        if a is None or b is None: continue
        mid = (a + b) / 2; out = (mid - IMP); out.y = 0
        mid = mid + out.normalized() * r * 0.12 + Vector((random.uniform(-0.006, 0.006), 0, random.uniform(-0.006, 0.006)))
        seg = [a + (mid - a) * t for t in (0, 0.33, 0.66)] + [mid + (b - mid) * t for t in (0, 0.33, 0.66, 1.0)]
        ribbon(seg, 0.0024 * (1.2 - r), 0.0016 * (1.2 - r))

# crushed zone: tiny chips around the impact
for i in range(90):
    ang = random.uniform(0, 2 * math.pi); rr = abs(random.gauss(0, 0.012))
    c = IMP + Vector((math.cos(ang) * rr, 0, math.sin(ang) * rr))
    s = random.uniform(0.0015, 0.004)
    vs = [bm.verts.new(c + Vector((math.cos(ang + t) * s, 0, math.sin(ang + t) * s))) for t in (0, 2.1, 4.2)]
    bm.faces.new(vs)

bm.to_mesh(me); bm.free()
cr = D.objects.new('FX_GhostCrack', me); FX.objects.link(cr)
cr.visible_shadow = False
m = D.materials['M_GhostCrack']
me.materials.append(m)
for fr, hid in ((1, True), (70, False), (79, True)):
    cr.hide_render = hid; cr.hide_viewport = hid
    cr.keyframe_insert('hide_render', frame=fr); cr.keyframe_insert('hide_viewport', frame=fr)
em = next(n for n in m.node_tree.nodes if n.type == 'EMISSION')
em.inputs['Color'].default_value = (0.80, 0.90, 1.0, 1)
print('crack ok', len(me.polygons))
