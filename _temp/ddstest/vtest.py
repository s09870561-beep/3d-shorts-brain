import bpy, sys, time
a = sys.argv[sys.argv.index("--") + 1:]
mode, n = a[0], int(a[1])
T = "D:/3d shorts/assets/polyhaven/dam/tex/rock_face_03/"
src = {"jpg": [T + "rock_face_03_diff_2k.jpg", T + "rock_face_03_nor_gl_2k.jpg"],
       "dds": ["D:/3d shorts/_temp/ddstest/diff_bc1.dds", "D:/3d shorts/_temp/ddstest/nor_bc3.dds"]}[mode]
sc = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 256, 256
sc.eevee.taa_render_samples = 1
import bmesh
for i in range(n):
    me = bpy.data.meshes.new(f"p{i}"); bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    uv = bm.loops.layers.uv.new()
    for f in bm.faces:
        for l in f.loops: l[uv].uv = (l.vert.co.x + 0.5, l.vert.co.y + 0.5)
    bm.to_mesh(me); ob = bpy.data.objects.new(f"p{i}", me); sc.collection.objects.link(ob)
    ob.location = ((i % 8) - 3.5, (i // 8) - 3, 0)
    m = bpy.data.materials.new(f"m{i}"); nt = m.node_tree
    b = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED")
    for k, p in enumerate(src):
        im = bpy.data.images.load(p, check_existing=False)
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = im
        if k == 0: nt.links.new(t.outputs[0], b.inputs["Base Color"])
        else:
            im.colorspace_settings.name = "Non-Color"
            nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(t.outputs[0], nm.inputs[1]); nt.links.new(nm.outputs[0], b.inputs["Normal"])
            nt.links.new(t.outputs[1], b.inputs["Roughness"])
    me.materials.append(m)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam)
cam.location = (0, 0, 9); sc.camera = cam
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sc.collection.objects.link(sun)
sc.render.filepath = f"D:/3d shorts/_temp/ddstest/out_{mode}.png"
t = time.time(); bpy.ops.render.render(write_still=True); print("RENDER", time.time() - t)
im = bpy.data.images[0]; print("IMG", im.name, im.file_format, im.size[:])
