import bpy
o = bpy.data.objects["FLOOR_Gravel"]; m = o.modifiers["gravel"]; P = m.properties
I = P.inputs
print("INPUTS", type(I), [p for p in dir(I) if not p.startswith("_")][:40])
try:
    for k in I.keys() if hasattr(I, "keys") else []: print("ikey", k)
except Exception as e: print("ikeys err", e)
try:
    it = list(I); print("iter", [(x.rna_type.identifier, [p for p in dir(x) if not p.startswith('_')][:20]) for x in it][:3])
except Exception as e: print("iter err", e)
for cand in ('properties.inputs["Socket_1"]', 'properties.inputs[0]', 'properties.inputs["Reveal"]', 'properties.inputs.Socket_1'):
    try: r = m.path_resolve(cand); print("resolve ok", cand, r, [p for p in dir(r) if not p.startswith("_")][:20])
    except Exception as e: print("resolve err", cand, str(e)[:80])
