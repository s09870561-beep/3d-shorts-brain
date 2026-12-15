import bpy, numpy as np
T="D:/3d shorts/assets/polyhaven/dam/tex/rock_face_03/"
def px(p):
    im=bpy.data.images.load(p, check_existing=False); im.colorspace_settings.name="Non-Color"
    a=np.empty(im.size[0]*im.size[1]*4,np.float32); im.pixels.foreach_get(a); return a.reshape(im.size[1],im.size[0],4)
a=px(T+"rock_face_03_diff_2k.jpg"); b=px("D:/3d shorts/_temp/ddstest/diff_bc1.dds")
print("same", np.abs(a[...,:3]-b[...,:3]).mean(), "flipped", np.abs(a[::-1,:,:3]-b[...,:3]).mean())
r=px(T+"rock_face_03_rough_2k.jpg"); n=px("D:/3d shorts/_temp/ddstest/nor_bc3.dds")
print("alpha-rough", np.abs(r[...,0]-n[...,3]).mean())
