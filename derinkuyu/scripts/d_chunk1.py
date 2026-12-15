"""CHUNK 1 (B3-B7, f163-569): rolling stone door look, ghost horse for scale, peach outline on "This is a rolling stone door".
Runs after d_chars.py (shares namespace: pbr, srgb, link, C_FX, C_CAST, L1, sc, ease_all)."""
import bpy, math
from mathutils import Vector

# ---------------------------------------------------------------- stone doors: carved grey-beige tuff, bevelled + chiselled
M_DOOR = pbr("DOOR_stone", "cliff_side", 1.6, tint="#B9AC9E", bump=0.7)
tx = bpy.data.textures.get("chisel") or bpy.data.textures.new("chisel", "CLOUDS"); tx.noise_scale = 0.18; tx.noise_depth = 3
for n in ("Door_L1", "Door_L2", "Door_L3"):
    d = bpy.data.objects[n]
    d.data.materials.clear(); d.data.materials.append(M_DOOR)
    bv = d.modifiers.new("bevel", "BEVEL"); bv.width = 0.05; bv.segments = 3
    sub = d.modifiers.new("sub", "SUBSURF"); sub.levels = sub.render_levels = 1
    dp = d.modifiers.new("chisel", "DISPLACE"); dp.texture = tx; dp.strength = 0.035; dp.texture_coords = "LOCAL"
    for p in d.data.polygons: p.use_smooth = True

# ---------------------------------------------------------------- ghost horse (from the user's animal pack) on "as much as a horse" (f289)
bo, ba = set(bpy.data.objects), set(bpy.data.actions)
bpy.ops.import_scene.fbx(filepath=r"D:\3d shorts\assets\derinkuyu\animals\Horse_White.fbx")
new = [o for o in bpy.data.objects if o not in bo]
h_arm = next(o for o in new if o.type == "ARMATURE"); h_mesh = [o for o in new if o.type == "MESH"]
for o in new: link(o, C_CAST)
idle = next((a for a in bpy.data.actions if a not in ba and a.name.endswith("|Idle")), None)
h_arm.animation_data_create(); h_arm.animation_data.action = idle
try: h_arm.animation_data.action_slot = idle.slots[0]
except Exception: pass
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
pts = [m.evaluated_get(dg).matrix_world @ v.co for m in h_mesh for v in m.evaluated_get(dg).data.vertices]
mn = Vector([min(p[i] for p in pts) for i in range(3)]); mx = Vector([max(p[i] for p in pts) for i in range(3)])
k = 2.05 / (mx.z - mn.z)                                                # ~2 m to the ears: a real horse beside a 1.6 m door
ghost = bpy.data.objects.new("GhostHorse", None); C_CAST.objects.link(ghost)
h_arm.parent = ghost; h_arm.location = (h_arm.location - Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z))) * 1.0
ghost.scale = (k,) * 3
long_y = (mx.y - mn.y) > (mx.x - mn.x)
base_rot = math.radians(90) if long_y else 0.0                         # side-on to the camera, length along X
M_GHOST = bpy.data.materials.new("ghost_white"); M_GHOST.use_nodes = True
b = next(n for n in M_GHOST.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
b.inputs["Base Color"].default_value = (1, 1, 1, 1); b.inputs["Emission Color"].default_value = (1, 0.98, 0.95, 1)
b.inputs["Emission Strength"].default_value = 1.6; b.inputs["Alpha"].default_value = 0.45
try: M_GHOST.surface_render_method = "BLENDED"
except Exception: M_GHOST.blend_method = "BLEND"
for m in h_mesh:
    m.data.materials.clear(); m.data.materials.append(M_GHOST)
zf = L1[0]
for f, x, s in [(1, -4.6, 0.001), (285, -4.6, 0.001), (291, -5.4, 1.0), (300, -5.9, 1.0), (334, -6.0, 1.0), (341, -6.0, 0.001)]:
    ghost.location = (x, 4.1, zf); ghost.rotation_euler = (0, 0, base_rot + math.radians(180))
    ghost.scale = (k * s,) * 3
    ghost.keyframe_insert("location", frame=f); ghost.keyframe_insert("scale", frame=f); ghost.keyframe_insert("rotation_euler", frame=f)
ease_all(ghost)


def reveal(ob, keys):
    """Draw-on for a bevelled curve: object property 'reveal' (animated) drives curve.bevel_factor_end."""
    ob["reveal"] = 0.0
    for f, v in keys:
        ob["reveal"] = v; ob.keyframe_insert('["reveal"]', frame=f)
    cu = ob.data
    try: cu.animation_data_clear()
    except Exception: pass
    d = cu.driver_add("bevel_factor_end").driver; d.type = "SCRIPTED"
    var = d.variables.new(); var.name = "r"; var.targets[0].id = ob; var.targets[0].data_path = '["reveal"]'
    d.expression = "max(0.0, min(1.0, r))"

# ---------------------------------------------------------------- peach outline traces the door on "This is a rolling stone door" (f425-445)
bpy.ops.curve.primitive_bezier_circle_add(radius=0.9, location=(-8.1, 0.8, L1[0] + 0.8), rotation=(0, math.radians(90), 0))
ol = bpy.context.object; ol.name = "Outline_door"; link(ol, C_FX)
ol.data.bevel_depth = 0.035; ol.data.bevel_resolution = 3
M_OUT = bpy.data.materials.new("outline_peach"); M_OUT.use_nodes = True
b = next(n for n in M_OUT.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
b.inputs["Base Color"].default_value = (*srgb("#F5B88A"), 1); b.inputs["Emission Color"].default_value = (*srgb("#F5B88A"), 1)
b.inputs["Emission Strength"].default_value = 6.0
ol.data.materials.append(M_OUT)
reveal(ol, [(1, 0.0), (424, 0.0), (445, 1.0)])
for f, s_ in [(1, 0.001), (423, 0.001), (424, 1.0), (470, 1.0), (476, 0.001)]:
    ol.scale = (s_,) * 3; ol.keyframe_insert("scale", frame=f)
for fc in fcurves(ol.animation_data.action):
    for kp in fc.keyframe_points: kp.interpolation = "CONSTANT" if fc.data_path == "scale" else "LINEAR"        # pops on exactly at f424, draws on via bevel_factor_end
# warm oil lamp in a niche beside the door (lit from f170 with the chamber lamps) so the stone reads
lamp("Lamp_door", -6.9, L1[0] + 2.1, sched(170, 13), y=1.7)
print("CHUNK 1: stone doors x3, ghost horse (scale", round(k, 4), "), door outline")
