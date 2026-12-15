import bpy, numpy as np, bmesh
def arr(img):
    a = np.empty(img.size[0]*img.size[1]*4, np.float32); img.pixels.foreach_get(a); return a.reshape(img.size[1], img.size[0], 4)
d = arr(bpy.data.images["sofa_02_diff.png"]); print("TEX| sofa diff mean", d[...,:3].reshape(-1,3).mean(0), "lum p5/p50/p95", np.percentile(d[...,:3]@[0.2126,0.7152,0.0722],[5,50,95]), bpy.data.images["sofa_02_diff.png"].colorspace_settings.name)
bc = arr(bpy.data.images["initialShadingGroup_baseColor.png"]); tr = arr(bpy.data.images["initialShadingGroup_transmission.png"]); mr = arr(bpy.data.images["initialShadingGroup_metallicRoughness.png"])
me = bpy.data.objects["PROP_JamJar_01"].data
bm = bmesh.new(); bm.from_mesh(me); uv = bm.loops.layers.uv.active; bm.faces.ensure_lookup_table()
# islands by face connectivity
fid = {}; comps=[]
for f in bm.faces:
    if f.index in fid: continue
    st=[f]; fid[f.index]=len(comps); c=[]
    while st:
        x=st.pop(); c.append(x)
        for e in x.edges:
            for g in e.link_faces:
                if g.index not in fid: fid[g.index]=len(comps); st.append(g)
    comps.append(c)
H,W = bc.shape[:2]
for i,c in enumerate(comps):
    uvs=np.array([l[uv].uv[:] for f in c for l in f.loops]); px=(np.clip(uvs[:,0],0,0.9999)*W).astype(int); py=(np.clip(uvs[:,1],0,0.9999)*H).astype(int)
    zs=[v.co.z for f in c for v in f.verts]; rs=[(v.co.x**2+v.co.y**2)**.5 for f in c for v in f.verts]
    nz = np.mean([f.normal.z for f in c]); nr = np.mean([ (f.normal.x*f.calc_center_median().x+f.normal.y*f.calc_center_median().y) for f in c])
    print("TEX| isl", i, "faces", len(c), "z", round(min(zs),3), round(max(zs),3), "r", round(min(rs),3), round(max(rs),3), "col", np.round(bc[py,px,:4].mean(0),3), "trans", round(float(tr[py,px,0].mean()),3), "rough", round(float(mr[py,px,1].mean()),3), "nr", round(nr,4), "nz", round(nz,2))
