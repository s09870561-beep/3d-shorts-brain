import json,urllib.request,urllib.parse,sys,io
from PIL import Image,ImageDraw
q,tag=sys.argv[1],sys.argv[2];g=lambda u:urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"asset-search/1.0"}),timeout=60).read()
R=json.loads(g("https://www.blenderkit.com/api/v1/search/?query="+urllib.parse.quote(q+" asset_type:model is_free:true")+"&page_size=16"))["results"]
W=Image.new("RGB",(4*320,((len(R)+3)//4)*250));d=ImageDraw.Draw(W)
for i,r in enumerate(R):
    print(i,r["id"],r["name"][:45],"| free",r.get("isFree"),"|",r.get("license"),"|",(r.get("author") or {}).get("fullName"),"| faces",(r.get("dictParameters") or {}).get("faceCount"))
    try: W.paste(Image.open(io.BytesIO(g(r["thumbnailMiddleUrl"]))).convert("RGB").resize((320,230)),((i%4)*320,(i//4)*250))
    except Exception as e: print("  thumb",e)
    d.text(((i%4)*320+4,(i//4)*250+233),f"{i} {r['name'][:38]} {'FREE' if r.get('isFree') else 'paid'}",fill="white")
W.save(tag+".jpg",quality=88)
