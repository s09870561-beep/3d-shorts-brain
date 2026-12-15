"""Digging VFX with particle systems: crumbs + dust synced to the dig cutters."""
exec(open(r"D:\3d shorts\tunnel57\scripts\t57_common.py").read())
import bpy, bmesh, math
from mathutils import Vector
O = bpy.data.objects
PX = clear_coll("Particles")
soil = bpy.data.materials["SoilTerracotta"]
dust_m = mat("DustSoft", (0.78, 0.55, 0.38), 1.0, alpha=0.28)

def ico(name, r, m, sub=1):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    for v in bm.verts: v.co *= 1 + 0.25 * math.sin(v.co.x * 40)
    bm.to_mesh(me); bm.free(); me.materials.append(m)
    o = bpy.data.objects.new(name, me); PX.objects.link(o); o.location = (0, -200, -200); o.hide_render = False
    return o
crumb = ico("P_Crumb", 0.05, soil, 1)
dust = ico("P_Dust", 0.22, dust_m, 2)

def emitter(name, size, loc):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=size / 2)
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); PX.objects.link(o); o.location = loc
    o.visible_camera = False; o.visible_shadow = False; o.display_type = 'WIRE'
    return o

def psys(em, name, inst, count, f0, f1, life, vel, rnd, size, size_rand=0.6, grav=1.0, rot=True):
    ps = em.modifiers.new(name, 'PARTICLE_SYSTEM').particle_system
    s = ps.settings; s.name = name
    s.count = count; s.frame_start = f0; s.frame_end = max(f0 + 1, f1); s.lifetime = life; s.lifetime_random = 0.4
    s.normal_factor = vel; s.factor_random = rnd; s.effector_weights.gravity = grav
    s.render_type = 'OBJECT'; s.instance_object = inst; s.particle_size = size; s.size_random = size_rand
    s.use_rotations = rot; s.rotation_mode = 'GLOB_X'; s.phase_factor_random = 2.0; s.angular_velocity_mode = 'RAND'; s.angular_velocity_factor = 4
    s.emit_from = 'FACE'; s.use_emit_random = True
    s.display_method = 'RENDER' if count < 400 else 'DOT'
    return ps

def drive(o, path, idx, expr, var_obj, var_path):
    d = o.driver_add(path, idx).driver; d.type = 'SCRIPTED'
    v = d.variables.new(); v.name = "s"; v.targets[0].id = var_obj; v.targets[0].data_path = var_path
    d.expression = expr

# 1. shaft dig: crumbs spray up from the moving shaft floor
e1 = emitter("PE_ShaftFloor", 1.1, (-30.7, 0.45, -3.4))
drive(e1, "location", 2, "-3.4 - s + 0.15", O["Cut_ShaftW"], "scale[2]")
psys(e1, "ShaftCrumbs", crumb, 420, C("straight"), C("sand", -0.9), 22, 3.0, 2.2, 1.0)
psys(e1, "ShaftCrumbs2", crumb, 220, C("nine", -0.9), C("nine", 0.45), 22, 3.5, 2.0, 1.0)
psys(e1, "ShaftDust", dust, 60, C("straight"), C("sand", -0.9), 40, 1.2, 0.8, 1.0, 0.7, 0.05)
# 2. tunnel face: crumbs trickle off the advancing face (rides the tunnel length)
e2 = emitter("PE_TunnelFace", 0.9, (0, 0.5, -9.0)); e2.rotation_euler = (0, math.radians(90), 0)
drive(e2, "location", 0, "-31.0 + s - 0.15", O["Cut_Tunnel"], "scale[0]")
psys(e2, "FaceCrumbs", crumb, 900, C("crawl", -0.3), C("east", -0.9), 18, -0.6, 0.8, 0.8)
psys(e2, "FaceDust", dust, 160, C("crawl", -0.3), C("east", -0.9), 30, -0.4, 0.4, 0.6, 0.6, 0.03)
# 3. spoil pile landing puffs
e3 = emitter("PE_Spoil", 2.5, (-36.5, 3.0, -3.3))
psys(e3, "SpoilDust", dust, 70, C("straight", 0.4), C("east"), 35, 0.6, 0.6, 1.3, 0.7, 0.02)
# 4. cave-in dust cloud
e4 = emitter("PE_CaveIn", 3.5, (-28.0, 0.5, -5.2)); e4.rotation_euler = (math.radians(180), 0, 0)
psys(e4, "CaveDust", dust, 90, C("caves", -0.1), C("caves", 0.25), 45, 0.4, 0.9, 1.4, 0.6, 0.15)
psys(e4, "CaveCrumbs", crumb, 260, C("caves", -0.1), C("caves", 0.3), 25, 0.5, 1.0, 1.6)
# 5. breakthrough burst into the outhouse
e5 = emitter("PE_Break", 1.2, (36.25, 0.6, -0.1))
psys(e5, "BreakCrumbs", crumb, 320, C("east", -0.1), C("east", 0.25), 30, 6.0, 3.0, 1.8)
psys(e5, "BreakDust", dust, 80, C("east", -0.1), C("east", 0.35), 55, 2.0, 1.2, 1.6, 0.6, 0.05)
bpy.ops.wm.save_mainfile()
print("particles ok")
