# shared helpers for the splinter reel (exec'd into one namespace). Every set is a collection; every frame is a function of its number.
import bpy,math,random,bmesh,os,time,json
import numpy as np
from mathutils import Vector as V,Matrix as M,Quaternion as Q
from math import radians as R,sin,cos,pi,exp
ROOT="D:/3d shorts/"; TEX=ROOT+"assets/splinter/tex/rough_wood_"; TMP=ROOT+"_temp/splinter/"
exec(open(ROOT+"dragon/scripts/lib.py").read())          # coll, link, mesh, NT, ss, aim
for o in list(D.objects): D.objects.remove(o)
sc=bpy.context.scene; r=sc.render; r.engine="BLENDER_EEVEE"; r.resolution_x=1080; r.resolution_y=1920; r.fps=30; sc.frame_start=1; sc.frame_end=1078; r.use_persistent_data=True
for c in("01_Hand_Wood","02_Finger_Cutaway","03_Cells","04_Old_Splinter","06_FX","07_Camera_Light","08_Asset_Anchors"): coll(c)
RIG=empty("CAM_RIG_MASTER","07_Camera_Light"); RIG.rotation_mode="QUATERNION"; cd=D.cameras.new("Camera"); CAM=D.objects.new("Camera",cd); link(CAM,"07_Camera_Light"); CAM.parent=RIG; sc.camera=CAM; cd.sensor_fit="VERTICAL"; cd.sensor_height=36; cd.sensor_width=20.25; cd.clip_start=.01; cd.clip_end=3000
def cam(p,t,lens,foc=0,fst=4.,roll=0):
    RIG.location=V(p); RIG.rotation_quaternion=aim(p,t,roll); cd.lens=lens; cd.dof.use_dof=foc>0; cd.dof.focus_distance=foc or 5; cd.dof.aperture_fstop=fst
def sun(nm,d,e,col_,ang=8.,shadow=True):
    """light coming FROM direction d; suns only, so every set can have its own scale"""
    o=D.objects.get(nm)
    if not o: l=D.lights.new(nm,"SUN"); o=D.objects.new(nm,l); link(o,"07_Camera_Light")
    o.rotation_euler=(-V(d)).to_track_quat('-Z','Y').to_euler(); o.data.energy=e; o.data.color=col_; o.data.angle=R(ang); o.data.use_shadow=shadow; o.hide_render=e<=0
    if hasattr(o.data,"use_shadow_jitter"): o.data.use_shadow_jitter=True
    return o
def show(*names):
    for c in D.collections: c.hide_render=c.name not in names+("07_Camera_Light",)
# world: flat colour for the camera, separate ambient light
w=NT("World","W"); lp=w.n("ShaderNodeLightPath").outputs[0]
def P(n,v):
    sc[n]=float(v)
for n in("bgr","bgg","bgb","amb","ambr","ambg","ambb"): P(n,.5)
b1=w.n("ShaderNodeBackground"); w.put(b1.inputs[0],w.comb(w.prop("ambr"),w.prop("ambg"),w.prop("ambb"))); w.put(b1.inputs[1],w.prop("amb")); b2=w.n("ShaderNodeBackground"); w.put(b2.inputs[0],w.comb(w.prop("bgr"),w.prop("bgg"),w.prop("bgb"))); w.t.links.new(w.mixs(lp,b1.outputs[0],b2.outputs[0]),w.out.inputs[0]); sc.world=w.m
def world(bg,amb,col_=(1,1,1)):
    for n,v in zip(("bgr","bgg","bgb"),bg): P(n,v)
    P("amb",amb)
    for n,v in zip(("ambr","ambg","ambb"),col_): P(n,v)
BLUE=(.018,.33,.92)
vs_=sc.view_settings; sc.display_settings.display_device="sRGB"; vs_.view_transform="AgX"
for l in("AgX - Medium High Contrast","Medium High Contrast"):
    try: vs_.look=l; break
    except TypeError: pass
im=r.image_settings
try: im.media_type="IMAGE"
except Exception: pass
im.file_format="PNG"; im.color_mode="RGB"; im.color_management="FOLLOW_SCENE"; im.compression=15
e_=sc.eevee
for k,v in dict(use_raytracing=False,use_shadows=True,shadow_ray_count=1,shadow_step_count=4,shadow_resolution_scale=.5,light_threshold=.02,use_fast_gi=False).items():
    try: setattr(e_,k,v)
    except Exception as x: print("eevee",k,x)
def shot(path,pct=50,spp=12,mb=False):
    r.resolution_percentage=pct; e_.taa_render_samples=spp; r.use_motion_blur=mb; r.motion_blur_shutter=.5; sc.update_tag(); r.filepath=path; t=time.time(); bpy.ops.render.render(write_still=True); return time.time()-t
def setv(ob,co):
    me=ob.data; me.vertices.foreach_set("position" if False else "co",np.asarray(co,dtype=np.float32).ravel()); me.update()
def attrf(me,name,arr,typ="FLOAT",dom="POINT"):
    a=me.attributes.get(name) or me.attributes.new(name,typ,dom); a.data.foreach_set("value" if typ in("FLOAT","INT") else "vector",np.asarray(arr,dtype=np.float32).ravel()); return a
def lerp(a,b,t): return a+(b-a)*t
def key(f,*k):
    """piecewise smooth keys: (frame,value)... value may be a number or tuple"""
    if f<=k[0][0]: return V(k[0][1]) if isinstance(k[0][1],(tuple,list)) else k[0][1]
    for (a,x),(b,y) in zip(k,k[1:]):
        if f<=b:
            t=ss(f,a,b); return V(x).lerp(V(y),t) if isinstance(x,(tuple,list)) else lerp(x,y,t)
    return V(k[-1][1]) if isinstance(k[-1][1],(tuple,list)) else k[-1][1]
def spline(f,ks):
    """smooth path through keys (monotone Hermite on time), no stop at every key. ks=[(frame,(values..))]"""
    T=np.array([k[0] for k in ks],float); Y=np.array([np.ravel(k[1]) for k in ks],float)
    if f<=T[0]: return Y[0]
    if f>=T[-1]: return Y[-1]
    i=int(np.searchsorted(T,f,side="right")-1); h=np.diff(T); dl=np.diff(Y,axis=0)/h[:,None]; m=np.zeros_like(Y)
    for j in range(1,len(T)-1):
        a,b=dl[j-1],dl[j]; w1=2*h[j]+h[j-1]; w2=h[j]+2*h[j-1]; ok=a*b>0; m[j]=np.where(ok,(w1+w2)/np.where(ok,w1/np.where(ok,a,1)+w2/np.where(ok,b,1),1),0)
    t=(f-T[i])/h[i]; return (2*t**3-3*t**2+1)*Y[i]+(t**3-2*t**2+t)*h[i]*m[i]+(-2*t**3+3*t**2)*Y[i+1]+(t**3-t**2)*h[i]*m[i+1]
def sn(x): return np.sin(x)
def ns(p,s=1.,seed=0.):
    """cheap smooth numpy noise (sum of sines), p (n,3) -> about -1..1"""
    q=p*s+seed; x,y,z=q[:,0],q[:,1],q[:,2]; return (sn(1.7*x+1.3*sn(1.1*y+.3)+.5)+sn(1.9*y+1.2*sn(1.3*z+1.7)+2.1)+sn(1.6*z+1.1*sn(1.2*x+.9)+4.2))/3
def sstep(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def shake(f,f0,amp,dur=10,frq=2.3):
    if f<f0 or f>f0+dur: return V((0,0,0))
    k=amp*exp(-(f-f0)/(dur*.32)); return V((sin((f-f0)*frq+.6),cos((f-f0)*frq*1.17),sin((f-f0)*frq*.83+1.4)))*k
# ---- wood, same look at every scale: UV map with the grain along V
def wood(nm,su=1.,sv=1.,nst=1.2,tint=(1,1,1),gain=1.,fog=0.,dirt=None):
    q=NT(nm); uv=q.mp(q.attr("UVMap","Vector"),sc=(su,sv,1)); c=q.img(TEX+"diff_2k.jpg",uv); rr=q.img(TEX+"rough_2k.jpg",uv,nc=True); nn=q.nmap(q.img(TEX+"nor_gl_2k.jpg",uv,nc=True),nst)
    c=q.mix(1.,c,tuple(t*gain for t in tint),"MULTIPLY"); rg=q.mr(q.rgb(rr)[0],.2,.9,.55,.92); q.col,q.nn,q.rg,q.uv=c,nn,rg,uv; return q
def setuv(me,uv):
    l=me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap"); li=np.empty(len(me.loops),int); me.loops.foreach_get("vertex_index",li); l.data.foreach_set("uv",np.asarray(uv,np.float32)[li].ravel())
def shard(nm,c,mat,L=4.2,W=.5,seed=1,n=40,m=90,flat=.7,jag=.12,tip=.45,uvs=1.,top=.75):
    """wood splinter along +Z: sharp tip at z=0, snapped jagged end at z=L"""
    rg=np.random.default_rng(seed); a=np.linspace(0,2*pi,n,endpoint=False); z=np.linspace(0,1,m); A,Z=np.meshgrid(a,z); ph=rg.uniform(0,6,12)
    base=1+.22*np.cos(2*A+ph[0])+.12*np.cos(3*A+ph[1])+.10*np.cos(5*A+ph[2])+.05*np.cos(9*A+ph[3]+1.2*Z)+.035*np.cos(14*A+ph[4])     # long fibres = constant along z
    prof=np.clip(Z/tip,0,1)**.8*(1-.18*np.clip((Z-.5)/.5,0,1)); step=.10*np.tanh(8*np.sin(5*Z+A+ph[5]))*np.cos(A+ph[6]); rad=W/2*base*(prof+step*prof)
    zz=Z*L; j=np.sin(3*A+ph[7])*.5+np.sin(7*A+ph[8])*.35+np.sin(13*A+ph[9])*.3; zz=zz+jag*L*j*np.clip((Z-top)/(1-top),0,1)**2
    x=rad*np.cos(A)+W*.18*np.sin(2.2*Z+ph[10])*Z; y=rad*np.sin(A)*flat; vs=np.stack([x,y,zz],-1).reshape(-1,3)
    fs=[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for i in range(m-1) for k in range(n)]; ce=len(vs); vs=np.vstack([vs,[[x[-1].mean(),y[-1].mean(),L*(1-.06)]]]); fs+=[((m-1)*n+k,(m-1)*n+(k+1)%n,ce) for k in range(n)]
    o=mesh(nm,vs,fs,mat,c); uv=np.stack([np.abs(A-pi)/(2*pi)*W*3.2*uvs,zz*uvs],-1).reshape(-1,2); uv=np.vstack([uv,[[.1,L*uvs]]]); setuv(o.data,uv); return o
