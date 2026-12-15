"""Fast framing check (Workbench, seconds): blender -b dam.blend --python dm_frame.py -- <state> <out.png> <pose|x,y,z;tx,ty,tz;lens>
Draws 9:16 safe-zone guides (top 15% / bottom 25%) into the PNG."""
import bpy, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import dm_states as ST, dm_cam as CM
a = sys.argv[sys.argv.index("--") + 1:]
state, out0, poses = a[0], a[1], a[2].split("|")
sc = bpy.context.scene
ST.apply(state, flow=1.3)
sc.render.engine = "BLENDER_WORKBENCH"
sh = sc.display.shading
sh.light = "STUDIO"; sh.color_type = "TEXTURE"; sh.show_shadows = False; sh.show_cavity = False
sc.render.resolution_percentage = 100; sc.render.resolution_x, sc.render.resolution_y = 360, 640
sc.render.use_compositing = False
sc.render.image_settings.color_management = "FOLLOW_SCENE"
sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"; sc.view_settings.exposure = 0
for k, pose in enumerate(poses):
    if ";" in pose:
        p, t, lens = pose.split(";")
        CM.POSES["_tmp"] = (tuple(map(float, p.split(","))), tuple(map(float, t.split(","))), float(lens), 11.0, tuple(map(float, t.split(","))))
        pose = "_tmp"
    CM.set_pose(pose)
    out = out0.replace(".png", f"_{k}.png")
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(out); w, h = im.size; px = list(im.pixels)
    for yy in (int(h * 0.25), int(h * 0.85)):          # pixel rows from the bottom: bottom 25% line, top 15% line
        for xx in range(0, w, 2):
            i = (yy * w + xx) * 4; px[i:i + 4] = [1.0, 0.1, 0.6, 1.0]
    im.pixels = px; im.save(); bpy.data.images.remove(im)
    print("FRAME", state, k, a[2].split("|")[k], out)
