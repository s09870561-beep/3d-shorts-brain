"""Space set for S10/S11 hero: Pluto, New Horizons materials, sun, thread end, S11 camera.
exec in Blender; functions: build_pluto(tex), probe_mats(), sun(), thread_end(), cam_s11()."""
import bpy, math, mathutils

SPACE = "05_Space"
V = mathutils.Vector


def col(name):
    return bpy.data.collections[name]


def link(ob, cname):
    for c in list(ob.users_collection):
        c.objects.unlink(ob)
    col(cname).objects.link(ob)
    return ob


def principled(m):
    m.use_nodes = True
    return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def build_pluto(tex_path, radius=40.0, loc=(-14.0, 95.0, -30.0)):
    me = bpy.data.meshes.get("PLUTO")
    ob = bpy.data.objects.get("PLUTO")
    if ob is None:
        import bmesh
        me = bpy.data.meshes.new("PLUTO")
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=128, v_segments=64, radius=radius, calc_uvs=True)
        bm.to_mesh(me); bm.free()
        for p in me.polygons:
            p.use_smooth = True
        ob = bpy.data.objects.new("PLUTO", me)
        col(SPACE).objects.link(ob)
    ob.location = loc
    m = bpy.data.materials.get("M_Pluto") or bpy.data.materials.new("M_Pluto")
    b = principled(m)
    nt = m.node_tree
    tn = next((n for n in nt.nodes if n.type == "TEX_IMAGE"), None) or nt.nodes.new("ShaderNodeTexImage")
    tn.image = bpy.data.images.load(tex_path, check_existing=True)
    tn.location = (-600, 200)
    # keep albedo in 0.03-0.80
    mr = next((n for n in nt.nodes if n.bl_idname == "ShaderNodeMix" and n.label == "albedo_clamp"), None)
    if mr is None:
        mr = nt.nodes.new("ShaderNodeMix"); mr.data_type = "RGBA"; mr.blend_type = "MULTIPLY"; mr.label = "albedo_clamp"
        mr.inputs["Factor"].default_value = 1.0
        mr.inputs["B"].default_value = (0.80, 0.80, 0.80, 1)
        mr.location = (-300, 200)
    nt.links.new(tn.outputs["Color"], mr.inputs["A"])
    nt.links.new(mr.outputs["Result"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.9
    b.inputs["Specular IOR Level"].default_value = 0.2
    if not ob.data.materials:
        ob.data.materials.append(m)
    else:
        ob.data.materials[0] = m
    return ob


def probe_mats():
    def mat(name, base, rough, metal, bump=None):
        m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
        b = principled(m)
        b.inputs["Base Color"].default_value = (*base, 1)
        b.inputs["Roughness"].default_value = rough
        b.inputs["Metallic"].default_value = metal
        if bump:
            nt = m.node_tree
            if not any(n.type == "BUMP" for n in nt.nodes):
                tc = nt.nodes.new("ShaderNodeTexCoord")
                vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = bump
                ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = bump * 0.6
                bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.35; bp.inputs["Distance"].default_value = 0.004
                mx = nt.nodes.new("ShaderNodeMath"); mx.operation = "ADD"
                nt.links.new(tc.outputs["Object"], vo.inputs["Vector"]); nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
                nt.links.new(vo.outputs["Distance"], mx.inputs[0]); nt.links.new(ns.outputs["Fac"], mx.inputs[1])
                nt.links.new(mx.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
                # roughness breakup 0.25-0.55 on the crinkled foil
                mr = nt.nodes.new("ShaderNodeMapRange")
                mr.inputs["To Min"].default_value = 0.22; mr.inputs["To Max"].default_value = 0.5
                nt.links.new(ns.outputs["Fac"], mr.inputs["Value"]); nt.links.new(mr.outputs["Result"], b.inputs["Roughness"])
        return m
    gold = mat("M_NH_FoilGold", (0.80, 0.56, 0.22), 0.3, 1.0, bump=9.0)
    white = mat("M_NH_DishWhite", (0.74, 0.73, 0.70), 0.45, 0.0)
    dark = mat("M_NH_RTG", (0.06, 0.06, 0.065), 0.5, 0.6)
    plan = {"7399_05_rp_antenna": white, "7399_05_rp_body": gold, "7399_05_rp_body_l": gold,
            "7399_05_rp_body_r": gold, "7399_05_rp_rtg": dark}
    for n, m in plan.items():
        ob = bpy.data.objects.get(n)
        if ob:
            ob.data.materials.clear(); ob.data.materials.append(m)
            for p in ob.data.polygons:
                p.use_smooth = False
            if not ob.modifiers.get("EdgeSplit"):
                ob.modifiers.new("EdgeSplit", "EDGE_SPLIT").split_angle = math.radians(35)
            ob.data.shade_smooth() if False else None


def sun(direction=(-0.9, 0.25, 0.35), strength=4.5):
    ld = bpy.data.lights.get("SUN_space") or bpy.data.lights.new("SUN_space", "SUN")
    ld.energy = strength; ld.angle = math.radians(0.3); ld.color = (1.0, 0.96, 0.9)
    ob = bpy.data.objects.get("SUN_space") or bpy.data.objects.new("SUN_space", ld)
    if ob.name not in col(SPACE).objects:
        col(SPACE).objects.link(ob)
    ob.rotation_euler = (-V(direction)).to_track_quat("-Z", "Y").to_euler()
    return ob


def world_black():
    w = bpy.data.worlds.get("W_Space") or bpy.data.worlds.new("W_Space")
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0, 0, 0, 1); bg.inputs["Strength"].default_value = 1
    bpy.context.scene.world = w
    return w


def world_stars(exr_path, strength=1.0):
    w = world_black(); nt = w.node_tree
    bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
    en = next((n for n in nt.nodes if n.type == "TEX_ENVIRONMENT"), None) or nt.nodes.new("ShaderNodeTexEnvironment")
    en.image = bpy.data.images.load(exr_path, check_existing=True)
    nt.links.new(en.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = strength
    return w


def thread_end(points, name="THREAD_S11", **gn):
    cu = bpy.data.curves.get(name) or bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"; cu.splines.clear()
    sp = cu.splines.new("BEZIER"); sp.bezier_points.add(len(points) - 1)
    for p, c in zip(sp.bezier_points, points):
        p.co = c; p.handle_left_type = p.handle_right_type = "AUTO"
    ob = bpy.data.objects.get(name) or bpy.data.objects.new(name, cu)
    if ob.name not in col("04_DNA_Thread").objects:
        col("04_DNA_Thread").objects.link(ob)
    g1 = bpy.app.driver_namespace["dna_g1"]
    g1["make_thread"](ob, **gn)
    return ob


def cam_s11(loc=(0.0, -9.0, 0.6), target=(0.0, 0.0, 0.0), lens=50):
    cd = bpy.data.cameras.get("CAM_S11") or bpy.data.cameras.new("CAM_S11")
    cd.lens = lens; cd.sensor_fit = "AUTO"; cd.clip_end = 2000
    ob = bpy.data.objects.get("CAM_S11") or bpy.data.objects.new("CAM_S11", cd)
    if ob.name not in col("07_Camera").objects:
        col("07_Camera").objects.link(ob)
    ob.location = loc
    ob.rotation_euler = (V(target) - V(loc)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = ob
    return ob
