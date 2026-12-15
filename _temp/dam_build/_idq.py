import bpy, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import dm_states as ST, dm_cam as CM
sc = bpy.context.scene; ST.apply("river_valley", flow=1.3)
CM.POSES["_t"] = ((3.95, -2.2, 0.4), (3.95, 0.0, -0.1), 30.0, 11.0, (3.95, 0.0, -0.1)); CM.set_pose("_t")
sc.render.engine = "BLENDER_WORKBENCH"; sh = sc.display.shading; sh.light = "STUDIO"; sh.color_type = "RANDOM"
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 540, 540, 100
sc.render.image_settings.color_management = "FOLLOW_SCENE"; sc.view_settings.view_transform = "Standard"
sc.render.filepath = "D:/3d shorts/_temp/dam_build/prev/probe/lid_id.png"; bpy.ops.render.render(write_still=True)
sh.color_type = "TEXTURE"; sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = 8
sc.render.filepath = "D:/3d shorts/_temp/dam_build/prev/probe/lid_ee.png"; bpy.ops.render.render(write_still=True)
