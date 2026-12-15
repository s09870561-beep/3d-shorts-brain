import bpy, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cv_states as ST, cv_cam as CM
sc = bpy.context.scene; sc.frame_set(490); ST.apply("arch_drain"); CM.set_pose("arch_drain"); sc.eevee.taa_render_samples = 8
r = sc.render; r.resolution_percentage = 100; sc.eevee.taa_render_samples = 8
r.use_border = True; r.use_crop_to_border = True
r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = 0.10, 0.75, 0.38, 0.52
r.filepath = sys.argv[-1]; r.image_settings.color_management = "FOLLOW_SCENE"
bpy.ops.render.render(write_still=True)
