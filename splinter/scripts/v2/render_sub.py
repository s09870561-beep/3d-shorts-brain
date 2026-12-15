# blender -b --factory-startup --python render_sub.py -- <outdir> <group A|C|D> <plan.json> : true motion blur. Renders K moments inside the shutter of each planned frame. plan = {"frame":[K,spp]}
import sys,os,json
A_=sys.argv[sys.argv.index("--")+1:]; OUTD,GR,PLAN=A_[:3]; REV=len(A_)>3; G={"__name__":"job"}; S_="D:/3d shorts/splinter/scripts/v2/"; SETS=dict(A=("common2","sdf","set_a2","anim_a","set_b2","pus2","anim_b"),C=("common2","sdf","set_c2","cells_c","anim_c"),D=("common2","sdf","set_c2","set_d2")); os.makedirs(OUTD,exist_ok=True); SH=.42
for n in SETS[GR]: exec(compile(open(S_+n+".py",encoding="utf-8").read(),n,"exec"),G)
import numpy as np
if GR=="C":
    OF=G["OFFS"].copy(); F0,F1=G["F0_"],G["F1_"]; cells0=G["cells"]
    def off_at(f): x=min(max(min(f,556),F0),F1)-F0; i=min(int(x),len(OF)-2); u=x-i; return OF[i]*(1-u)+OF[i+1]*u
    class Off:                                       # the crowd push, read between whole frames
        f=0.
        def __getitem__(s,i): return off_at(s.f)
    off=Off(); G["OFFS"]=off
    GONE=NEAR=None; LN=None
    def cells(f,hc):
        """falling bodies that would cross the lens itself are left out of the fall; they lie in the pile later"""
        global GONE,NEAR
        if GONE is None:
            GONE=np.zeros(G["NCELL"],bool); ks=[(k[0],(*k[1],*k[2],k[3])) for k in G["KC"]]; hd=G["O_"]+np.array([-1.3,0,-.85])
            for g in np.arange(558,612,.25):
                off.f=g; p,_,s,_,_=cells0(g,hd); v=np.array(G["spline"](g,ks)); c=v[:3]; d=p-c; t=v[3:6]-c; t=t/np.linalg.norm(t); L=np.linalg.norm(d,axis=1); z=d@t; o_=np.sqrt(np.maximum(L*L-z*z,0)); r_=s[:,0]; GONE|=(g>G["rt_"])&(r_>.1)&(z>-r_)&(r_*v[6]>3.6*np.maximum(L,.1))&(o_<r_*1.3+np.maximum(z,0)*24/v[6])
            print("left out of the fall",int(GONE.sum()),"of them climbers",int(GONE[:G["NR"]].sum()))
        off.f=f; p,r,s,gl,de=cells0(f,hc)
        if 557<f<640: s=s.copy(); s[GONE]*=0 if f<614 else (f-614)/26.
        if 640<f<656:                                # the same at the end of the rain: nobody blocks the lens
            if NEAR is None:
                NEAR=np.zeros(G["NCELL"],bool); ks=[(k[0],(*k[1],*k[2],k[3])) for k in G["KC"]]; q0=None
                for g in np.arange(640.5,656,.125):
                    off.f=g; q,_,z_,_,_=cells0(g,hc); v=np.array(G["spline"](g,ks)); c=v[:3]; t=v[3:6]-c; t/=np.linalg.norm(t); d=q-c; L=np.linalg.norm(d,axis=1); z=d@t
                    if q0 is not None: NEAR|=(np.linalg.norm(q-q0,axis=1)>.04)&(z>-1)&(z_[:,0]*v[6]>5.2*np.maximum(L,.1))
                    q0=q
                print("kept away from the lens",int(NEAR.sum()),flush=True)
            off.f=f; a_=cells0(f+.06,hc)[0]; mv=np.linalg.norm(a_-cells0(f-.06,hc)[0],axis=1)>.03; s=s.copy(); s[NEAR&mv]=0
        return p,r,s,gl,de
    G["cells"]=cells
VW=lambda f:"view_c" if GR=="C" else "view_d" if GR=="D" else "view_b" if 65<=f<=193 or 702<=f<=955 else "view_a"
P=json.load(open(PLAN))
for fs,(K,spp) in (reversed(list(P.items())) if REV else P.items()):
    f=int(fs)
    if not(194<=f<=701 if GR=="C" else 956<=f<=1062 if GR=="D" else f<194 or 702<=f<=955 or f>=1063): continue
    v=VW(f)
    if GR=="A": G["PLANK"].hide_render=v=="view_b"
    for i in range(K):
        q=f"{OUTD}/s_{f:04d}_{K:02d}_{i:02d}.png"
        if os.path.exists(q) or os.path.exists(f"{OUTD}/f_{f:04d}.png"): continue
        G[v](f+SH*((i+.5)/K-.5)); G["shot2"](f"{OUTD}/tmp_{GR}{REV:d}.png",100,spp); os.replace(f"{OUTD}/tmp_{GR}{REV:d}.png",q)
print("GROUP DONE",GR)
