import bpy, sys, os, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import dm_states as ST, dm_cam as CM, dm_perf as PF
sc = bpy.context.scene; mode = sys.argv[sys.argv.index("--") + 1]
ST.apply("gravity_turbine", flow=1.3); CM.set_pose("gravity_turbine"); PF.apply(sc)
print("COMPDEV", [i.identifier for i in bpy.types.RenderSettings.bl_rna.properties["compositor_device"].enum_items])
if mode == "cpu": sc.render.compositor_device = "CPU"
if mode == "off": sc.render.use_compositing = False
sc.render.resolution_percentage = 100; sc.eevee.taa_render_samples = 4
sc.render.filepath = f"D:/3d shorts/_temp/dam_build/prev/probe/comp_{mode}.png"
t = time.time(); bpy.ops.render.render(write_still=True); print("COMP", mode, round(time.time() - t, 1))
