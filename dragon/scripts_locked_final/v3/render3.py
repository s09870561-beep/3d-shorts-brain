# blender -b dragon_v3_rig.blend --python render3.py -- <outdir> <percent> <samples> <max frames> [frame list file]
import bpy,os,sys,time
OUT3,PCT,SPP,MX=sys.argv[sys.argv.index("--")+1:][:4]; LST=sys.argv[sys.argv.index("--")+5:]; GR={"__name__":"job"}; B="D:/3d shorts/dragon/scripts/"
for p in("v2/base2.py","v3/world3.py","v3/anim3.py"): exec(compile(open(B+p).read(),p,"exec"),GR)
F=[int(x) for x in open(LST[0]).read().split()] if LST else [f for k in(4,2,1) for f in range(1,1192,k)]; done=0; seen=set()
for f in F:
    q=f"{OUT3}/f_{f:04d}.png"
    if f in seen or os.path.exists(q): continue
    seen.add(f); GR["rend"](f,f"{OUT3}/tmp.png",int(PCT),int(SPP),True); os.replace(f"{OUT3}/tmp.png",q); done+=1
    if done>=int(MX): break
# frames of the neighbouring view around each hidden join
for J,(a,b,n) in {145:("A","M",3),203:("M","B",3),963:("B","T",2),1047:("W","N",3)}.items():
    for f in range(J-n,J+n):
        v=b if f<J else a; q=f"{OUT3}/x_{f:04d}_{v}.png"
        if (not LST or f in F) and done<int(MX) and not os.path.exists(q): GR["rend"](f,f"{OUT3}/tmp.png",int(PCT),int(SPP),True,v=v); os.replace(f"{OUT3}/tmp.png",q)
