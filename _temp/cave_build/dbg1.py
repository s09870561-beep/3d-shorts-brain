import bpy
o = bpy.data.objects["Earth_Cutaway_Block"]; me = o.data
a = me.attributes.get("interior"); print("attr", a and (a.domain, a.data_type, len(a.data)))
if a:
    v = [d.value for d in a.data]; print("sum", sum(v), "of", len(v))
dg = bpy.context.evaluated_depsgraph_get(); ev = o.evaluated_get(dg).data
b = ev.attributes.get("interior"); print("eval attr", b and (b.domain, len(b.data), sum(d.value for d in b.data)))
print([m.name for m in o.modifiers])
