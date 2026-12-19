import bpy
for n in ('GROUND_NEAR',):
    o = bpy.data.objects[n]
    print(n, len(o.data.vertices), o.location, o.scale, [(m.name, m.type) for m in o.modifiers])
    for m in o.modifiers:
        if m.type == 'DISPLACE':
            print('  disp', m.strength, m.mid_level, m.texture.name if m.texture else None, m.texture.type if m.texture else None, getattr(m.texture, 'noise_scale', None), m.texture_coords)
        if m.type == 'SUBSURF':
            print('  subsurf', m.levels, m.render_levels)
