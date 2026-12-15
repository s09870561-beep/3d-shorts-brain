# blender -b --factory-startup --python render.py -- <outdir> <percent> <samples> <max frames> [frame list file]
import sys,os
A_=sys.argv[sys.argv.index("--")+1:]; OUTD,PCT,SPP,MX=A_[0],int(A_[1]),int(A_[2]),int(A_[3]); G={"__name__":"job"}; S_="D:/3d shorts/splinter/scripts/"
for n in("common","set_a","set_b","set_c","set_d","anim"): exec(compile(open(S_+n+".py").read(),n,"exec"),G)
F=[int(x) for x in open(A_[4]).read().split()] if len(A_)>4 else range(1,1079); done=0
for f in F:
    for s,w in G["views"](f):
        q=f"{OUTD}/f_{f:04d}_{s}.png"
        if os.path.exists(q): continue
        G["VIEW"][s](f); G["shot"](f"{OUTD}/tmp.png",PCT,SPP,False); os.replace(f"{OUTD}/tmp.png",q); done+=1
    if done>=MX: break
