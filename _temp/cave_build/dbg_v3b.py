import bpy, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(bpy.data.filepath and __file__)))
import cv_states as ST
ST.apply("arch_drain")
dg = bpy.context.evaluated_depsgraph_get(); rock = bpy.data.objects["Earth_Cutaway_Block"].evaluated_get(dg); me = rock.data
att = me.attributes["interior"]; vals = [d.value for d in att.data]
print("domain", att.domain, "nverts", len(me.vertices))
lo = [(tuple(round(c, 2) for c in v.co), round(vals[v.index], 2)) for v in me.vertices if abs(v.co.z) < 0.01 and v.co.y > 0.05 and -2.0 < v.co.x < 1.9 and vals[v.index] < 0.9]
print("floor verts with interior<0.9:", len(lo)); print(lo[:30])
