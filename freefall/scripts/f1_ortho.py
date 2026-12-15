"""Real aerial photos of Saint-Nazaire: IGN Geoplateforme WMS, BD ORTHO, Licence Ouverte 2.0 (credit: IGN). Centre = old station site."""
import math,urllib.request,urllib.parse,io
from PIL import Image
LAT,LON=47.2757,-2.2040; OUT=r"D:\3d shorts\freefall\assets\maps"+"\\"
R=6378137; X=R*math.radians(LON); Y=R*math.log(math.tan(math.pi/4+math.radians(LAT)/2)); K=1/math.cos(math.radians(LAT))
def get(ext,size,name,layer="ORTHOIMAGERY.ORTHOPHOTOS",tiles=1):
    im=Image.new("RGB",(size,size)); s=size//tiles; e=ext*K/tiles
    for i in range(tiles):
        for j in range(tiles):
            x0=X-ext*K/2+i*e; y1=Y+ext*K/2-j*e
            q=dict(SERVICE="WMS",VERSION="1.3.0",REQUEST="GetMap",LAYERS=layer,STYLES="",CRS="EPSG:3857",BBOX=f"{x0},{y1-e},{x0+e},{y1}",WIDTH=s,HEIGHT=s,FORMAT="image/png" if "1950" in layer else "image/jpeg")
            for k in range(4):
              try: b=urllib.request.urlopen(urllib.request.Request("https://data.geopf.fr/wms-r/wms?"+urllib.parse.urlencode(q),headers={"User-Agent":"Mozilla/5.0"}),timeout=60).read(); break
              except Exception as ex: print("retry",k,repr(ex)[:80],flush=True)
            if b[:2] not in (b"\xff\xd8",b"\x89P"): print(name,b[:300]); return
            im.paste(Image.open(io.BytesIO(b)).convert('RGB'),(i*s,j*s))
    im.save(OUT+name,quality=93); print(name,ext/size,"m/px")
if __name__=="__main__":
    import os
    for ext,n in ((90000,"far"),(12000,"near"),(2000,"town")):
        if not os.path.exists(OUT+f"ign_{n}.jpg"): get(ext,4096,f"ign_{n}.jpg",tiles=4)
