import bpy, sys
sys.path.insert(0, r"D:\3d shorts\_temp\cave_build")
import cv_states as ST
rock = bpy.data.objects["Earth_Cutaway_Block"]
def nv():
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); return len(rock.evaluated_get(dg).data.vertices)
for s in ST.ORDER:
    ST.apply(s); print("STATE", s, nv(), [m.name for m in rock.modifiers if m.show_render])
ST.apply("cozy_payoff")
mods = [m for m in rock.modifiers if m.type == "BOOLEAN"]
for m in mods: m.show_viewport = False
for m in mods:
    m.show_viewport = True; print("ADD", m.name, nv())
