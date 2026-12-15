# v2 look: shared helpers. Reuses v1 common.py (rig, world props, wood, shard, splines), then replaces sky, engine settings, wood textures and the splinter.
exec(compile(open("D:/3d shorts/splinter/scripts/common.py",encoding="utf-8").read(),"common","exec"))
for x_ in list(D.materials): D.materials.remove(x_)
for x_ in list(D.meshes):
    if not x_.users: D.meshes.remove(x_)
TEX4=ROOT+"assets/splinter/tex/rough_wood_"; FPR=ROOT+"assets/splinter/tex/fingerprint.png"
# ---- engine
for k_,v_ in dict(use_raytracing=True,ray_tracing_method="SCREEN",use_fast_gi=True,fast_gi_method="AMBIENT_OCCLUSION_ONLY",fast_gi_distance=0.,fast_gi_ray_count=2,fast_gi_step_count=8,shadow_ray_count=2,shadow_step_count=6,shadow_resolution_scale=1.,light_threshold=.01).items():
    try: setattr(e_,k_,v_)
    except Exception as x_: print("eevee",k_,x_)
rt_=e_.ray_tracing_options
for k_,v_ in dict(resolution_scale="2",screen_trace_quality=.5,screen_trace_thickness=.6,trace_max_roughness=.5,use_denoise=True).items():
    try: setattr(rt_,k_,v_)
    except Exception as x_: print("rt",k_,x_)
# ---- world: camera sees a soft blue glow (like a lit studio wall), everything else sees a studio with two softboxes
w=NT("World2","W"); lp=w.n("ShaderNodeLightPath").outputs[0]; P("bgk",1.); P("soft",1.); P("sbx",-.5); P("sby",-.5); P("sbz",.7)
wn=w.sep(w.tc("Window")); rr_=w.vf("LENGTH",w.comb(w.f("MULTIPLY",w.f("SUBTRACT",wn[0],.5),.95),w.f("MULTIPLY",w.f("SUBTRACT",wn[1],.56),1.15),0.)); gk=w.mr(rr_,.05,.80,1.22,.34,smooth=True)
bgc=w.comb(w.prop("bgr"),w.prop("bgg"),w.prop("bgb")); bgc=w.vf("SCALE",bgc,sc=w.f("MULTIPLY",gk,w.prop("bgk"))); b2=w.n("ShaderNodeBackground"); w.put(b2.inputs[0],bgc)
dr_=w.tc("Generated"); kd_=w.vf("NORMALIZE",w.comb(w.prop("sbx"),w.prop("sby"),w.prop("sbz"))); box1=w.mr(w.vf("DOT_PRODUCT",dr_,kd_),.80,.90,smooth=True); box2=w.mr(w.vf("DOT_PRODUCT",dr_,(.82,.25,.50)),.90,.95,smooth=True); up_=w.mr(w.sep(dr_)[2],-.4,.9,.35,1.15)
amb_=w.vf("SCALE",w.comb(w.prop("ambr"),w.prop("ambg"),w.prop("ambb")),sc=w.f("MULTIPLY",up_,w.prop("amb"))); sb=w.f("MULTIPLY",w.f("ADD",w.f("MULTIPLY",box1,5.),w.f("MULTIPLY",box2,3.5)),w.prop("soft")); amb_=w.vf("ADD",amb_,w.vf("SCALE",(1.,.95,.88),sc=w.f("MULTIPLY",sb,w.prop("amb")))); b1=w.n("ShaderNodeBackground"); w.put(b1.inputs[0],amb_)
w.t.links.new(w.mixs(lp,b1.outputs[0],b2.outputs[0]),w.out.inputs[0]); sc.world=w.m
try: w.m.sun_threshold=1e6
except Exception as x_: print(x_)
BLUE=(.030,.36,.86)
def shot2(path,pct=50,spp=24,mb=False):
    globals()["r"]=bpy.context.scene.render; t=shot(path,pct,spp,mb); print(os.path.basename(path),round(t,1),"s"); return t
def fit(nm,vals): o=D.materials[nm]; return o
def grid_faces(ny,nx,wrap=False):
    j,i=np.meshgrid(np.arange(ny-1),np.arange(nx if wrap else nx-1),indexing="ij"); i1=(i+1)%nx; return np.stack([j*nx+i,j*nx+i1,(j+1)*nx+i1,(j+1)*nx+i],-1).reshape(-1,4)
def nmesh(nm,vs,fs,mats,c,smooth=True):
    """fast mesh from numpy arrays (n,3) and (m,k)"""
    vs=np.asarray(vs,np.float32); fs=np.asarray(fs,np.int32); m=D.meshes.new(nm); m.vertices.add(len(vs)); m.vertices.foreach_set("co",vs.ravel()); k=fs.shape[1]; m.loops.add(fs.size); m.loops.foreach_set("vertex_index",fs.ravel()); m.polygons.add(len(fs)); m.polygons.foreach_set("loop_start",np.arange(0,fs.size,k,dtype=np.int32)); m.update(calc_edges=True); m.validate()
    for x in(mats if isinstance(mats,(list,tuple)) else [mats]): m.materials.append(x)
    m.polygons.foreach_set("use_smooth",np.full(len(m.polygons),smooth)); return link(D.objects.new(nm,m),c)
# ---- THE splinter: one profile for every scale. s = distance from the tip in mm. It breaks at SPL_L.
SPL_L,SPL_W=3.6,.72
SPLF=[(.35,.86),(1.45,1.04),(2.55,.80),(3.75,1.10),(4.85,.84),(5.75,1.16)]          # split faces: (direction, distance)
def spl_r(a,s):
    """split wood: flat faces with sharp edges, long fibres, small steps where fibres tore off"""
    z=s/SPL_L; pr=np.clip(z/.62,0,1)**.78*(1+.22*np.clip(z-1,0,3)); inv=0.
    for i,(f_,h_) in enumerate(SPLF): hh=h_*(1+.10*np.sin(.75*s+i*2.1)+.05*np.tanh(9*np.sin(1.9*s+i*1.7))); inv=inv+np.maximum(np.cos(a-f_-.04*s),0.)**14/hh**14
    b=(inv+1e-9)**(-1/14.); b=np.minimum(b,1.5); b=b*(1+.035*np.cos(17*a+1.+.2*s)+.030*np.cos(31*a+2.+.35*s)+.02*np.cos(53*a+.3*s)); return SPL_W/2*pr*b
def spl_axis(s): return np.stack([.055*np.sin(.62*s+.4)*np.minimum(s,4)*.6,.03*np.sin(.9*s+2.)*np.minimum(s,4)*.5],-1)
def spl_jag(a): return .30*np.sin(3*a+1.)+.24*np.sin(7*a+2.6)+.20*np.sin(13*a+.4)+.13*np.sin(23*a+1.9)
def spl_mesh(nm,c,mat,s0=0.,s1=SPL_L,unit=1.,jag0=False,jag1=True,n=96,m=260):
    """piece of the splinter between s0 and s1 (mm), along +Z, tip at z=0. jag: torn end"""
    a=np.linspace(0,2*pi,n,endpoint=False); t=np.linspace(0,1,m)**(1.5 if s0==0 else 1.); A,T=np.meshgrid(a,t); S=s0+(s1-s0)*T; J=spl_jag(A)
    if jag1: S=S+J*np.clip((T-.72)/.28,0,1)**2
    if jag0: S=S+J*np.clip((.35-T)/.35,0,1)**2
    r_=spl_r(A,np.maximum(S,0)); ax=spl_axis(S.ravel()).reshape(m,n,2); v=np.stack([ax[...,0]+r_*np.cos(A),ax[...,1]+r_*np.sin(A)*.74,S],-1).reshape(-1,3); fs=grid_faces(m,n,True).tolist(); vs=v
    for k,on in((0,jag0 or s0>0),(m-1,True)):
        rim=np.arange(n)+k*n; ce=v[rim].mean(0); ce[2]+=(.10 if k==0 else -.10); rings=[vs[rim]*(1-q_)+ce*q_+np.array([0,0,1.])*(np.sin(a*9+q_*7)*.10*(1-q_)*(1 if k else -1))[:,None] for q_ in(.35,.7)]; b0=len(vs); vs=np.vstack([vs]+rings+[ce[None]])
        for i in range(n):
            i1=(i+1)%n; q0=[(rim[i],rim[i1],b0+i1,b0+i),(b0+i,b0+i1,b0+n+i1,b0+n+i)]; q1=(b0+n+i,b0+n+i1,b0+2*n); fs+=[f if k else f[::-1] for f in q0]+[q1 if k else q1[::-1]]
    o=mesh(nm,vs*unit,fs,mat,c); ang_=np.arctan2(vs[:,1]/.74,vs[:,0]); setuv(o.data,np.stack([np.abs(ang_)/pi*1.2,vs[:,2]],-1)); attrf(o.data,"smm",vs[:,2]); attrf(o.data,"rpos",vs,"FLOAT_VECTOR"); core=np.zeros(len(vs)); core[n*m:]=1.; attrf(o.data,"core",core); return o
def spl_wood(nm,bump=1.,spec=.35):
    """dark weathered outside, pale fresh wood where it is torn. UV in mm"""
    q=NT(nm); uv=q.attr("UVMap","Vector"); ob_=q.sep(q.attr("rpos","Vector")); uv=q.mix(q.mr(q.attr("core"),.0,.02),uv,q.comb(q.f("ADD",ob_[0],q.f("MULTIPLY",ob_[1],.7)),ob_[2],0.)); u2=q.mp(uv,loc=(.31,.12,0),sc=(.16,.075,1)); c=q.img(TEX4+"diff_4k.jpg",u2); g=q.rgb(c)[1]; fib=q.noise(q.mp(uv,sc=(26.,1.1,1)),1.,4); fi2=q.noise(q.mp(uv,sc=(70.,4.,1)),1.,2)
    k=q.f("ADD",q.f("MULTIPLY",g,1.1),q.f("MULTIPLY",q.f("SUBTRACT",fib,.5),1.1)); c=q.ramp(k,[(-.05,(.035,.016,.009)),(.08,(.150,.072,.034)),(.22,(.31,.165,.080)),(.45,(.56,.35,.19))]); core=q.attr("core"); c=q.mix(core,c,q.mix(fib,(.50,.29,.15),(.66,.43,.24)))
    h=q.f("ADD",q.f("MULTIPLY",g,.8),q.f("ADD",q.f("MULTIPLY",fib,.9),q.f("MULTIPLY",fi2,.35))); q.h=h; q.col=c; q.fin(q.bsdf(col=c,rough=q.mr(fib,.3,.7,.80,.60),spec=spec,nrm=q.bump(h,1.*bump,.10))); return q
print("COMMON2 ok")
