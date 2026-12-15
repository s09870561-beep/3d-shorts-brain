exec(open(r"D:\3d shorts\tunnel57\scripts\t57_common.py").read())
import bpy, bmesh, math, random
from mathutils import Vector
random.seed(11)
FX = clear_coll("FX")
TX = clear_coll("Titles")
O = bpy.data.objects
sc = bpy.context.scene
FONT = bpy.data.fonts.get("seguibl") or bpy.data.fonts.load(r"C:\Windows\Fonts\seguibl.ttf")
M_TXT = mat("TitleWhite", (1, 1, 1), 0.4, emit=(1, 1, 1), estr=3.0)
M_TXT_OUT = mat("TitleOutline", (0.0, 0.0, 0.0), 0.8)
M_GOLD = mat("TitleGold", (1, 0.75, 0.3), 0.3, emit=(1.0, 0.7, 0.25), estr=8.0)
M_RED = mat("TitleRed", (1, 0.1, 0.05), 0.3, emit=(1.0, 0.08, 0.03), estr=10.0)
M_DIRT = O["Ground"].active_material


# ---------------------------------------------------------------- helpers
def text(name, body, loc, size, m=M_TXT, outline=True, rot=(90, 0, 0), align='CENTER', c=TX):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.font = FONT; cu.size = size
    cu.align_x = align; cu.align_y = 'CENTER'; cu.extrude = size * 0.04
    o = bpy.data.objects.new(name, cu); c.objects.link(o); cu.materials.append(m)
    o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]
    if outline:
        cu2 = cu.copy(); cu2.offset = size * 0.06; cu2.extrude = size * 0.02
        cu2.materials.clear(); cu2.materials.append(M_TXT_OUT)
        o2 = bpy.data.objects.new(name + "_ol", cu2); c.objects.link(o2); o2.parent = o; o2.location = (0, 0, -size * 0.06)
    return o


def appear(o, f_in, f_out=None, pop=True):
    show_between(o, f_in, f_out)
    if pop:
        pop_in(o, f_in, 7, 1.18)
        if f_out:
            s = o.scale.copy()
            key(o, "scale", f_out - 6, s)
            key(o, "scale", f_out - 1, Vector((0.001,) * 3))


def clod_mesh():
    me = bpy.data.meshes.new("Clod"); bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.5)
    for v in bm.verts:
        v.co *= random.uniform(0.75, 1.2)
    bm.to_mesh(me); bm.free(); me.materials.append(M_DIRT)
    return me


CLODS = [clod_mesh() for _ in range(6)]


def throw(origin, target, f0, n, spread=0.6, size=(0.12, 0.3), height=(1.5, 3.5), dur=(14, 22), stay=False):
    for i in range(n):
        o = bpy.data.objects.new("Clod", random.choice(CLODS)); FX.objects.link(o)
        s = random.uniform(*size); o.scale = (s, s * random.uniform(0.7, 1.2), s * 0.8)
        t0 = f0 + random.randint(0, 6 * max(1, n // 6)); d = random.randint(*dur)
        a = Vector(origin) + Vector((random.uniform(-spread, spread), random.uniform(0, 0.6), 0))
        b = Vector(target) + Vector((random.uniform(-1.0, 1.0), random.uniform(0.5, 2.5), 0))
        h = random.uniform(*height); spin = Vector([random.uniform(-8, 8) for _ in range(3)])
        for k in range(7):
            u = k / 6; p = a.lerp(b, u); p.z = a.z + (b.z - a.z) * u + h * 4 * u * (1 - u)
            o.location = p; o.keyframe_insert("location", frame=t0 + round(u * d))
            o.rotation_euler = spin * u; o.keyframe_insert("rotation_euler", frame=t0 + round(u * d))
        show_between(o, t0, None if stay else t0 + d + 30)


# ---------------------------------------------------------------- 1. THE WALL SLAMS DOWN
fw = C("wall", -0.35)
wall_parts = sorted([o for o in O if o.name.startswith(("Wall_Panel", "Wall_Foot", "Wall_Pipe"))], key=lambda o: o.matrix_world.translation.y if o.name.startswith("Wall_P") else 0)
for o in wall_parts:
    y = (o.bound_box[0][1] + o.bound_box[6][1]) / 2 if o.name != "Wall_Pipe" else 0
    d = int(min(10, y / 4))
    base = o.location.copy()
    key(o, "location", 1, base + Vector((0, 0, 30)))
    key(o, "location", fw + d, base + Vector((0, 0, 30)))
    key(o, "location", fw + d + 6, base + Vector((0, 0, -0.08)))
    key(o, "location", fw + d + 8, base + Vector((0, 0, 0.05)))
    key(o, "location", fw + d + 10, base)
    for fc in fcurves(o):
        for k in fc.keyframe_points:
            k.interpolation = 'QUAD'; k.easing = 'EASE_IN'
# dust burst ring on impact
dust = mat("Dust", (0.7, 0.62, 0.5), 1.0, alpha=0.35)
for i in range(16):
    me = bpy.data.meshes.new("DustPuff"); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1); bm.to_mesh(me); bm.free(); me.materials.append(dust)
    p = bpy.data.objects.new("DustPuff", me); FX.objects.link(p)
    y = random.uniform(0, 14); f = fw + 6 + int(y / 4)
    p.location = (-2.75 + random.uniform(-0.5, 0.5), y, 0.3)
    key(p, "scale", f, Vector((0.2,) * 3)); key(p, "scale", f + 30, Vector((1.6, 1.6, 0.9)))
    key(p, "location", f + 30, p.location + Vector((random.choice((-2.5, 2.5)), 0, 0.8)))
    show_between(p, f, f + 30)

# ---------------------------------------------------------------- 2. DIGGING: clods + basement pile
throw((-30.7, 0.4, -3.4), (-36.5, 2.0, -3.3), C("straight"), 26, height=(1.0, 2.0))
throw((-30.7, 0.4, -6.0), (-36.5, 2.0, -3.3), C("nine", -0.8), 14, height=(3.0, 4.5), dur=(18, 26))
pm = bpy.data.meshes.new("SpoilPile"); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=1)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.01], context='VERTS'); bm.to_mesh(pm); bm.free(); pm.materials.append(M_DIRT)
for p_ in pm.polygons: p_.use_smooth = True
pile = bpy.data.objects.new("SpoilPile", pm); FX.objects.link(pile); pile.location = (-36.5, 3.5, -3.38)
key(pile, "scale", C("straight"), Vector((0.01, 0.01, 0.01)))
key(pile, "scale", C("sand"), Vector((1.8, 1.6, 0.8)))
key(pile, "scale", C("nine", 0.6), Vector((2.6, 2.2, 1.3)))
key(pile, "scale", C("months"), Vector((3.2, 2.8, 1.8)))
key(pile, "scale", C("east"), Vector((4.0, 3.4, 2.4)))

# ---------------------------------------------------------------- 3. "SAND" + CAVE-IN
lbl = text("Lbl_Sand", "SAND", (-26.0, -0.4, -5.0), 0.9)
appear(lbl, C("sand", -0.6), C("caves", 0.6))
arrow = text("Lbl_SandArrow", "←", (-27.8, -0.4, -5.02), 0.9)
appear(arrow, C("sand", -0.5), C("caves", 0.6))
for i in range(18):   # sand chunks fall from the stub roof
    o = bpy.data.objects.new("CaveChunk", random.choice(CLODS)); FX.objects.link(o)
    s = random.uniform(0.15, 0.4); o.scale = (s, s, s)
    x = random.uniform(-30.0, -26.0); f0 = C("caves", -0.1) + random.randint(0, 6)
    key(o, "location", f0, Vector((x, random.uniform(0.1, 0.9), -5.0)))
    key(o, "location", f0 + 9, Vector((x + random.uniform(-0.3, 0.3), random.uniform(0.1, 0.9), -6.0 + s * 0.4)))
    show_between(o, f0, C("caves", 0.6))

# ---------------------------------------------------------------- 4. "9 m" dimension
dim_line = box("Dim9_Line", -0.03, 0.03, -0.05, 0.05, 0.0, 9.0, M_TXT, FX)
dim_line.location = (-28.4, -0.5, -9.0); dim_line.scale = (1, 1, 0.001)
fd = C("nine", -0.2)
show_between(dim_line, fd, C("crawl", -0.2))
key(dim_line, "scale", fd, Vector((1, 1, 0.001))); key(dim_line, "scale", fd + 12, Vector((1, 1, 1)))
for z in (0.0, -9.0):
    tick = box("Dim9_Tick", -0.3, 0.3, -0.05, 0.05, -0.03, 0.03, M_TXT, FX); tick.location = (-28.4, -0.5, z)
    show_between(tick, fd + (0 if z == 0 else 12), C("crawl", -0.2))
t9 = text("Lbl_9m", "9 m", (-27.3, -0.6, -4.5), 1.1, align='LEFT')
appear(t9, fd + 8, C("crawl", -0.2))

# ---------------------------------------------------------------- 5. guards' footstep sound rings (fade before tunnel)
ring_m = mat("SoundRing", (1, 1, 1), 0.5, emit=(1, 1, 1), estr=2.0, alpha=0.6)
for i in range(7):
    me = bpy.data.meshes.new("Ring"); bm = bmesh.new(); bmesh.ops.create_circle(bm, segments=48, radius=1.0, cap_ends=False)
    bm.to_mesh(me); bm.free(); me.materials.append(ring_m)
    r = bpy.data.objects.new("SoundRing", me); FX.objects.link(r)
    sk = r.modifiers.new("w", 'SKIN') if False else None
    sol = r.modifiers.new("wire", 'WIREFRAME'); sol.thickness = 0.06
    f0 = C("guards", -0.6) + i * 8
    r.location = (3.5 + i * 0.65, -0.3, 0.05); r.rotation_euler = (math.radians(90), 0, 0)
    key(r, "scale", f0, Vector((0.2, 0.2, 0.2))); key(r, "scale", f0 + 26, Vector((4.5, 4.5, 4.5)))
    show_between(r, f0, f0 + 26)

# ---------------------------------------------------------------- 6. 145 m counter (handler-driven) + dimension bar
cnt = text("Lbl_Counter", "0 m", (0, -0.6, -12.2), 1.6, M_GOLD)
cnt.data.align_x = 'CENTER'
fm0, fm1 = C("months", -0.1), C("east", -0.9)
show_between(cnt, fm0, C("outhouse1", 0.4))
bar = box("Dim145_Bar", 0, 1, -0.05, 0.05, -0.04, 0.04, M_GOLD, FX); bar.location = (-31.0, -0.5, -11.0)
show_between(bar, fm0, C("outhouse1", 0.4))
key(bar, "scale", fm0, Vector((0.001, 1, 1))); key(bar, "scale", fm1, Vector((67.4, 1, 1)))
set_interp(bar, 'BEZIER')
txt_code = '''
import bpy
def t57_counter(scene, depsgraph=None):
    o = bpy.data.objects.get("Lbl_Counter"); tun = bpy.data.objects.get("Cut_Tunnel"); bar = bpy.data.objects.get("Dim145_Bar")
    if not (o and tun): return
    L = max(0.0, tun.scale.x - 6.5) / (67.4 - 6.5)
    m = int(round(min(1.0, L) * 145))
    o.data.body = f"{m} m"
    if bar:
        o.location.x = bar.location.x + bar.scale.x * 0.5
for h in list(bpy.app.handlers.frame_change_pre):
    if getattr(h, "__name__", "") == "t57_counter": bpy.app.handlers.frame_change_pre.remove(h)
bpy.app.handlers.frame_change_pre.append(t57_counter)
'''
tb = bpy.data.texts.get("t57_handlers.py") or bpy.data.texts.new("t57_handlers.py")
tb.clear(); tb.write(txt_code); tb.use_module = True
exec(txt_code)

# ---------------------------------------------------------------- 7. breakthrough burst in the outhouse
throw((36.25, 0.6, -0.3), (34.0, 1.5, 0.0), C("east", -0.05), 20, spread=0.4, height=(1.5, 3.0), dur=(12, 18))
door = O["Outhouse_Door"]
for f, a in ((1, 0), (C("outhouse1", -0.4), 0), (C("outhouse1", 0.1), -100), (C("night", -0.2), -100), (C("night", 0.4), 0),
             (C("step", -0.4), 0), (C("step"), -105), (C("climb", 0.8), -105), (C("climb", 1.3), 0)):
    key(door, "rotation_euler", f, math.radians(a), index=2)
lit = bpy.data.lights.new("OuthouseGlow", 'POINT'); lit.energy = 0; lit.color = (1, 0.7, 0.4)
lo = bpy.data.objects.new("OuthouseGlow", lit); FX.objects.link(lo); lo.location = (36.2, 2.2, 1.6)
for f, e in ((1, 0), (C("east", -0.1), 0), (C("east", 0.1), 400), (C("outhouse1", 0.8), 150), (C("too"), 150)):
    lit.energy = e; lit.keyframe_insert("energy", frame=f)

# ---------------------------------------------------------------- 8. titles
d3 = text("Title_Date", "3 OCTOBER 1964", (36.2, -1.0, 6.5), 1.25)
appear(d3, C("night", -0.05), C("step", 0.2))
f57 = text("Title_57", "57", (-31.0, -1.2, 3.5), 4.5, M_GOLD)
appear(f57, C("f57", -0.05), C("second", -0.1))
fade_label = text("Title_57sub", "PEOPLE ESCAPED", (-31.0, -1.2, 0.9), 0.9)
appear(fade_label, C("f57", 0.2), C("second", -0.1))
tt = text("Title_Tunnel57", "TUNNEL 57", (2.0, -2.0, 8.0), 5.5, M_GOLD)
appear(tt, C("tunnel", -0.05))
wb = text("Lbl_West", "WEST BERLIN", (-33.5, -1.0, 16.5), 1.6)
appear(wb, C("west", -0.1), C("breakin", 0.2))
eb = text("Lbl_East", "EAST BERLIN", (36.0, -1.0, 14.5), 1.6)
appear(eb, C("wall", 0.4), C("west"))

# ---------------------------------------------------------------- 9. TUNNEL IGNITES (finale)
glow_m = mat("TunnelGlow", (1, 0.7, 0.3), 0.3, emit=(1.0, 0.66, 0.28), estr=0.0)
gl = box("TunnelGlowStrip", 0, 1, 0.1, 0.95, -9.67, -9.63, glow_m, FX); gl.location = (-31.0, 0, 0)
b_ = next(n for n in glow_m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
for f, e in ((1, 0), (C("thats", -0.1), 0), (C("tunnel", -0.05), 30), (C("tunnel", 2.0), 14)):
    b_.inputs['Emission Strength'].default_value = e; b_.inputs['Emission Strength'].keyframe_insert("default_value", frame=f)
show_between(gl, C("thats", -0.1))
key(gl, "scale", C("thats", -0.1), Vector((0.001, 1, 1))); key(gl, "scale", C("tunnel", 0.3), Vector((67.4, 1, 1)))
tl = bpy.data.lights.new("TunnelLineLight", 'AREA'); tl.shape = 'RECTANGLE'; tl.size = 67; tl.size_y = 0.8; tl.color = (1, 0.65, 0.3); tl.energy = 0
tlo = bpy.data.objects.new("TunnelLineLight", tl); FX.objects.link(tlo); tlo.location = (2.7, 0.5, -8.9); tlo.rotation_euler = (math.radians(180), 0, 0)
for f, e in ((1, 0), (C("thats", -0.1), 0), (C("tunnel", 0.2), 6000), (C("tunnel", 3.0), 4000)):
    tl.energy = e; tl.keyframe_insert("energy", frame=f)
sc.frame_set(1)
bpy.ops.wm.save_mainfile()
print("fx ok", len(FX.objects), len(TX.objects))
