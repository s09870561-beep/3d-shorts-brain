exec(open(r"D:\3d shorts\freefall\scripts\f12_bake.py").read()); exec(open(r"D:\3d shorts\freefall\scripts\f_snap.py").read())
noanim(); sc.eevee.taa_render_samples=12
def sheet(frs,w=405,h=720,lim=150):
    t=time.time()
    for f in frs:
        show(f); snap(f't{f:04d}.jpg',w,h,False)
        if time.time()-t>lim: print('stopped after',f); break
