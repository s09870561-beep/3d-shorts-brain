# blender -b sniper.blend --python strip.py -- out.png f f f ...
import bpy,sys
a=sys.argv[sys.argv.index("--")+1:]; sc=bpy.context.scene; r=sc.render; r.resolution_percentage=25; sc.eevee.taa_render_samples=8
import numpy as np
fr=[int(x) for x in a[1:]]
for f in fr:
    sc.frame_set(f); r.filepath=rf"D:\3d shorts\_temp\sniper\s_{f:04d}.png"; bpy.ops.render.render(write_still=True)
