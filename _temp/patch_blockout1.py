p = r"D:\3d shorts\bunker\scripts\b_blockout.py"
s = open(p, encoding="utf-8").read()
rep = [
 ('K(1, pos=(-0.3, -3.4, 0.28), T=(-1.5, 0.7, 1.05), fstop=2.8, lens=24)\nK(8, pos=(-0.4, -3.0, 0.3), T=(-1.5, 0.7, 0.95))\nK(10, pos=(-0.42, -2.95, 0.33), T=(-1.5, 0.7, 0.9), roll=1.5)\nK(12, pos=(-0.4, -2.9, 0.3), T=(-1.5, 0.7, 0.9), roll=-1.0)\nK(14, pos=(-0.4, -2.85, 0.32), T=(-1.5, 0.7, 0.85))',
  'K(1, pos=(-0.55, -1.25, 0.22), T=(-1.45, 0.65, 1.15), fstop=2.8, lens=24)\nK(8, pos=(-0.6, -1.1, 0.24), T=(-1.45, 0.65, 1.0))\nK(10, pos=(-0.62, -1.06, 0.28), T=(-1.45, 0.65, 0.9), roll=1.5)\nK(12, pos=(-0.6, -1.04, 0.24), T=(-1.45, 0.65, 0.9), roll=-1.0)\nK(14, pos=(-0.62, -1.0, 0.26), T=(-1.45, 0.65, 0.85))'),
 ('K(770, pos=(-1.55, 0.12, -0.95), T=(0.9, 0.9, -1.25), roll=5, fstop=2.8)\nK(830, pos=(-1.2, 0.15, -0.98), T=(0.9, 0.9, -1.3), roll=3)',
  'K(770, pos=(-1.6, -1.15, -0.85), T=(0.3, 0.75, -1.25), roll=5, fstop=2.8)\nK(830, pos=(-1.3, -0.95, -0.9), T=(0.3, 0.75, -1.3), roll=3)'),
 ('K(1312, pos=(0.15, 0.2, -1.25), T=(0.6, 0.8, -1.4), lens=50, fstop=2.8)\nK(1324, pos=(0.0, 0.15, -1.2), T=(0.55, 0.8, -1.4))\nK(1362, pos=(1.2, 0.18, -1.15), T=(0.55, 0.8, -1.4))',
  'K(1312, pos=(0.45, -0.75, -1.3), T=(0.6, 0.8, -1.4), lens=50, fstop=2.8)\nK(1324, pos=(0.35, -1.05, -1.2), T=(0.55, 0.8, -1.4))\nK(1362, pos=(1.25, -0.95, -1.15), T=(0.55, 0.8, -1.4))'),
 ('K(1500, -3.6, 0.6, 7.0, yaw=-4, pitch=16)\nK(1509, -3.6, 0.55, 6.95, yaw=-4, pitch=16, roll=1.2)\nK(1512, -3.6, 0.62, 6.95, yaw=-4, pitch=16, roll=-0.8)\nK(1520, -3.5, 0.6, 7.1, yaw=-4, pitch=16, roll=0)',
  'K(1500, -3.4, 0.9, 9.5, yaw=-4, pitch=14)\nK(1509, -3.4, 0.85, 9.45, yaw=-4, pitch=14, roll=1.2)\nK(1512, -3.4, 0.92, 9.45, yaw=-4, pitch=14, roll=-0.8)\nK(1520, -3.3, 0.9, 9.6, yaw=-4, pitch=14, roll=0)'),
 ('K(1988, -0.6, -1.4, 1.7, yaw=-4, pitch=6, lens=50, fstop=2.8)',
  'K(1988, pos=(-0.35, -1.25, -1.15), T=(-0.6, 0.8, -1.4), lens=50, fstop=2.8)'),
 ('(1180, -0.9, 0.55, FLOOR), (1985, -0.9, 0.55, FLOOR), (1992, -0.6, 0.55, FLOOR)',
  '(1180, -0.9, 0.55, FLOOR), (1930, -0.9, 0.55, FLOOR), (1950, -1.75, 0.6, FLOOR), (1985, -1.75, 0.6, FLOOR), (1994, -1.35, 0.6, FLOOR)'),
 ('(86, -0.2, 0.7, FLOOR)])', '(86, -0.2, 0.7, FLOOR), (1930, -0.2, 0.7, FLOOR), (1950, 1.0, 0.75, FLOOR)])'),
 ('primitive_ico_sphere_add(radius=0.025, subdivisions=1)', 'primitive_ico_sphere_add(radius=0.045, subdivisions=1)'),
]
for a, b in rep:
    assert a in s, a[:70]; s = s.replace(a, b)
i0 = s.index('bpy.ops.curve.primitive_bezier_circle_add(radius=0.15'); i1 = s.index('mouth = cyl("Pipe_mouth"')
new = '''bcu = bpy.data.curves.new("Pipe_bend", "CURVE"); bcu.dimensions = "3D"
bcu.bevel_depth = 0.075; bcu.bevel_resolution = 4; bcu.materials.append(M_PIPE)
bsp = bcu.splines.new("POLY"); N = 16; bsp.points.add(N)
for i in range(N + 1):                      # 180 deg arc over the top: riser (x=PIPE_X) -> mouth (x=PIPE_X+0.3)
    a = math.pi - math.pi * i / N
    bsp.points[i].co = (PIPE_X + 0.15 + 0.15 * math.cos(a), PIPE_Y, 1.85 + 0.15 * math.sin(a), 1)
bend = bpy.data.objects.new("Pipe_bend", bcu); C_PROP.objects.link(bend)
bcu.bevel_factor_mapping_end = "SPLINE"; bcu.use_fill_caps = True
bcu.bevel_factor_end = 0.0; bcu.keyframe_insert("bevel_factor_end", frame=886)     # "bend" @f888 .. "down" @f905
bcu.bevel_factor_end = 1.0; bcu.keyframe_insert("bevel_factor_end", frame=900); ease_all(bcu)
bend.scale = (0.001,) * 3; bend.keyframe_insert("scale", frame=885); bend.scale = (1, 1, 1); bend.keyframe_insert("scale", frame=886)
'''
s = s[:i0] + new + s[i1:]
open(p, "w", encoding="utf-8").write(s); print("patched")
