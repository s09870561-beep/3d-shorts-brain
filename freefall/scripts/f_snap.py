
import bpy,time
def snap(out,w=540,h=960,mb=None):
    sc=bpy.context.scene; r=sc.render; k=(r.resolution_x,r.resolution_y,r.resolution_percentage,r.filepath,r.image_settings.file_format,r.use_motion_blur); t=time.time()
    r.resolution_x,r.resolution_y,r.resolution_percentage=w,h,100; r.image_settings.file_format='JPEG'; r.filepath="D:/3d shorts/_temp/"+out; 
    if mb is not None: r.use_motion_blur=mb
    bpy.ops.render.render(write_still=True); r.resolution_x,r.resolution_y,r.resolution_percentage,r.filepath,r.image_settings.file_format,r.use_motion_blur=k; print(out,round(time.time()-t,1))
