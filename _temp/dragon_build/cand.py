import json,urllib.request,urllib.parse,io,sys
from PIL import Image,ImageDraw
UA={"User-Agent":"Mozilla/5.0"}
def get(u):return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40).read()
seen={}
qs=["dragon","dragon rigged","dragon animated","european dragon","wyvern","fire dragon","western dragon","drake dragon","dragon pbr"]
for q in qs:
    for extra in ("&animated=true","&rigged=true"):
        for lic in ("by","cc0"):
            u="https://api.sketchfab.com/v3/search?type=models&downloadable=true&count=24&license=%s&q=%s%s"%(lic,urllib.parse.quote(q),extra)
            try:r=json.loads(get(u))["results"]
            except Exception as e:print("ERR",q,e);continue
            for m in r:
                if 12000<m["faceCount"]<400000:seen[m["uid"]]=m
L=sorted(seen.values(),key=lambda m:-m["likeCount"])[:60]
print(len(seen))
W,H=360,203
for p in range(0,len(L),20):
    sh=Image.new("RGB",(W*4,(H+26)*5),"black");d=ImageDraw.Draw(sh)
    for i,m in enumerate(L[p:p+20]):
        t=min(m["thumbnails"]["images"],key=lambda t:abs(t["width"]-400))["url"]
        x,y=(i%4)*W,(i//4)*(H+26)
        try:sh.paste(Image.open(io.BytesIO(get(t))).convert("RGB").resize((W,H)),(x,y+26))
        except Exception as e:pass
        d.text((x+3,y+6),"%d %s %dk a%d"%(p+i,m["name"][:36].encode("ascii","ignore").decode(),m["faceCount"]//1000,m["animationCount"]),fill="white")
        print(p+i,m["uid"],m["name"][:45].encode("ascii","ignore").decode(),"|",m["user"]["username"],m["faceCount"],"anim",m["animationCount"],"likes",m["likeCount"],(m.get("license")or{}).get("label"))
    sh.save("cand/sheet%d.jpg"%(p//20),quality=88)
