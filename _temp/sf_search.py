import json,urllib.request,urllib.parse,sys,os,io
from PIL import Image,ImageDraw
q,tag,n=sys.argv[1],sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 12
u="https://api.sketchfab.com/v3/search?"+urllib.parse.urlencode(dict(type="models",q=q,downloadable="true",count=n))
R=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"asset-search/1.0"}),timeout=60))["results"]
W=Image.new("RGB",(4*320,((len(R)+3)//4)*240));d=ImageDraw.Draw(W)
for i,r in enumerate(R):
    t=sorted(r["thumbnails"]["images"],key=lambda x:abs(x["width"]-400))[0]["url"]
    im=Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(t,headers={"User-Agent":"asset-search/1.0"}),timeout=60).read())).convert("RGB").resize((320,220));W.paste(im,((i%4)*320,(i//4)*240));d.text(((i%4)*320+4,(i//4)*240+222),f"{i} {r['name'][:40]}",fill="white")
    print(i,r["uid"],r["name"][:50],"|",r["user"]["username"],"|",(r.get("license") or {}).get("label"),"| faces",r["faceCount"],"likes",r["likeCount"])
W.save(tag+".jpg",quality=88)
