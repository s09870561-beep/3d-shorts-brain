"""Face shape keys for YOU (blink, jaw, brow_up, eyes_side) so the close-ups breathe. face(o, blink, jaw, brow, look). Safe to rerun."""
import bpy,numpy as np
from mathutils import Matrix
def face_keys(name="YOU"):
    o=bpy.data.objects[name];me=o.data
    if me.shape_keys and "jaw" in me.shape_keys.key_blocks:return o
    v=np.zeros(len(me.vertices)*3,np.float32);me.vertices.foreach_get("co",v);v=v.reshape(-1,3).astype(float)
    eye=np.zeros(len(v),bool)
    for p in me.polygons:
        if p.material_index==me.materials.find("M_Eye"):eye[list(p.vertices)]=True
    sk=~eye;x,y,z=v.T;ez=1.574;R=.0139
    if not me.shape_keys:o.shape_key_add(name="Basis",from_mix=False)
    cl=lambda a:np.clip(a,0,1)
    # blink: upper lid slides down over the eyeball to the lower lid line
    b=v.copy()
    for cx in(.033,-.033):
        c=np.array((cx,-.122,ez));r=v-c;d=np.linalg.norm(r,axis=1)
        w=sk*(r[:,1]<-.006)*(d<.021)*cl((.016-r[:,2])/.016)*(r[:,2]>-.0015)*cl((.021-np.abs(r[:,0]))/.006)
        tgt=r.copy();tgt[:,2]=r[:,2]+(-.0068-0.)*w*cl(1-np.maximum(r[:,2],0)/.016)**.5
        n=np.linalg.norm(tgt,axis=1);push=(w>0)&(n<R+.0012);tgt[push]*=((R+.0012)/n[push])[:,None]
        b[w>0]=(c+tgt)[w>0]
    k=o.shape_key_add(name="blink",from_mix=False);k.data.foreach_set("co",b.astype(np.float32).ravel())
    # jaw: everything under the mouth seam turns about the jaw hinge
    j=v.copy();th=np.radians(9.);hy,hz=-.035,1.538
    w=sk*cl((1.4983-z)/.0025)*cl((.072-np.abs(x))/.02)*cl((-.015-y)/.03)*cl((z-1.36)/.05)
    dy,dz=y-hy,z-hz;a=th*w;j[:,1]=hy+dy*np.cos(a)+dz*np.sin(a);j[:,2]=hz-dy*np.sin(a)+dz*np.cos(a)
    k=o.shape_key_add(name="jaw",from_mix=False);k.data.foreach_set("co",j.astype(np.float32).ravel())
    # worried brows: inner ends lift most
    br=v.copy();w=sk*(y<-.095)*np.exp(-((z-(ez+.021))/.011)**2)*cl((.068-np.abs(x))/.015)*(1.25-np.abs(x)/.06*.75);br[:,2]+=.0036*w;br[:,1]-=.0008*w
    k=o.shape_key_add(name="brow_up",from_mix=False);k.data.foreach_set("co",br.astype(np.float32).ravel())
    # eyes look sideways (to his left = +x)
    ey=v.copy()
    for cx in(.033,-.033):
        c=np.array((cx,-.122,ez));m=eye&(np.sign(x)==np.sign(cx));M=np.array(Matrix.Rotation(np.radians(18),3,"Z"))
        ey[m]=(v[m]-c)@M.T+c
    k=o.shape_key_add(name="eyes_side",from_mix=False);k.data.foreach_set("co",ey.astype(np.float32).ravel())
    return o
def face(name="YOU",blink=0.,jaw=0.,brow=0.,look=0.):
    kb=bpy.data.objects[name].data.shape_keys.key_blocks
    for n,val in(("blink",blink),("jaw",jaw),("brow_up",brow),("eyes_side",look)):
        kb[n].slider_min=-1.;kb[n].value=float(val)
