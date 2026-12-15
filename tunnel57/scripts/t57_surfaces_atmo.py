"""#5 stylized surfaces + #4 atmosphere (night haze, volumetric searchlight, lantern-lit tunnel)."""
exec(open(r"D:\3d shorts\tunnel57\scripts\t57_common.py").read())
exec(open(r"D:\3d shorts\tunnel57\scripts\t57_style_zack.py").read().split("PASTEL_W")[0])   # smooth_mat / glass_mat
import bpy, math
sc = bpy.context.scene
O = bpy.data.objects

# ---------------- #5 surfaces in the animated style
def pattern_mat(name, c1, c2, kind, scale, bump=0.3, rough=0.8):
    m = smooth_mat(name, c1, rough, 0.03, 0)
    t = m.node_tree; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')
    tc = t.nodes.new('ShaderNodeTexCoord')
    if kind == "cobble":
        p = t.nodes.new('ShaderNodeTexVoronoi'); p.feature = 'DISTANCE_TO_EDGE'; p.inputs['Scale'].default_value = scale
        t.links.new(tc.outputs['Object'], p.inputs['Vector'])
        mr = t.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value = 0.0; mr.inputs[2].default_value = 0.06
        t.links.new(p.outputs['Distance'], mr.inputs[0]); fac = mr.outputs[0]
    else:   # raked bands
        p = t.nodes.new('ShaderNodeTexWave'); p.wave_type = 'BANDS'; p.bands_direction = 'Y'; p.inputs['Scale'].default_value = scale
        p.inputs['Distortion'].default_value = 1.5
        t.links.new(tc.outputs['Object'], p.inputs['Vector']); fac = p.outputs['Fac']
    mx = t.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (*c2, 1); mx.inputs[7].default_value = (*c1, 1)
    t.links.new(fac, mx.inputs[0]); t.links.new(mx.outputs[2], b.inputs['Base Color'])
    bp = t.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump
    t.links.new(fac, bp.inputs['Height']); t.links.new(bp.outputs[0], b.inputs['Normal'])
    return m

cob = pattern_mat("Z_Cobble", (0.62, 0.60, 0.58), (0.38, 0.36, 0.35), "cobble", 3.2, 0.5)
sand = pattern_mat("Z_StripSand", (0.92, 0.80, 0.60), (0.80, 0.66, 0.46), "bands", 1.6, 0.15)
yard = pattern_mat("Z_YardDirt", (0.62, 0.48, 0.34), (0.50, 0.37, 0.25), "cobble", 1.2, 0.15)
for n, m in (("Street_West", cob), ("DeathStrip", sand), ("Yard_East", yard)):
    o = O[n]; o.data.materials.clear(); o.data.materials.append(m)
conc = smooth_mat("Z_Concrete", (0.80, 0.80, 0.78), 0.85, 0.05, 0.15)
tower_glass = glass_mat("Z_TowerGlass", (0.15, 0.2, 0.25), (1.0, 0.8, 0.5), 1.5)
for o in O:
    if o.type != 'MESH':
        continue
    if o.name.startswith(("Wall_Panel", "Wall_Foot", "Wall_Pipe", "Tower_Shaft", "Tower_Cabin", "PatrolRoad", "HinterWall")):
        o.data.materials.clear(); o.data.materials.append(conc)
    if o.name.startswith("Tower_Glass"):
        o.data.materials.clear(); o.data.materials.append(tower_glass)
    if o.name.startswith(("Tower_Roof",)):
        o.data.materials.clear(); o.data.materials.append(bpy.data.materials["Z_RoofSlate"])
# panel seams: darker groove material on wall feet edges already beveled; add thin dark seams between panels
seam = smooth_mat("Z_Seam", (0.45, 0.45, 0.44), 0.9, 0.0, 0)
WD = bpy.data.collections["World"]
for y in [i * 1.22 for i in range(1, 34)]:
    box("Wall_Seam", -2.93, -2.57, y - 0.012, y + 0.012, 0.0, 3.55, seam, WD)

# ---------------- #4 atmosphere
# night haze: world volume scatter, only at night
w = sc.world; wt = w.node_tree
out = next(n for n in wt.nodes if n.type == 'OUTPUT_WORLD')
vs = wt.nodes.get("Haze") or wt.nodes.new('ShaderNodeVolumeScatter'); vs.name = "Haze"
vs.inputs['Color'].default_value = (0.55, 0.65, 0.9, 1); vs.inputs['Anisotropy'].default_value = 0.6
wt.links.new(vs.outputs[0], out.inputs['Volume'])
for f, d in ((1, 0.0), (C("night", -0.7), 0.0), (C("night"), 0.0025), (F(54), 0.0025)):
    vs.inputs['Density'].default_value = d; vs.inputs['Density'].keyframe_insert("default_value", frame=f)
e = sc.eevee
for attr, val in (("volumetric_tile_size", '8'), ("volumetric_samples", 48), ("volumetric_end", 140.0), ("volumetric_light_clamp", 0.0)):
    try: setattr(e, attr, val)
    except Exception as ex: print(attr, ex)
# real volumetric searchlight: stronger spot, hide the fake cone at night (haze shows the real beam)
sl = O["Searchlight"]; sl.data.energy = 60000; sl.data.spot_size = math.radians(7)
try: sl.data.volume_factor = 6.0
except Exception: pass
beam = O["SearchBeam"]
for p in ("hide_render", "hide_viewport"):
    setattr(beam, p, False); beam.keyframe_insert(p, frame=1)
    setattr(beam, p, True); beam.keyframe_insert(p, frame=C("night"))
set_interp(beam, 'CONSTANT')
# lantern-lit tunnel: drop the front fill while we're down in the dark, lantern becomes key light
fill = O["CutFill"].data; fill.animation_data_clear()
for f, en in ((1, 700), (C("crawl", -0.5), 700), (C("crawl", -0.35), 120), (C("months", -0.3), 120), (C("months"), 700),
              (C("night", -0.7), 700), (C("night"), 1400), (C("climb", 0.5), 1400), (C("climb", 0.7), 500), (C("f57", -0.2), 500), (C("f57"), 1400), (F(54), 1400)):
    fill.energy = en; fill.keyframe_insert("energy", frame=f)
ll = bpy.data.lights["LanternLight"]
try: ll.driver_remove("energy")
except Exception: pass
d = ll.driver_add("energy").driver; d.expression = "(120 + 25*sin(frame*1.7) + 15*sin(frame*0.63+1.3))"
ll.shadow_soft_size = 0.04; ll.color = (1.0, 0.58, 0.24)
bpy.ops.wm.save_mainfile()
print("surfaces + atmosphere ok")
