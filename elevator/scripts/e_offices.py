"""Dress the office floors: desk instances, plants, ceiling area lights, background workers (decimated hero proxies)."""
import bpy, math, random
from mathutils import Vector, Matrix
exec(open(r"D:\3d shorts\elevator\scripts\e_common.py").read())
D = bpy.data; sc = bpy.context.scene; vl = bpy.context.view_layer
random.seed(10)
OF = clear_coll("Offices")
BG = clear_coll("BGPeople")
# ---- desk + plant as collection instances
desk_c = D.collections["ASSET_desk_07"]
for o in desk_c.all_objects:
    if o.parent is None: o.location = (0, 0, 0.49)
plant_roots = [o for o in D.objects if o.name.startswith("potted_plant_01") and "ASSET_plant" not in [c.name for c in o.users_collection]]
plant_c = D.collections.get("ASSET_plant") or D.collections.new("ASSET_plant")
if plant_c.name not in D.collections["_ASSETS"].children: D.collections["_ASSETS"].children.link(plant_c)
for o in plant_roots:
    for c in list(o.users_collection): c.objects.unlink(o)
    plant_c.objects.link(o)
    if o.parent is None: o.location = (0, 0, 0)
for lc in vl.layer_collection.children['_ASSETS'].children: lc.exclude = True
def inst(name, c, loc, rotz=0.0, s=1.0):
    e = D.objects.new(name, None); e.instance_type = 'COLLECTION'; e.instance_collection = c
    e.location = loc; e.rotation_euler = (0, 0, rotz); e.scale = (s, s, s); OF.objects.link(e); return e

# ---- background person proxy (decimated, joined hero mesh)
tpl = D.objects.get("BG_PersonMesh")
if not tpl:
    src = [o for o in D.objects if o.name.startswith("HeroMesh_")]
    copies = []
    for o in src:
        c = o.copy(); c.data = o.data.copy(); BG.objects.link(c); copies.append(c)
    bpy.ops.object.select_all(action='DESELECT')
    for c in copies: c.select_set(True)
    vl.objects.active = copies[0]
    bpy.ops.object.join()
    tpl = vl.objects.active; tpl.name = "BG_PersonMesh"
    for m in list(tpl.modifiers):
        if m.type == 'ARMATURE': tpl.modifiers.remove(m)
    dec = tpl.modifiers.new("dec", 'DECIMATE'); dec.ratio = 0.06
    bpy.ops.object.modifier_apply(modifier="dec")
    for c in list(tpl.users_collection): c.objects.unlink(tpl)
    bc = D.collections.get("ASSET_bgperson") or D.collections.new("ASSET_bgperson")
    if bc.name not in D.collections["_ASSETS"].children: D.collections["_ASSETS"].children.link(bc)
    bc.objects.link(tpl)
    tpl.parent = None
print("bg proxy faces", len(tpl.data.polygons))
# material: hoodie colour varies per person
hb = D.materials["Hero_Body"]
bgm = D.materials.get("BG_Body")
if bgm: D.materials.remove(bgm)
bgm = hb.copy(); bgm.name = "BG_Body"
t = bgm.node_tree
org = t.nodes["HOOD_orange"]
oi = t.nodes.new('ShaderNodeObjectInfo'); oi.location = (-900, 100)
cr = t.nodes.new('ShaderNodeValToRGB'); cr.location = (-700, 100); cr.color_ramp.interpolation = 'CONSTANT'
cols = ["#2F4A6D", "#8A8F98", "#E9E6DF", "#2E7D7A", "#7A2E3A", "#3B4048"]
els = cr.color_ramp.elements
while len(els) < len(cols): els.new(0.5)
for i, (e, h) in enumerate(zip(els, cols)):
    e.position = i / len(cols); e.color = (*hexcol(h), 1)
t.links.new(oi.outputs['Random'], cr.inputs[0])
mixn = t.nodes["HOOD_mix"]; t.links.new(cr.outputs[0], mixn.inputs[7]); t.nodes.remove(org)
tpl.data.materials.clear(); tpl.data.materials.append(bgm)
harm = D.objects["HeroArm"]
def person(name, loc, rotz, clip, offset):
    a = harm.copy(); a.data = harm.data; a.animation_data_clear(); BG.objects.link(a)
    a.parent = None; a.location = loc; a.rotation_euler = (0, 0, rotz)
    m = tpl.copy(); BG.objects.link(m); m.parent = a; m.matrix_parent_inverse = Matrix.Identity(4); m.location = (0, 0, 0)
    md = m.modifiers.new("arm", 'ARMATURE'); md.object = a
    act = D.actions["HERO_" + clip]
    a.animation_data_create()
    tr = a.animation_data.nla_tracks.new(); n_len = int(act.frame_range[1])
    st = tr.strips.new(clip, 1 - offset, act); st.repeat = math.ceil((sc.frame_end + offset) / n_len) + 1
    try: st.action_slot = act.slots[0]
    except Exception: pass
    a.name = name; m.name = name + "_mesh"
    return a

# ---- per floor dressing
LIGHTS = coll("OfficeLights")
for o in list(LIGHTS.objects): D.objects.remove(o, do_unlink=True)
n_people = 0
for n in range(0, N_FLOORS):
    z = n * FLOOR_H
    for side, sx in (("L", -1), ("R", 1)):
        cx = sx * 6.2
        chair_c = D.collections["ASSET_chair"]
        dy = random.uniform(-0.4, 0.4)
        # desk turned sideways: open side faces the shaft-side aisle; workers seen in profile
        inst(f"Desk_{n:02d}{side}", desk_c, (cx, 3.2 + dy, z), sx * math.pi / 2, 0.95)
        if random.random() < 0.7:
            inst(f"Plant_{n:02d}{side}", plant_c, (sx * random.uniform(9.6, 10.3), random.uniform(5.5, 7.2), z), random.uniform(0, 6.28), 0.9)
        seats = [2.4, 4.0] if random.random() < 0.45 else [random.choice([2.4, 4.0])]
        for k, sy in enumerate(seats):
            px, py = cx - sx * 1.12, sy + dy
            rz = -sx * math.pi / 2 + random.uniform(-0.15, 0.15)
            inst(f"Chair_{n:02d}{side}{k}", chair_c, (px, py, z), rz + math.pi, 1.0)
            clip = random.choice(["bg_typing", "bg_sitting", "bg_typing"])
            person(f"BG_{n:02d}{side}{k}", (px, py, z), rz, clip, random.randint(0, 300))
            n_people += 1
        if random.random() < 0.35:
            person(f"BGp_{n:02d}{side}", (sx * random.uniform(3.5, 9.5), random.uniform(4.8, 6.8), z), random.uniform(-0.6, 0.6), "bg_phone", random.randint(0, 900))
            n_people += 1
        # ceiling area light
        L = D.objects.new(f"OffLight_{n:02d}{side}", D.lights.new(f"OffLight_{n:02d}{side}", 'AREA'))
        LIGHTS.objects.link(L); L.data.shape = 'RECTANGLE'; L.data.size = 7.0; L.data.size_y = 5.5
        L.data.energy = 650; L.data.color = (1.0, 0.96, 0.9); L.location = (cx, 3.2, z + FLOOR_H - 0.5)
        try: L.data.use_shadow = False
        except Exception: pass
print("offices dressed; people:", n_people)
