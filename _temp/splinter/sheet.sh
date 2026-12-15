# sheet.sh <name> <cols> <dir> frames... : contact sheet
n=$1; c=$2; d=$3; shift 3; cd "/d/3d shorts/_temp/splinter"; python - "$n" "$c" "$d" "$@" <<'P'
import sys,os
from PIL import Image,ImageDraw
SC=int(os.environ.get("SC","100")); n,c,d=sys.argv[1],int(sys.argv[2]),sys.argv[3]; F=sys.argv[4:]; T=[]
for f in F:
    f=int(f); p=f"{d}/f_{f:04d}.png"
    if os.path.exists(p): im=Image.open(p).convert("RGB")
    else:
        q=sorted(x for x in os.listdir(d) if x.startswith(f"f_{f:04d}_")); im=Image.open(d+"/"+q[0]).convert("RGB")
        if len(q)>1: im=Image.blend(im,Image.open(d+"/"+q[1]).convert("RGB").resize(im.size),.5)
    im=im.resize((im.width*SC//100,im.height*SC//100)); ImageDraw.Draw(im).text((6,4),str(f),fill=(255,255,0)); T.append(im)
w,h=T[0].size; r=(len(T)+c-1)//c; S=Image.new("RGB",(w*c,h*r))
for i,t in enumerate(T): S.paste(t.resize((w,h)),(i%c*w,i//c*h))
S.save(n+".png"); print(S.size)
P
