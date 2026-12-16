"""Shared helpers: smooth keyed curves (no overshoot), spherical camera rig, billboards, gloved hand. Everything is a pure function of the frame number."""
import bpy,math,numpy as np
from mathutils import Vector,Matrix
def curve(tab):
    """{frame:(values)} -> f(frame): monotone cubic through the keys, clamped outside"""
    X=np.array(sorted(tab),float);Y=np.array([np.atleast_1d(tab[k]) for k in sorted(tab)],float)
    h=np.diff(X)[:,None];d=np.diff(Y,axis=0)/h;m=np.zeros_like(Y);m[0],m[-1]=d[0],d[-1]
    for i in range(1,len(X)-1):
        a,b=d[i-1],d[i];ok=a*b>0;w1,w2=2*h[i]+h[i-1],h[i]+2*h[i-1];m[i]=np.where(ok,(w1+w2)/(w1/np.where(ok,a,1)+w2/np.where(ok,b,1)),0)
    def f(x):
        x=min(max(x,X[0]),X[-1]);i=int(min(max(np.searchsorted(X,x)-1,0),len(X)-2));H=h[i][0];t=(x-X[i])/H
        v=(2*t**3-3*t*t+1)*Y[i]+(t**3-2*t*t+t)*H*m[i]+(-2*t**3+3*t*t)*Y[i+1]+(t**3-t*t)*H*m[i+1];return v if len(v)>1 else float(v[0])
    return f
def ss(a,b,x): t=min(1,max(0,(x-a)/(b-a)));return t*t*(3-2*t)
def ease_in(a,b,x,p=3): t=min(1,max(0,(x-a)/(b-a)));return t**p
def ease_out(a,b,x,p=3): t=min(1,max(0,(x-a)/(b-a)));return 1-(1-t)**p
def shake(f,hits):
    """decaying shake after each (frame,frames,amount)"""
    x=y=r=0.
    for f0,n,a in hits:
        if f0<=f<f0+n*3: u=(f-f0);e=a*math.exp(-u/n*1.5)*min(1,u/1.6);x+=e*math.sin(u*2.9+.4);y+=e*math.cos(u*2.3);r+=e*math.sin(u*2.1+1)*.6
    return x,y,r
def hand_noise(f,a): return a*(math.sin(f*.071)+.5*math.sin(f*.173+1.3)),a*(math.cos(f*.063+.7)+.5*math.sin(f*.149))
def rig(o,aim,d,az,el,lens,roll=0.,f=0.,hits=(),jit=.0012,dof=None):
    a,e=math.radians(az),math.radians(el);aim=Vector(aim);loc=aim+Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))*d
    q=(aim-loc).to_track_quat("-Z","Y");R=q.to_matrix();sx,sy,sr=shake(f,hits);nx,ny=hand_noise(f,jit) if jit else (0,0)
    loc=loc+R@Vector(((sx+nx)*d,(sy+ny)*d,0));M=Matrix.Translation(loc)@R.to_4x4()@Matrix.Rotation(math.radians(roll)+sr*1.2,4,"Z");o.matrix_world=M
    o.data.lens=lens;o.data.sensor_width=36
    if dof: o.data.dof.use_dof=True;o.data.dof.focus_distance,o.data.dof.aperture_fstop=dof
def project(o,p,W=1080,H=1920):
    v=o.matrix_world.inverted()@Vector(p)
    if v.z>-1e-6: return None
    k=o.data.lens/36*H;return (W/2+v.x/-v.z*k,H/2-v.y/-v.z*k)
def co(me): a=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get("co",a);return a.reshape(-1,3).astype(float)
def setco(me,V): me.vertices.foreach_set("co",np.ascontiguousarray(V,np.float32).ravel());me.update()
def setattr_f(me,n,v):
    a=me.attributes.get(n) or me.attributes.new(n,"FLOAT","POINT");a.data.foreach_set("value",np.ascontiguousarray(v,np.float32))
def oprop(o,**k):
    for n,v in k.items(): o[n]=float(v)
    o.update_tag()
def vis(o,on): o.hide_render=not on;o.hide_viewport=not on
def oat(nt,n): a=nt.nodes.new("ShaderNodeAttribute");a.attribute_type="OBJECT";a.attribute_name=n;return a.outputs["Fac"]
def math_(nt,op,*xs):
    m=nt.nodes.new("ShaderNodeMath");m.operation=op
    for i,x in enumerate(xs):
        if isinstance(x,bpy.types.NodeSocket): nt.links.new(x,m.inputs[i])
        else: m.inputs[i].default_value=x
    return m.outputs[0]
def puff_mat(mx,name,col="#F2FBFF",st=1.0):
    """soft cloud card: noise inside a round falloff; object props a (opacity) and s (seed)"""
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();N=mx["N"]
    tc=N(nt,"ShaderNodeTexCoord");se=oat(nt,"s");cx=nt.nodes.new("ShaderNodeCombineXYZ");nt.links.new(se,cx.inputs[2]);ad=nt.nodes.new("ShaderNodeVectorMath");nt.links.new(tc.outputs["Object"],ad.inputs[0]);nt.links.new(cx.outputs[0],ad.inputs[1])
    n=N(nt,"ShaderNodeTexNoise",Scale=1.9,Detail=8,Roughness=.64);nt.links.new(ad.outputs[0],n.inputs["Vector"]);ln=nt.nodes.new("ShaderNodeVectorMath");ln.operation="LENGTH";nt.links.new(tc.outputs["Object"],ln.inputs[0])
    r=math_(nt,"SUBTRACT",1.,ln.outputs["Value"]);nr=N(nt,"ShaderNodeMapRange",_interpolation_type="SMOOTHSTEP");nt.links.new(n.outputs[0],nr.inputs[0]);nr.inputs[1].default_value=.33;nr.inputs[2].default_value=.66;v=math_(nt,"MULTIPLY",math_(nt,"SMOOTH_MIN",r,1.,.1),math_(nt,"ADD",math_(nt,"MULTIPLY",nr.outputs[0],1.05),math_(nt,"MULTIPLY",r,.28)))
    mr=N(nt,"ShaderNodeMapRange",_interpolation_type="SMOOTHSTEP");nt.links.new(v,mr.inputs[0]);mr.inputs[1].default_value=.10;mr.inputs[2].default_value=.80;a=math_(nt,"MULTIPLY",mr.outputs[0],oat(nt,"a"),)
    e=N(nt,"ShaderNodeEmission",Color=mx["lin"](col),Strength=st);t=N(nt,"ShaderNodeBsdfTransparent");mi=N(nt,"ShaderNodeMixShader");nt.links.new(math_(nt,"MINIMUM",a,.97),mi.inputs[0]);nt.links.new(t.outputs[0],mi.inputs[1]);nt.links.new(e.outputs[0],mi.inputs[2]);nt.links.new(mi.outputs[0],N(nt,"ShaderNodeOutputMaterial").inputs[0])
    m.surface_render_method="BLENDED";m.use_transparent_shadow=False;return m
def cards(mx,pre,n,m,col):
    out=[];me=bpy.data.meshes.new(pre+"card");me.from_pydata([(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)],[],[(0,1,2,3)]);me.materials.append(m)
    for i in range(n): o=bpy.data.objects.new("%s%02d"%(pre,i),me);mx["coll"](col).objects.link(o);o.visible_shadow=False;oprop(o,a=0,s=i*3.17);vis(o,False);out.append(o)
    return out
def set_card(o,cam,loc,size,a,spin=0.,seed=None):
    on=a>.004;vis(o,on)
    if on: o.matrix_world=Matrix.Translation(loc)@cam.matrix_world.to_3x3().to_4x4()@Matrix.Rotation(spin,4,"Z")@Matrix.Scale(size,4);oprop(o,a=a,**({} if seed is None else {"s":seed}))
def teeth(o,y0=.0300,pitch=.00095,n=38,side=.00042,face=.00022):
    """cut real teeth into the tweezer blades: cross-cuts near the tip; every other row is pushed out at the edges and in on the gripping face"""
    import bmesh
    bm=bmesh.new();bm.from_mesh(o.data);Y=[y0+pitch*k for k in range(n)]
    for y in Y: bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,y,0),plane_no=(0,1,0),dist=1e-7)
    bm.verts.ensure_lookup_table();hw={};rows={}
    for v in bm.verts:
        j=round((v.co.y-y0)/pitch)
        if 0<=j<n and abs(v.co.y-Y[j])<2e-5: rows.setdefault((j,v.co.z>.0014+.0091*min(1,max(0,(v.co.y+.0691)/.1375))),[]).append(v)
    for (j,top),vs in rows.items():
        if j%2==0: continue
        h=max(abs(v.co.x) for v in vs);zi=min(v.co.z for v in vs) if top else max(v.co.z for v in vs);zo=max(v.co.z for v in vs) if top else min(v.co.z for v in vs)
        for v in vs:
            if abs(v.co.x)>.80*h: v.co.x*=1+side/max(abs(v.co.x),1e-4)
            if abs(v.co.z-zi)<abs(v.co.z-zo): v.co.z+=(-face if top else face)
    bm.to_mesh(o.data);bm.free()
# ---------- gloved hand from the Blender Studio hand scan (CC0); finger bones read from its face sets ----------
CH=dict(index=(19,16,3),middle=(18,15,4),ring=(17,14,5),pinky=(13,12,11),thumb=(23,22,21))
def hand(R,mat,curls,spread={},name="AR_Hand",thumb_axis=(.35,-.10,-.93),thumb_off=(.019,-.021,.004)):
    """curls: finger -> 3 angles in degrees. Returns object + joints dict (posed tips). Hand space: fingers -z, palm +y, thumb +x"""
    with bpy.data.libraries.load(R+r"\assets\human_base_meshes\human-base-meshes-bundle-v1.4.1\human_base_meshes_bundle.blend") as (a,b): b.objects=["Hand  - Realistic"]
    o=b.objects[0];me=o.data;o.modifiers.clear();V=co(me);fs=me.attributes[".sculpt_face_set"];S_={}
    for p in me.polygons: S_.setdefault(fs.data[p.index].value,set()).update(p.vertices)
    out=V.copy();tips={}
    for fn,(a,b_,c) in CH.items():
        aim=None
        seq=[S_[24],S_[a],S_[b_],S_[c]];J=[V[list(seq[i]&seq[i+1])].mean(0) for i in range(3)];far=V[list(seq[3])];J.append(far[np.argmax(np.linalg.norm(far-J[2],axis=1))])
        idx=sorted(seq[1]|seq[2]|seq[3]|{v for v in S_[10] if np.linalg.norm(V[v]-J[3])<.022});P=V[idx];Q=P.copy()
        base=(J[3]-J[0])/np.linalg.norm(J[3]-J[0])
        ax=np.array(thumb_axis,float) if fn=="thumb" else np.cross(base,(0,1,0));ax/=np.linalg.norm(ax);ang=curls.get(fn,(0,0,0));JJ=[j.copy() for j in J];T=[np.eye(4)]
        M=Matrix.Identity(4);sp=spread.get(fn,0)
        for k in range(3):
            j=Vector(J[k]);rr=Matrix.Rotation(math.radians(ang[k]),4,Vector(ax))
            if k==0 and fn=="thumb" and thumb_off:
                t=np.array(tips["index"])+np.array(thumb_off);tgt=Vector(t)-j
                # where the tip would end with only the two outer joints bent, then swing the base joint to hit the target
                q=Vector(J[3])
                for kk in(2,1): jj=Vector(J[kk]);q=jj+Matrix.Rotation(math.radians(ang[kk]),3,Vector(ax))@(q-jj)
                rr=(q-j).rotation_difference(tgt).to_matrix().to_4x4()
            if k==0 and sp: rr=Matrix.Rotation(math.radians(sp),4,"Y")@rr
            M=M@Matrix.Translation(j)@rr@Matrix.Translation(-j);T.append(np.array(M))
        Ph=np.c_[P,np.ones(len(P))];w=np.zeros((len(P),4));prev=np.ones(len(P))
        for k in range(3):
            dr=(J[k+1]-J[k]) if k else (J[1]-J[0]);dr=dr/np.linalg.norm(dr);s=(P-J[k])@dr;t=np.clip((s+.007)/.014,0,1);t=t*t*(3-2*t);t=np.minimum(t,prev);w[:,k]+=prev-t;prev=t
        w[:,3]=prev;Q=sum((Ph@T[k].T)[:,:3]*w[:,k:k+1] for k in range(4));out[idx]=Q;tips[fn]=Vector((T[3]@np.r_[J[3],1])[:3])
    setco(me,out);me.materials.clear();me.materials.append(mat);me.polygons.foreach_set("material_index",[0]*len(me.polygons));me.polygons.foreach_set("use_smooth",[True]*len(me.polygons));o.name=name;o.parent=None
    m=o.modifiers.new("Sub","SUBSURF");m.levels=m.render_levels=2;return o,tips
