# blender -b --factory-startup --python render2.py -- <outdir> <pct> <spp> <group A|C|D> : renders the missing frames of one group (A = hand and cutaway), then quits
import sys,os
A_=sys.argv[sys.argv.index("--")+1:]; OUTD,PCT,SPP,GR=A_[0],int(A_[1]),int(A_[2]),A_[3]; G={"__name__":"job"}; S_="D:/3d shorts/splinter/scripts/v2/"; SETS=dict(A=("common2","sdf","set_a2","anim_a","set_b2","pus2","anim_b"),C=("common2","sdf","set_c2","cells_c","anim_c"),D=("common2","sdf","set_c2","set_d2")); FR=dict(A=[(65,193,"view_b"),(702,955,"view_b"),(1,64,"view_a"),(1063,1078,"view_a")],C=[(194,701,"view_c")],D=[(956,1062,"view_d")]); os.makedirs(OUTD,exist_ok=True)
for n in SETS[GR]: exec(compile(open(S_+n+".py",encoding="utf-8").read(),n,"exec"),G)
for a,b,v in FR[GR]:
    if GR=="A": G["PLANK"].hide_render=v=="view_b"
    for f in range(a,b+1):
        q=f"{OUTD}/f_{f:04d}.png"
        if os.path.exists(q): continue
        G[v](f); G["shot2"](f"{OUTD}/tmp_{GR}.png",PCT,SPP); os.replace(f"{OUTD}/tmp_{GR}.png",q)
print("GROUP DONE",GR)
