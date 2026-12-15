"""GPU-memory budget for the 4 GB Quadro M1200: texture limit, small shadow pool, no raytracing, cheap GI."""
import bpy
sc = bpy.context.scene; r = sc.render; e = sc.eevee
r.use_simplify = True
for attr, val in (("simplify_subdivision_render", 1), ("simplify_subdivision", 0)):
    try: setattr(r, attr, val)
    except Exception: pass
def set_enum(obj, attr, want):
    items = [i.identifier for i in obj.bl_rna.properties[attr].enum_items]
    pick = want if want in items else items[min(len(items) - 1, 2)]
    setattr(obj, attr, pick); return pick
print("tex limit render:", set_enum(r, "simplify_texture_limit_render", "2048") if hasattr(r, "simplify_texture_limit_render") else "n/a")
print("tex limit viewport:", set_enum(r, "simplify_texture_limit", "1024") if hasattr(r, "simplify_texture_limit") else "n/a")
for a, v in (("use_raytracing", False), ("use_shadows", True), ("shadow_ray_count", 1), ("shadow_step_count", 4),
             ("shadow_resolution_scale", 0.5), ("use_fast_gi", False), ("taa_render_samples", 16), ("taa_samples", 4),
             ("volumetric_tile_size", '8')):
    try: setattr(e, a, v)
    except Exception as ex: print("skip", a, ex)
if hasattr(e, "shadow_pool_size"):
    print("shadow pool:", set_enum(e, "shadow_pool_size", "256"))
for L in bpy.data.lights:
    if L.name.startswith("OffLight_"):
        try: L.use_shadow = False
        except Exception: pass
print("perf settings applied")
